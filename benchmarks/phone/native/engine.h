// What every engine behind bench.h is made of.
#pragma once
#include <chrono>
#include <stdexcept>
#include <string>
#include <thread>
#include <vector>

using Clock = std::chrono::steady_clock;
inline double ms_since(Clock::time_point t) { return std::chrono::duration<double, std::milli>(Clock::now() - t).count(); }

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
    Clock::time_point next{};    // end of the sound heard so far
    std::string info = "CPU";    // where the model runs
    virtual ~ab_engine() = default;
    virtual std::string audio(const Sound &, double &) { throw std::runtime_error("not a recognizer"); }
    virtual std::string text(const std::string &) { throw std::runtime_error("not a translator"); }
    float pace = 1;  // of a voice: 1.1 is faster. Silero and Supertonic only
    virtual int say(const std::string &, std::vector<float> &) { throw std::runtime_error("not a voice"); }  // fills the sound, returns its rate
};

std::string quote(const std::string &);  // a JSON string

// silero, supertonic, pokka, pocket; nullptr for any other kind. lang is language-voice, such as el-8 or el-8-4 (4 steps).
// text() takes numbers prepared by voices.py and answers {"ms", "first", "seconds"}: all the work, the work
// until the first piece of sound, the length of the sound. The sound itself goes to results/KIND_LANG_N.pcm.
// The numbers a voice reads, made from plain text on the phone. kind: silero (ru) or supertonic (el, en, es).
// models is the folder of all models. Long text is divided into parts by "|". Empty if there is nothing to say.
std::string voice_numbers(const std::string &kind, const std::string &lang, const std::string &text, const std::string &models);

ab_engine *open_voice(const std::string &kind, const std::string &lang, const std::string &models, int threads);
