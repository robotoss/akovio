#include "engine.h"

#include <onnxruntime_cxx_api.h>

#include <algorithm>
#include <cmath>
#include <complex>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <limits>
#include <map>
#include <random>
#include <sstream>

using std::string;
using std::vector;
using Ids = vector<int64_t>;

extern "C" {
void *bench_pokka_open(const char *dir, const char *voice);
bool bench_pokka_speak(const void *, const uint32_t *ids, size_t count, size_t max_steps, size_t max_silence,
                       void (*emit)(void *, const float *, size_t), void *user);
void bench_pokka_close(void *);
}

namespace {

struct Voice : ab_engine {
    string file;
    int rate, count = 0;
    Clock::time_point start;
    double first = -1;
    vector<float> sound;
    Voice(string file, int rate) : file(std::move(file)), rate(rate) {}

    // Adds sound that could be played at this moment
    void play(const float *p, size_t n) {
        if (first < 0 && n) first = ms_since(start);
        sound.insert(sound.end(), p, p + n);
    }
    virtual void speak(const Ids &numbers) = 0;

    // The parts of a long phrase are divided by "|"
    double make(const string &in) {
        sound.clear();
        first = -1;
        start = Clock::now();
        std::istringstream parts(in);
        for (string part; std::getline(parts, part, '|');) {
            std::istringstream words(part);
            Ids numbers;
            for (int64_t x; words >> x;) numbers.push_back(x);
            speak(numbers);
        }
        double ms = ms_since(start);
        if (sound.empty()) throw std::runtime_error("no sound");
        float peak = 1;  // Silero is far louder than 1; voice_bench.py turns it down in the same way
        for (float x : sound) peak = std::max(peak, std::abs(x));
        for (float &x : sound) x /= peak;
        return ms;
    }
    int say(const string &in, vector<float> &out) override {
        make(in);
        out = sound;
        return rate;
    }
    string text(const string &in) override {
        double ms = make(in);
        vector<int16_t> pcm;
        for (float x : sound) pcm.push_back(int16_t(x * 32767));
        if (FILE *f = fopen((file + "_" + std::to_string(count) + ".pcm").c_str(), "wb")) {
            fwrite(pcm.data(), 2, pcm.size(), f);
            fclose(f);
        }
        count++;
        char out[120];
        snprintf(out, sizeof out, "{\"ms\":%.1f,\"first\":%.1f,\"seconds\":%.3f}", ms, first, double(sound.size()) / rate);
        return out;
    }
};

struct Onnx {
    static Ort::Env &env() {
        static Ort::Env e(ORT_LOGGING_LEVEL_ERROR, "bench");
        return e;
    }
    Ort::Session session{nullptr};
    vector<string> in, out;

    Onnx(const string &path, int threads) {
        env().DisableTelemetryEvents();
        Ort::SessionOptions o;
        o.SetIntraOpNumThreads(threads);
        session = Ort::Session(env(), path.c_str(), o);
        in = session.GetInputNames();
        out = session.GetOutputNames();
    }
    template <class T> static Ort::Value tensor(vector<T> &v, vector<int64_t> shape) {
        static auto cpu = Ort::MemoryInfo::CreateCpu(OrtArenaAllocator, OrtMemTypeDefault);
        return Ort::Value::CreateTensor<T>(cpu, v.data(), v.size(), shape.data(), shape.size());
    }
    // Every input by its name. The values still belong to the caller
    vector<Ort::Value> look(const std::map<string, const OrtValue *> &feed) {
        vector<const char *> names, outputs;
        vector<const OrtValue *> values;
        for (auto &n : in) {
            names.push_back(n.c_str());
            values.push_back(feed.at(n));
        }
        for (auto &n : out) outputs.push_back(n.c_str());
        vector<OrtValue *> got(out.size());
        Ort::ThrowOnError(Ort::GetApi().Run(session, nullptr, names.data(), values.data(), values.size(), outputs.data(), outputs.size(), got.data()));
        vector<Ort::Value> result;
        for (auto *v : got) result.emplace_back(v);
        return result;
    }
    vector<Ort::Value> run(const std::map<string, Ort::Value> &feed) {
        std::map<string, const OrtValue *> f;
        for (auto &[n, v] : feed) f.emplace(n, v);
        return look(f);
    }
};

vector<float> floats(const Ort::Value &v) {
    auto *p = v.GetTensorData<float>();
    return {p, p + v.GetTensorTypeAndShapeInfo().GetElementCount()};
}

template <class... P> std::map<string, Ort::Value> feed(P &&...p) {
    std::map<string, Ort::Value> m;
    (m.emplace(std::move(p.first), std::move(p.second)), ...);
    return m;
}

// Inverse Fourier transform without the 1/n, for lengths made of 2, 3 and 5
void unfourier(const std::complex<float> *in, std::complex<float> *out, int n, int step, const vector<std::complex<float>> &turn) {
    if (n == 1) { *out = *in; return; }
    int p = n % 2 == 0 ? 2 : n % 3 == 0 ? 3 : 5, m = n / p, full = int(turn.size());
    for (int i = 0; i < p; i++) unfourier(in + i * step, out + i * m, m, step * p, turn);
    for (int k = 0; k < m; k++) {
        std::complex<float> a[5];
        for (int i = 0; i < p; i++) a[i] = out[k + i * m] * turn[size_t(i) * k * step % full];
        for (int j = 0; j < p; j++) {
            std::complex<float> s = a[0];
            for (int i = 1; i < p; i++) s += a[i] * turn[size_t(i) * j * m * step % full];
            out[k + j * m] = s;
        }
    }
}

struct Silero : Voice {
    static constexpr int WINDOW = 2400, HOP = 600, BINS = WINDOW / 2 + 1;
    Onnx acoustic, vocoder;
    Ids speaker;
    vector<std::complex<float>> turn;
    vector<float> hann;
    Silero(const string &home, int speaker, string file, int threads)
        : Voice(std::move(file), 48000), acoustic(home + "/acoustic.onnx", threads), vocoder(home + "/vocoder.onnx", threads), speaker{speaker} {
        for (int i = 0; i < WINDOW; i++) {
            double a = 2 * M_PI * i / WINDOW;
            turn.emplace_back(float(cos(a)), float(sin(a)));
            hann.push_back(float(.5 - .5 * cos(a)));
        }
    }
    void speak(const Ids &numbers) override {
        Ids ids = numbers;
        int64_t n = int64_t(ids.size());
        vector<float> same(ids.size(), 1.f), one(ids.size(), pace);
        auto mel = acoustic.run(feed(std::pair{string("sequence"), Onnx::tensor(ids, {1, n})}, std::pair{string("speaker_ids"), Onnx::tensor(speaker, {1})},
                                     std::pair{string("durs_rate"), Onnx::tensor(one, {1, n})}, std::pair{string("pitch_coefs"), Onnx::tensor(same, {1, n})}));
        auto parts = vocoder.run(feed(std::pair{string("mel"), std::move(mel[0])}));
        auto *mag = parts[0].GetTensorData<float>(), *re = parts[1].GetTensorData<float>(), *im = parts[2].GetTensorData<float>();
        int frames = int(parts[0].GetTensorTypeAndShapeInfo().GetShape()[2]);
        // The same as scipy.signal.istft with a Hann window
        vector<float> wave(WINDOW + (frames - 1) * HOP), weight(wave.size());
        vector<std::complex<float>> spectrum(WINDOW), piece(WINDOW);
        for (int t = 0; t < frames; t++) {
            for (int k = 0; k < BINS; k++) {
                int i = k * frames + t;
                spectrum[k] = mag[i] * std::complex<float>(re[i], im[i]);
                if (k && k < WINDOW / 2) spectrum[WINDOW - k] = std::conj(spectrum[k]);
            }
            spectrum[0] = spectrum[0].real();
            spectrum[WINDOW / 2] = spectrum[WINDOW / 2].real();
            unfourier(spectrum.data(), piece.data(), WINDOW, 1, turn);
            for (int i = 0; i < WINDOW; i++) {
                wave[t * HOP + i] += piece[i].real() / WINDOW * hann[i] * (WINDOW / 2);  // the sum of the window
                weight[t * HOP + i] += hann[i] * hann[i];
            }
        }
        for (size_t i = 0; i < wave.size(); i++) if (weight[i] > 1e-10f) wave[i] /= weight[i];
        play(wave.data() + WINDOW / 2, wave.size() - WINDOW);
    }
};

// The steps follow offline-tts-supertonic-impl.cc of sherpa-onnx 2.0.4 (Apache 2.0)
struct Supertonic : Voice {
    static constexpr int CHUNK = 512 * 6, DIM = 24 * 6;
    int steps;
    Onnx duration, encoder, estimator, vocoder;
    vector<float> ttl, dp;
    std::mt19937 chance{1};
    Supertonic(const string &home, int speaker, int steps, string file, int threads)
        : Voice(std::move(file), 44100), steps(steps), duration(home + "/duration_predictor.int8.onnx", threads), encoder(home + "/text_encoder.int8.onnx", threads),
          estimator(home + "/vector_estimator.int8.onnx", threads), vocoder(home + "/vocoder.int8.onnx", threads) {
        FILE *f = fopen((home + "/voice.bin").c_str(), "rb");
        if (!f) throw std::runtime_error("no voice.bin");
        int64_t d[6];
        bool ok = fread(d, 8, 6, f) == 6 && d[1] == 50 && d[2] == 256 && d[4] == 8 && d[5] == 16 && speaker < d[0];
        if (ok) {
            ttl.resize(50 * 256);
            dp.resize(8 * 16);
            fseek(f, long(48 + speaker * ttl.size() * 4), SEEK_SET);
            ok = fread(ttl.data(), 4, ttl.size(), f) == ttl.size();
            fseek(f, long(48 + (d[0] * ttl.size() + speaker * dp.size()) * 4), SEEK_SET);
            ok = ok && fread(dp.data(), 4, dp.size(), f) == dp.size();
        }
        fclose(f);
        if (!ok) throw std::runtime_error("bad voice.bin");
    }
    void speak(const Ids &numbers) override {
        Ids ids = numbers;
        int64_t n = int64_t(ids.size());
        vector<float> mask(ids.size(), 1.f);
        auto ids_ = [&] { return std::pair{string("text_ids"), Onnx::tensor(ids, {1, n})}; };
        auto mask_ = [&] { return std::pair{string("text_mask"), Onnx::tensor(mask, {1, 1, n})}; };
        auto ttl_ = [&] { return std::pair{string("style_ttl"), Onnx::tensor(ttl, {1, 50, 256})}; };
        auto samples = int64_t(floats(duration.run(feed(ids_(), std::pair{string("style_dp"), Onnx::tensor(dp, {1, 8, 16})}, mask_()))[0]).at(0) * rate / pace);
        auto coded = encoder.run(feed(ids_(), ttl_(), mask_()));
        auto meaning = floats(coded[0]);
        auto shape = coded[0].GetTensorTypeAndShapeInfo().GetShape();
        int64_t length = (samples + CHUNK - 1) / CHUNK;
        vector<float> x(size_t(DIM * length)), all(size_t(length), 1.f), total{float(steps)};
        std::normal_distribution<float> normal;
        for (float &v : x) v = normal(chance);
        for (int i = 0; i < steps; i++) {
            vector<float> now{float(i)};
            x = floats(estimator.run(feed(std::pair{string("noisy_latent"), Onnx::tensor(x, {1, DIM, length})}, std::pair{string("text_emb"), Onnx::tensor(meaning, shape)},
                                          ttl_(), mask_(), std::pair{string("latent_mask"), Onnx::tensor(all, {1, 1, length})},
                                          std::pair{string("current_step"), Onnx::tensor(now, {1})}, std::pair{string("total_step"), Onnx::tensor(total, {1})}))[0]);
        }
        auto wave = floats(vocoder.run(feed(std::pair{vocoder.in[0], Onnx::tensor(x, {1, DIM, length})}))[0]);
        play(wave.data(), std::min(wave.size(), size_t(samples)));
    }
};

// Greek Pocket TTS, step by step as in voice_bench.py. state.txt and voice.f32 are written there by pocket_files().
struct Pocket : Voice {
    using State = std::map<string, Ort::Value>;
    Onnx main, flow, decoder, texts;
    struct Field { string name, type; float fill; vector<int64_t> shape; };
    std::map<string, vector<Field>> fields;
    vector<float> heard;
    State ready;
    std::mt19937 chance{1};
    Ort::AllocatorWithDefaultOptions memory;

    Pocket(const string &home, string file, int threads)
        : Voice(std::move(file), 24000), main(home + "/main.onnx", threads), flow(home + "/flow.onnx", threads),
          decoder(home + "/decoder.onnx", threads), texts(home + "/texts.onnx", threads) {
        std::ifstream f(home + "/state.txt");
        for (string line; std::getline(f, line);) {  // model, name, type, fill, sizes
            std::istringstream s(line);
            string model, fill;
            Field x;
            s >> model >> x.name >> x.type >> fill;
            x.fill = fill == "nan" ? std::numeric_limits<float>::quiet_NaN() : fill == "ones" ? 1 : 0;
            for (int64_t n; s >> n;) x.shape.push_back(n);
            fields[model].push_back(x);
        }
        std::ifstream v(home + "/voice.f32", std::ios::binary);
        string raw((std::istreambuf_iterator<char>(v)), {});
        heard.resize(raw.size() / 4);
        memcpy(heard.data(), raw.data(), heard.size() * 4);
        if (heard.empty() || fields.size() != 2) throw std::runtime_error("no pocket voice");
        ready = fresh("main");
        vector<float> nothing;
        step(main, ready, "sequence", Onnx::tensor(nothing, {1, 0, 32}), Onnx::tensor(heard, {1, int64_t(heard.size() / 1024), 1024}));
    }
    State fresh(const string &model) {
        State s;
        for (auto &f : fields[model]) {
            auto type = f.type == "int64" ? ONNX_TENSOR_ELEMENT_DATA_TYPE_INT64 : f.type == "bool" ? ONNX_TENSOR_ELEMENT_DATA_TYPE_BOOL : ONNX_TENSOR_ELEMENT_DATA_TYPE_FLOAT;
            auto v = Ort::Value::CreateTensor(memory, f.shape.data(), f.shape.size(), type);
            size_t n = v.GetTensorTypeAndShapeInfo().GetElementCount();
            if (f.type == "int64") std::fill_n(v.GetTensorMutableData<int64_t>(), n, int64_t(f.fill));
            else if (f.type == "bool") std::fill_n(v.GetTensorMutableData<bool>(), n, f.fill != 0);
            else std::fill_n(v.GetTensorMutableData<float>(), n, f.fill);
            s.emplace(f.name, std::move(v));
        }
        return s;
    }
    // The other outputs are returned by name. The state changes in place, or goes to `next` and the old one stays as it was
    static State step(Onnx &model, State &state, const string &name, Ort::Value input, Ort::Value text = Ort::Value{nullptr}, State *next = nullptr) {
        State rest;
        std::map<string, const OrtValue *> f{{name, input}, {"text_embeddings", text}};
        for (auto &[n, v] : state) f.emplace(n, v);
        auto out = model.look(f);
        for (size_t i = 0; i < out.size(); i++) {
            if (model.out[i].rfind("out_", 0) == 0) (next ? *next : state).insert_or_assign(model.out[i].substr(4), std::move(out[i]));
            else rest.emplace(model.out[i], std::move(out[i]));
        }
        return rest;
    }
    // The first number is the count of frames after the end of speech
    void speak(const Ids &numbers) override {
        Ids ids(numbers.begin() + 1, numbers.end());
        vector<float> nothing, last(32, std::numeric_limits<float>::quiet_NaN()), x(32), zero{0}, one{1};
        State state, sounding = fresh("decoder");
        auto meaning = texts.run(feed(std::pair{string("token_ids"), Onnx::tensor(ids, {1, int64_t(ids.size())})}));
        step(main, ready, "sequence", Onnx::tensor(nothing, {1, 0, 32}), std::move(meaning[0]), &state);
        std::normal_distribution<float> normal(0, std::sqrt(.3f));
        int left = -1, limit = int(ids.size() / 3. * 12.5 + 25);
        for (int i = 0; i < limit; i++) {
            auto out = step(main, state, "sequence", Onnx::tensor(last, {1, 1, 32}), Onnx::tensor(nothing, {1, 0, 1024}));
            if (left < 0 && out.at("eos_logit").GetTensorData<float>()[0] > -4) left = int(numbers[0]);
            for (float &v : x) v = normal(chance);
            auto d = floats(flow.run(feed(std::pair{string("c"), std::move(out.at("conditioning"))}, std::pair{string("s"), Onnx::tensor(zero, {1, 1})},
                                          std::pair{string("t"), Onnx::tensor(one, {1, 1})}, std::pair{string("x"), Onnx::tensor(x, {1, 32})}))[0]);
            for (int k = 0; k < 32; k++) last[k] = x[k] + d[k];
            auto frame = floats(step(decoder, sounding, "latent", Onnx::tensor(last, {1, 1, 32})).at("audio_frame"));
            play(frame.data(), frame.size());
            if (left >= 0 && --left <= 0) return;
        }
        throw std::runtime_error("no end of speech");
    }
};

struct Pokka : Voice {
    void *p;
    Pokka(const string &home, const string &voice, string file, int threads) : Voice(std::move(file), 24000) {
        setenv("RAYON_NUM_THREADS", std::to_string(threads).c_str(), 1);  // Pokka's own pool reads it too
        p = bench_pokka_open(home.c_str(), voice.c_str());
        if (!p) throw std::runtime_error("cannot load pokka " + voice);
    }
    ~Pokka() override { bench_pokka_close(p); }
    // The first two numbers are the limit of steps and the longest silence
    void speak(const Ids &numbers) override {
        if (numbers.size() < 3) throw std::runtime_error("no text");
        vector<uint32_t> ids(numbers.begin() + 2, numbers.end());
        auto emit = [](void *me, const float *pcm, size_t n) { static_cast<Pokka *>(me)->play(pcm, n); };
        if (!bench_pokka_speak(p, ids.data(), ids.size(), size_t(numbers[0]), size_t(numbers[1]), emit, this)) throw std::runtime_error("pokka failed");
    }
};

}  // namespace

ab_engine *open_voice(const string &kind, const string &lang, const string &models, int threads) {
    string home = models + "/" + kind, file = models + "/../results/" + kind + "_" + lang, voice = lang.substr(std::min<size_t>(3, lang.size()));
    if (kind == "pokka") return new Pokka(home, voice, file, threads);
    if (kind == "silero") return new Silero(home, std::stoi(voice), file, threads);
    if (kind == "pocket") return new Pocket(home, file, threads);
    // el-8 or, with fewer steps than the usual 8, el-8-4
    if (kind == "supertonic") return new Supertonic(home, std::stoi(voice), voice.size() > 2 ? std::stoi(voice.substr(2)) : 8, file, threads);
    return nullptr;
}
