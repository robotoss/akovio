// One small C interface over all engines, the same code on Android, iPhone and Mac.
#pragma once
#ifdef __cplusplus
extern "C" {
#endif
typedef struct ab_engine ab_engine;
// kind: tinyasr, tinyasr-live, cohere-nano, gigaam-v4, firefox, tinytranslate.
// lang: "ru" for recognition, "ru-en" for translation. NULL on failure, the reason goes to err.
ab_engine *ab_open(const char *kind, const char *lang, const char *models, int threads, char *err, int err_len);
// Raw 16 kHz mono 16-bit file. paced = 1 lets the sound arrive at the speed of real speech, back to back
// with the previous call. Returns JSON {"text", "ms": work, "late": ms from the end of the sound to the text}.
char *ab_audio(ab_engine *, const char *path, int paced);
char *ab_text(ab_engine *, const char *text);  // the translation, NULL on failure
void ab_string_free(char *);
void ab_close(ab_engine *);
const char *ab_info(ab_engine *);  // CPU or the name of the graphics backend
// Highest memory of the process so far. Android: resident memory, mapped model files included.
// Apple: the footprint the system limits, mapped files not included. The two are not comparable.
double ab_peak_mb(void);
#ifdef __cplusplus
}
#endif
