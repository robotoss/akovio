// One small C interface over all engines, the same code on Android, iPhone and Mac.
#pragma once
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif
typedef struct ab_engine ab_engine;
// kind: tinyasr, tinyasr-live, cohere-nano, gigaam-v4, gigaam-multi, firefox, tinytranslate, silero, supertonic, pokka, pocket.
// lang: "ru" for recognition, "ru-en" for translation, "ru-16" for a voice. NULL on failure, the reason goes to err.
ab_engine *ab_open(const char *kind, const char *lang, const char *models, int threads, char *err, int err_len);
// Raw 16 kHz mono 16-bit file. paced = 1 lets the sound arrive at the speed of real speech, back to back
// with the previous call. Returns JSON {"text", "ms": work, "late": ms from the end of the sound to the text}.
char *ab_audio(ab_engine *, const char *path, int paced);
char *ab_text(ab_engine *, const char *text);  // the translation, or for a voice what engine.h says; NULL on failure
void ab_string_free(char *);
void ab_close(ab_engine *);
const char *ab_info(ab_engine *);  // CPU or the name of the graphics backend
// Highest memory of the process so far. Android: resident memory, mapped model files included.
// Apple: the footprint the system limits, mapped files not included. The two are not comparable.
double ab_peak_mb(void);

// The whole live translation: sound from the microphone in, translated speech out. The work runs on its own threads.
typedef struct ab_live ab_live;
// kind: a recognizer above, except tinyasr-live. src, tgt: two different languages of el, ru, en, es. NULL on failure.
// tgt may name a speaker too: ru-16. The voice: silero for ru, supertonic with 5 steps for the others. When the
// translation lags behind, the voice speaks up to a fifth faster. Loading takes seconds.
ab_live *ab_live_open(const char *kind, const char *src, const char *tgt, const char *models, int threads, char *err, int err_len);
// Microphone sound, 16 kHz mono. Any length. Returns at once.
void ab_live_push(ab_live *, const int16_t *pcm, int count);
// Sound for the headphones, 48 kHz mono. Always fills all of out, with silence when there is nothing to say; never waits for a model.
// Returns how many samples are speech.
int ab_live_pull(ab_live *, int16_t *out, int count);
// The next thing that happened, or NULL. JSON {"heard", "said", "pieceSeconds", "asrMs", "mtMs", "voiceMs",
// "lateMs": from the end of the last word to the first sound in the headphones, "waitingMs": speech still to be played},
// or {"error"}. An event comes when its speech starts to play.
char *ab_live_event(ab_live *);
void ab_live_close(ab_live *);
#ifdef __cplusplus
}
#endif
