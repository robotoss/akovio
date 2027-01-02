// Live translation: cuts speech into pieces like hybrid6 of chunk_bench.py for TinyASR
// and like pause6 for the others, recognizes, translates, speaks.
#include "bench.h"
#include "engine.h"

#include <onnxruntime_cxx_api.h>

#include <algorithm>
#include <atomic>
#include <cmath>
#include <condition_variable>
#include <cstdio>
#include <cstring>
#include <deque>
#include <memory>
#include <mutex>

using std::string;
using std::vector;

namespace {

constexpr int RATE = 16000, FRAME = 512, OUT = 48000;
constexpr double F = double(FRAME) / RATE, PAUSE = .25, LEAST = 1.5, MOST_SECONDS = 6, BEFORE = 3;
constexpr size_t PART = 4, MOST_WORDS = 12;

struct Word { string text; double start, end; bool join; };

// TinyASR's {"file":[[{"text":"Не","start":0.1,"end":0.3,"join":true}, ...], ...]}
vector<Word> read_words(const string &j) {
    vector<Word> out;
    size_t i = 0;
    auto str = [&] {
        string s;
        for (i++; i < j.size() && j[i] != '"'; i++) {
            if (j[i] != '\\') { s += j[i]; continue; }
            char c = j[++i];
            if (c != 'u') { s += c == 'n' || c == 't' ? ' ' : c; continue; }
            unsigned u = unsigned(std::stoul(j.substr(i + 1, 4), nullptr, 16));
            i += 4;
            if (u < 0x80) s += char(u);
            else if (u < 0x800) { s += char(0xC0 | u >> 6); s += char(0x80 | (u & 63)); }
            else { s += char(0xE0 | u >> 12); s += char(0x80 | (u >> 6 & 63)); s += char(0x80 | (u & 63)); }
        }
        i++;
        return s;
    };
    string key;
    for (bool value = false; i < j.size();) {
        char c = j[i];
        if (c == '{') { out.push_back({"", 0, 0, false}); value = false; i++; }
        else if (c == ':') { value = true; i++; }
        else if (c == ',') { value = false; i++; }
        else if (c == '"') {
            string s = str();
            if (!value) key = s;
            else if (key == "text" && !out.empty()) out.back().text = s;
        } else if (value && (isdigit(c) || c == '-')) {
            size_t n;
            double x = std::stod(j.substr(i, 32), &n);
            i += n;
            if (key == "start") out.back().start = x;
            if (key == "end") out.back().end = x;
        } else {
            if (value && c == 't' && key == "join") out.back().join = true;
            i++;
        }
    }
    out.erase(std::remove_if(out.begin(), out.end(), [](const Word &w) { return w.text.empty(); }), out.end());
    return out;
}

string plain(const vector<Word> &words) {
    string s;
    for (auto &w : words) s += (s.empty() || w.join ? "" : " ") + w.text;
    return s;
}

bool ends_with(const string &s, std::initializer_list<const char *> marks) {
    for (string m : marks) if (s.size() >= m.size() && !s.compare(s.size() - m.size(), m.size(), m)) return true;
    return false;
}

// Without punctuation and capitals: the same word may start a sentence on one side of a cut only
string bare(const string &s) {
    string out;
    for (size_t i = 0; i < s.size(); i++) {
        unsigned char c = (unsigned char)s[i];
        if (c < 0x80) { if (isalnum(c)) out += char(tolower(c)); continue; }
        if ((c & 0xE0) != 0xC0 || i + 1 >= s.size()) { out += s[i]; continue; }
        unsigned u = unsigned(c & 31) << 6 | (unsigned(s[++i]) & 63);
        if (u < 0xC0) continue;  // « » ¿ ¡
        if ((u >= 0xC0 && u <= 0xDE) || (u >= 0x391 && u <= 0x3AB) || (u >= 0x410 && u <= 0x42F)) u += 32;
        else if (u >= 0x400 && u <= 0x40F) u += 80;
        else if (u == 0x386) u = 0x3AC;
        else if (u >= 0x388 && u <= 0x38A) u += 37;
        else if (u == 0x38C) u = 0x3CC;
        else if (u == 0x38E || u == 0x38F) u += 63;
        out += char(0xC0 | u >> 6);
        out += char(0x80 | (u & 63));
    }
    return out;
}

// How many of the words can be given out now: up to the last good place to stop, or none
size_t phrase(const vector<Word> &w, double now) {
    if (!w.empty() && now - w.back().end > 2) return w.size();
    size_t best = 0, most = 0;
    for (size_t i = 1; i <= w.size(); i++) {
        bool more = i < w.size(), stop = ends_with(w[i - 1].text, {".", "!", "?", ";"});
        if (!(stop || ends_with(w[i - 1].text, {":", ",", "…"}) || (more && w[i].start - w[i - 1].end > .4))) continue;
        if ((more && w[i].join) || !(i >= PART || stop)) continue;
        best = i;
        if (i <= MOST_WORDS) most = i;
    }
    return w.size() < MOST_WORDS ? best : most ? most : MOST_WORDS;
}

struct Vad {
    Ort::Env env{ORT_LOGGING_LEVEL_ERROR, "vad"};
    Ort::Session session{nullptr};
    vector<float> input = vector<float>(64 + FRAME), state = vector<float>(256);
    explicit Vad(const string &file) {
        env.DisableTelemetryEvents();
        Ort::SessionOptions o;
        o.SetIntraOpNumThreads(1);
        session = Ort::Session(env, file.c_str(), o);
    }
    float operator()(const float *pcm) {
        std::copy(pcm, pcm + FRAME, input.begin() + 64);
        auto cpu = Ort::MemoryInfo::CreateCpu(OrtArenaAllocator, OrtMemTypeDefault);
        int64_t rate = RATE, shape[] = {1, 64 + FRAME}, deep[] = {2, 1, 128};
        Ort::Value in[] = {Ort::Value::CreateTensor<float>(cpu, input.data(), input.size(), shape, 2), Ort::Value::CreateTensor<float>(cpu, state.data(), state.size(), deep, 3),
                           Ort::Value::CreateTensor<int64_t>(cpu, &rate, 1, nullptr, 0)};
        const char *names[] = {"input", "state", "sr"};
        string a = session.GetOutputNames()[0], b = session.GetOutputNames()[1];
        const char *outputs[] = {a.c_str(), b.c_str()};
        auto out = session.Run(Ort::RunOptions{nullptr}, names, in, 3, outputs, 2);
        std::copy_n(out[1].GetTensorData<float>(), state.size(), state.begin());
        std::copy(input.end() - 64, input.end(), input.begin());
        return out[0].GetTensorData<float>()[0];
    }
};

struct Piece {
    string heard, said, error;
    double seconds = 0, asr = 0, mt = 0, voice = 0, late = 0, waiting = 0;
    Clock::time_point spoken;  // when the last word ended
    vector<int16_t> sound;
    size_t played = 0;
    std::atomic<bool> ready{false};  // can be told to the screen
};
using Shared = std::shared_ptr<Piece>;

}  // namespace

struct ab_live {
    std::unique_ptr<ab_engine> ears, first, second, mouth;
    std::unique_ptr<Vad> vad;
    string voice, tgt, models;
    bool timed;  // the recognizer tells when each word was said

    std::mutex in_lock, work_lock, out_lock, event_lock;
    std::condition_variable in_more, work_more;
    vector<float> fresh;
    double pushed = 0;  // s of sound that arrived
    Clock::time_point pushed_at = Clock::now();
    std::deque<Shared> work, play, events;
    std::atomic<bool> stop{false};
    std::thread listener, speaker;

    vector<float> pcm;  // from the second `base` on; only the listener uses these
    size_t base = 0;
    vector<float> prob;

    ~ab_live() {
        { std::lock_guard a(in_lock); std::lock_guard b(work_lock); stop = true; }
        in_more.notify_all();
        work_more.notify_all();
        if (listener.joinable()) listener.join();
        if (speaker.joinable()) speaker.join();
    }

    void tell(const Shared &p) { std::lock_guard l(event_lock); events.push_back(p); }
    void fail(const string &what) {
        auto p = std::make_shared<Piece>();
        p->error = what;
        p->ready = true;
        tell(p);
    }

    string hear(double a, double b, double &ms) {
        size_t from = std::max(base, size_t(a * RATE)) - base, to = std::min(pcm.size(), size_t(b * RATE) - base);
        Sound s{vector<float>(pcm.begin() + long(from), pcm.begin() + long(to)), {}, false};
        return ears->audio(s, ms);
    }
    void give(const string &text, double spoken, double seconds, double ms) {
        if (text.empty()) return;
        auto p = std::make_shared<Piece>();
        p->heard = text;
        p->seconds = seconds;
        p->asr = ms;
        {
            std::lock_guard l(in_lock);
            p->spoken = pushed_at - std::chrono::microseconds(int64_t((pushed - spoken) * 1e6));
        }
        { std::lock_guard l(work_lock); work.push_back(p); }
        work_more.notify_one();
    }

    void listen() try {
        double done = 0, quiet = 0, spoken = 0;
        string said;
        bool rested = true;
        auto speech_since = [&](double t) {
            double s = 0;
            for (size_t k = size_t(t / F); k < prob.size(); k++) s += prob[k] >= .5f ? F : 0;
            return s;
        };
        while (true) {
            {
                std::unique_lock l(in_lock);
                in_more.wait(l, [&] { return stop || fresh.size() + base + pcm.size() >= (prob.size() + 1) * FRAME; });
                if (stop) return;
                pcm.insert(pcm.end(), fresh.begin(), fresh.end());
                fresh.clear();
            }
            while ((prob.size() + 1) * FRAME <= base + pcm.size() && !stop) {
                prob.push_back((*vad)(pcm.data() + prob.size() * FRAME - base));
                float p = prob.back();
                double now = double(prob.size()) * F;
                if (p < .5f) quiet += F; else { quiet = 0; spoken += F; }
                if (spoken == 0) {
                    if (now - done > 1) done = now - 1;  // nobody speaks: keep a second, drop the rest
                    continue;
                }
                bool pause = quiet >= PAUSE && now - done >= LEAST;
                if (!pause && now - done < MOST_SECONDS) continue;
                double ms = 0, old = done;
                if (timed) {
                    double a = std::max({0., double(base) / RATE, done - BEFORE});
                    vector<Word> words;
                    for (auto &w : read_words(hear(a, now, ms))) {
                        w.start += a;
                        w.end += a;
                        // After a pause any word that reaches the cut is new; inside speech the middle of the word decides
                        if (rested ? w.end > done - .1 : (w.start + w.end) / 2 > done) words.push_back(w);
                    }
                    if (!words.empty() && !said.empty() && words[0].start < done + .3 && bare(words[0].text) == said) words.erase(words.begin());
                    if (!pause) {
                        while (!words.empty() && words.back().end > now - 1) words.pop_back();
                        if (size_t n = phrase(words, now)) words.resize(n);
                    }
                    said = words.empty() ? "" : bare(words.back().text);
                    done = pause ? now : words.empty() ? now - 1 : words.back().end;
                    if (!words.empty()) {
                        words[0].join = false;
                        give(plain(words), std::min(words.back().end, now), now - old, ms);
                    }
                } else {
                    double cut = now;
                    if (!pause) {  // the quietest point of the last 2 s
                        size_t i = prob.size() - 1, k = std::max(size_t((done + LEAST) / F) + 1, i - size_t(2 / F));
                        cut = double(std::min_element(prob.begin() + long(k), prob.end()) - prob.begin() + 1) * F;
                    }
                    string text = hear(done, cut, ms);
                    text.erase(0, std::min(text.find_first_not_of(' '), text.size()));
                    give(text, pause ? now - quiet : cut, cut - old, ms);
                    done = cut;
                }
                rested = pause;
                spoken = pause ? 0 : speech_since(done);
            }
            size_t keep = size_t(std::max(0., done - BEFORE - 1) * RATE);
            if (keep > base + 10 * RATE) {
                pcm.erase(pcm.begin(), pcm.begin() + long(keep - base));
                base = keep;
            }
        }
    } catch (const std::exception &e) { fail(string("listening: ") + e.what()); }

    static vector<int16_t> to_out(const vector<float> &x, int rate) {
        float peak = 0;
        for (float v : x) peak = std::max(peak, std::abs(v));
        auto loud = [&](float v) { return std::abs(v) > peak * .02f; };
        size_t a = size_t(std::find_if(x.begin(), x.end(), loud) - x.begin()), b = x.size() - size_t(std::find_if(x.rbegin(), x.rend(), loud) - x.rbegin());
        a -= std::min(a, size_t(rate * .03));  // silence around the speech would only add to the delay
        b = std::min(x.size(), b + size_t(rate * .15));
        vector<int16_t> out;
        for (size_t n = 0;; n++) {
            double at = double(a) + double(n) * rate / OUT;
            size_t i = size_t(at);
            if (i + 1 >= b) return out;
            float part = float(at - double(i));
            out.push_back(int16_t((x[i] * (1 - part) + x[i + 1] * part) * 32767));
        }
    }

    // Faster when speech waits to be played or to be translated
    float pace() {
        size_t left = 0, more;
        { std::lock_guard l(out_lock); for (auto &q : play) left += q->sound.size() - q->played; }
        { std::lock_guard l(work_lock); more = work.size(); }
        double wait = double(left) / OUT + double(more) * 2;
        return wait > 2 ? 1.2f : wait > .7 ? 1.1f : 1;
    }

    void speak() {
        while (true) {
            Shared p;
            {
                std::unique_lock l(work_lock);
                work_more.wait(l, [&] { return stop || !work.empty(); });
                if (stop) return;
                p = work.front();
                work.pop_front();
            }
            try {
                auto t = Clock::now();
                p->said = first->text(p->heard);
                if (second) p->said = second->text(p->said);
                p->mt = ms_since(t);
                t = Clock::now();
                string numbers = voice_numbers(voice, tgt, p->said, models);
                if (!numbers.empty()) {
                    vector<float> x;
                    mouth->pace = pace();
                    int rate = mouth->say(numbers, x);
                    p->sound = to_out(x, rate);
                }
                p->voice = ms_since(t);
            } catch (const std::exception &e) { p->error = e.what(); }
            tell(p);
            if (p->sound.empty()) { p->ready = true; continue; }
            std::lock_guard l(out_lock);
            play.push_back(p);
        }
    }
};

extern "C" ab_live *ab_live_open(const char *kind, const char *src, const char *tgt, const char *models, int threads, char *err, int err_len) {
    string k = kind, s = src, t = string(tgt).substr(0, 2), speaker = string(tgt).size() > 3 ? tgt + 3 : t == "ru" ? "16" : "8", home = models;
    try {
        auto open = [&](const string &engine, const string &lang, int n) {
            char why[500] = "";
            ab_engine *e = ab_open(engine.c_str(), lang.c_str(), models, n, why, sizeof why);
            if (!e) throw std::runtime_error(engine + " " + lang + ": " + why);
            return std::unique_ptr<ab_engine>(e);
        };
        if (s == t) throw std::runtime_error("the two languages are the same");
        if (k == "tinyasr-live") throw std::runtime_error("tinyasr-live is not for pieces");
        auto l = std::make_unique<ab_live>();
        l->timed = k == "tinyasr";
        l->tgt = t;
        l->models = home;
        l->voice = t == "ru" ? "silero" : "supertonic";
        l->vad = std::make_unique<Vad>(home + "/tinyasr/silero_vad.onnx");
        l->ears = open(k, s, threads);
        if (s == "en" || t == "en") l->first = open("firefox", s + "-" + t, threads);
        else {
            l->first = open("firefox", s + "-en", threads);
            l->second = open("firefox", "en-" + t, threads);
        }
        l->mouth = open(l->voice, t + "-" + speaker + (t == "ru" ? "" : "-5"), 2);
        voice_numbers(l->voice, t, t == "ru" ? "да" : "a", home);  // loads the dictionaries
        auto *p = l.get();
        l->listener = std::thread([p] { p->listen(); });
        l->speaker = std::thread([p] { p->speak(); });
        return l.release();
    } catch (const std::exception &e) {
        snprintf(err, size_t(err_len), "%s", e.what());
        return nullptr;
    }
}

extern "C" void ab_live_push(ab_live *l, const int16_t *pcm, int count) {
    {
        std::lock_guard g(l->in_lock);
        for (int i = 0; i < count; i++) l->fresh.push_back(pcm[i] / 32768.f);
        l->pushed += double(count) / RATE;
        l->pushed_at = Clock::now();
    }
    l->in_more.notify_one();
}

extern "C" int ab_live_pull(ab_live *l, int16_t *out, int count) {
    memset(out, 0, size_t(count) * 2);
    std::unique_lock g(l->out_lock, std::try_to_lock);
    if (!g) return 0;
    int n = 0;
    while (n < count && !l->play.empty()) {
        Piece &p = *l->play.front();
        if (!p.played) {
            p.late = ms_since(p.spoken);
            size_t left = 0;
            for (auto &q : l->play) left += q->sound.size();
            p.waiting = double(left - p.sound.size()) * 1000 / OUT;
            p.ready = true;
        }
        size_t m = std::min(size_t(count - n), p.sound.size() - p.played);
        memcpy(out + n, p.sound.data() + p.played, m * 2);
        p.played += m;
        n += int(m);
        if (p.played == p.sound.size()) l->play.pop_front();
    }
    return n;
}

extern "C" char *ab_live_event(ab_live *l) {
    Shared p;
    {
        std::lock_guard g(l->event_lock);
        if (l->events.empty() || !l->events.front()->ready) return nullptr;
        p = l->events.front();
        l->events.pop_front();
    }
    if (!p->error.empty() && p->heard.empty()) return strdup(("{\"error\":" + quote(p->error) + "}").c_str());
    char tail[240];
    snprintf(tail, sizeof tail, ",\"pieceSeconds\":%.2f,\"asrMs\":%.1f,\"mtMs\":%.1f,\"voiceMs\":%.1f,\"lateMs\":%.1f,\"waitingMs\":%.1f", p->seconds, p->asr, p->mt, p->voice, p->late, p->waiting);
    return strdup(("{\"heard\":" + quote(p->heard) + ",\"said\":" + quote(p->said) + tail + (p->error.empty() ? "" : ",\"error\":" + quote(p->error)) + "}").c_str());
}

extern "C" void ab_live_close(ab_live *l) { delete l; }
