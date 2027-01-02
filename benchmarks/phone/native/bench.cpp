#include "bench.h"

#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <memory>
#include <stdexcept>
#include <string>
#include <thread>
#include <vector>

#ifdef __APPLE__
#include <mach/mach.h>
#endif

#include "tinyasr.h"
#include "tinytranslate.h"
#include "transcribe.h"
#include "translate_kit/translate_kit.h"

using Clock = std::chrono::steady_clock;
using std::string;

static double ms_since(Clock::time_point t) { return std::chrono::duration<double, std::milli>(Clock::now() - t).count(); }

static string quote(const string &s) {
    string out = "\"";
    for (unsigned char c : s) {
        if (c == '"' || c == '\\') { out += '\\'; out += char(c); }
        else if (c < 0x20) { char b[8]; snprintf(b, sizeof b, "\\u%04x", c); out += b; }
        else out += char(c);
    }
    return out + "\"";
}

// Sound that arrives in pieces: with pace on, a piece is not available before it would have been spoken.
struct Sound {
    std::vector<float> pcm;
    Clock::time_point start;  // when the first sample was spoken
    bool paced;
    void wait(size_t samples) const {
        if (paced) std::this_thread::sleep_until(start + std::chrono::microseconds(samples * 1000000 / 16000));
    }
};

struct ab_engine {
    Clock::time_point next{};  // end of the sound heard so far
    string info = "CPU";       // where the model runs
    virtual ~ab_engine() = default;
    virtual string audio(const Sound &, double &) { throw std::runtime_error("not a recognizer"); }
    virtual string text(const string &) { throw std::runtime_error("not a translator"); }
};

namespace {

struct TinyAsr : ab_engine {
    tinyasr_models *m;
    string lang;
    bool live;
    char err[500] = "";
    TinyAsr(const string &home, string l, int threads, bool live) : lang(std::move(l)), live(live) {
        string pack = lang == "el" ? "el" : lang == "es" ? "en-es-it-pt" : "en-ru-uk";
        m = tinyasr_load_file((home + "/" + pack + ".tzf").c_str(), (home + "/silero_vad.onnx").c_str(), err, sizeof err);
        if (!m) throw std::runtime_error(err);
        tinyasr_set_threads(m, threads);
    }
    ~TinyAsr() override { tinyasr_free(m); }
    // The library answers with JSON lists. They are passed on untouched and read by the script on the Mac.
    string audio(const Sound &s, double &work) override {
        string events;
        auto add = [&](const char *j) { if (j && strcmp(j, "[]") && (!live || strstr(j, "\"commit\"") || strstr(j, "\"replace\""))) events += (events.empty() ? "" : ",") + string(j); };
        if (live) {
            tinyasr_session *t = tinyasr_session_new(m, lang.c_str(), nullptr, 0, 0, err, sizeof err);
            if (!t) throw std::runtime_error(err);
            for (size_t i = 0; i < s.pcm.size(); i += 1600) {
                size_t n = std::min<size_t>(1600, s.pcm.size() - i);
                s.wait(i + n);
                auto a = Clock::now();
                add(tinyasr_session_push(t, s.pcm.data() + i, n));
                work += ms_since(a);
            }
            auto a = Clock::now();
            add(tinyasr_session_finish(t));
            work += ms_since(a);
            tinyasr_session_free(t);
        } else {
            s.wait(s.pcm.size());
            auto a = Clock::now();
            tinyasr_file *f = tinyasr_file_new(m, lang.c_str(), 0, err, sizeof err);
            if (!f) throw std::runtime_error(err);
            tinyasr_file_push(f, s.pcm.data(), s.pcm.size());
            tinyasr_file_finish(f);
            while (const char *j = tinyasr_file_next(f)) add(j);
            tinyasr_file_free(f);
            work += ms_since(a);
        }
        return (live ? "{\"live\":[" : "{\"file\":[") + events + "]}";
    }
};

struct Transcribe : ab_engine {
    transcribe_session *s = nullptr;
    string lang;
    Transcribe(const string &file, string l, int threads) : lang(std::move(l)) {
        transcribe_log_set([](transcribe_log_level, const char *, void *) {}, nullptr);
        transcribe_session_params p;
        transcribe_session_params_init(&p);
        p.n_threads = threads;
        auto st = transcribe_open(file.c_str(), nullptr, &p, &s);
        if (st != TRANSCRIBE_OK) throw std::runtime_error(transcribe_status_string(st));
        info = transcribe_model_backend(transcribe_get_model(s));
    }
    ~Transcribe() override { transcribe_close(s); }
    string audio(const Sound &a, double &work) override {
        a.wait(a.pcm.size());
        auto t = Clock::now();
        transcribe_run_params p;
        transcribe_run_params_init(&p);
        if (!lang.empty()) p.language = lang.c_str();
        auto st = transcribe_run(s, a.pcm.data(), int(a.pcm.size()), &p);
        if (st != TRANSCRIBE_OK) throw std::runtime_error(transcribe_status_string(st));
        work += ms_since(t);
        return transcribe_full_text(s);
    }
};

struct Firefox : ab_engine {
    tk_context *ctx = nullptr;
    tk_model *m = nullptr;
    static void check(tk_status s) { if (s) throw std::runtime_error(tk_last_error()); }
    Firefox(const string &home, const string &src, const string &tgt) {
        string pair = src + tgt, d = home + "/" + src + "-" + tgt, model = d + "/model.bin", vocab = d + "/vocab.spm", lex = d + "/lex.bin";
        check(tk_init(&ctx));
        const char *vocabs[] = {vocab.c_str()};
        tk_model_spec spec{src.c_str(), tgt.c_str(), model.c_str(), vocabs, 1, lex.c_str(), nullptr, 1};
        check(tk_load_model(ctx, &spec, &m));
    }
    ~Firefox() override { tk_model_close(m); tk_shutdown(ctx); }
    string text(const string &in) override {
        tk_translation_result r{};
        check(tk_translate(m, in.c_str(), 0, &r));
        string out = r.text;
        tk_translation_result_free(&r);
        return out;
    }
};

struct TinyTranslate : ab_engine {
    tinytranslate_core *core;
    tinytranslate_translator *t;
    TinyTranslate(const string &home, const string &src, const string &tgt, int threads) {
        char err[500] = "";
        auto f = [&](const string &n) { return home + "/" + n + ".ttpack"; };
        core = tinytranslate_core_load_file(f("core").c_str(), err, sizeof err);
        t = core ? tinytranslate_load_file(core, f(src).c_str(), f(src + "_in").c_str(), f(tgt).c_str(), f(tgt + "_out").c_str(), err, sizeof err) : nullptr;
        if (!t) throw std::runtime_error(err);
        tinytranslate_set_threads(t, threads);
    }
    ~TinyTranslate() override { tinytranslate_free(t); tinytranslate_core_free(core); }
    string text(const string &in) override {
        char *p = tinytranslate_translate(t, in.data(), in.size(), 0, 0, 0, nullptr);
        if (!p) throw std::runtime_error("no translation");
        string out = p;
        tinytranslate_string_free(p);
        return out;
    }
};

std::vector<float> read_pcm(const char *path) {
    FILE *f = fopen(path, "rb");
    if (!f) throw std::runtime_error(string("cannot read ") + path);
    fseek(f, 0, SEEK_END);
    std::vector<int16_t> raw(ftell(f) / 2);
    rewind(f);
    size_t n = fread(raw.data(), 2, raw.size(), f);
    fclose(f);
    std::vector<float> out(n);
    for (size_t i = 0; i < n; i++) out[i] = raw[i] / 32768.f;
    return out;
}

}  // namespace

extern "C" ab_engine *ab_open(const char *kind, const char *lang, const char *models, int threads, char *err, int err_len) {
    string k = kind, l = lang, home = models;
    try {
        if (k == "tinyasr" || k == "tinyasr-live") return new TinyAsr(home + "/tinyasr", l, threads, k == "tinyasr-live");
        if (k == "cohere-nano") return new Transcribe(home + "/" + k + ".gguf", l, threads);
        if (k == "gigaam-v4") return new Transcribe(home + "/" + k + ".gguf", "", threads);  // finds the language itself
        string src = l.substr(0, 2), tgt = l.substr(l.size() - 2);
        if (k == "firefox") return new Firefox(home + "/firefox", src, tgt);
        if (k == "tinytranslate") return new TinyTranslate(home + "/tinytranslate", src, tgt, threads);
        throw std::runtime_error("unknown engine " + k);
    } catch (const std::exception &e) {
        snprintf(err, err_len, "%s", e.what());
        return nullptr;
    }
}

extern "C" char *ab_audio(ab_engine *e, const char *path, int paced) {
    try {
        Sound s{read_pcm(path), {}, paced != 0};
        if (e->next == Clock::time_point{} || !paced) e->next = Clock::now();
        s.start = e->next;
        e->next += std::chrono::microseconds(s.pcm.size() * 1000000 / 16000);
        double work = 0;
        string text = e->audio(s, work);
        char tail[160];
        snprintf(tail, sizeof tail, ",\"ms\":%.1f,\"late\":%.1f,\"seconds\":%.2f}", work, paced ? ms_since(e->next) : 0.0, s.pcm.size() / 16000.0);
        return strdup(("{\"text\":" + quote(text) + tail).c_str());
    } catch (const std::exception &x) {
        return strdup(("{\"error\":" + quote(x.what()) + "}").c_str());
    }
}

extern "C" char *ab_text(ab_engine *e, const char *text) {
    try { return strdup(e->text(text).c_str()); } catch (const std::exception &) { return nullptr; }
}
extern "C" void ab_string_free(char *s) { free(s); }
extern "C" void ab_close(ab_engine *e) { delete e; }
extern "C" const char *ab_info(ab_engine *e) { return e->info.c_str(); }

extern "C" double ab_peak_mb(void) {
#ifdef __APPLE__
    task_vm_info_data_t v{};
    mach_msg_type_number_t n = TASK_VM_INFO_COUNT;
    if (task_info(mach_task_self(), TASK_VM_INFO, reinterpret_cast<task_info_t>(&v), &n)) return -1;
    return v.ledger_phys_footprint_peak / 1e6;
#else
    double kb = -1;
    if (FILE *f = fopen("/proc/self/status", "r")) {
        for (char line[256]; fgets(line, sizeof line, f);) sscanf(line, "VmHWM: %lf", &kb);
        fclose(f);
    }
    return kb < 0 ? -1 : kb * 1024 / 1e6;
#endif
}
