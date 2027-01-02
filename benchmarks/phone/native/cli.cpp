// Runs one file or one sentence on the Mac, to check bench.cpp against asr_bench.py and mt_bench.py.
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <string>
#include <thread>
#include <vector>

#include "bench.h"

// bench live KIND SRC-TGT MODELS OUT.pcm FILE.pcm...: the files as one talk at the speed of speech, the translation goes to OUT.pcm (48 kHz)
static int live(int argc, char **argv) {
    char err[500] = "";
    ab_live *l = ab_live_open(argv[2], std::string(argv[3], 2).c_str(), argv[3] + 3, argv[4], 4, err, sizeof err);
    if (!l) return fprintf(stderr, "%s\n", err), 1;
    std::vector<int16_t> talk, part(1600), sound(4800);
    for (int i = 6; i < argc; i++) {
        FILE *f = fopen(argv[i], "rb");
        if (!f) return fprintf(stderr, "cannot read %s\n", argv[i]), 1;
        for (size_t n; (n = fread(part.data(), 2, part.size(), f));) talk.insert(talk.end(), part.begin(), part.begin() + long(n));
        fclose(f);
    }
    talk.resize(talk.size() + 16000 * 8);  // silence at the end, to hear the last piece out
    FILE *out = fopen(argv[5], "wb");
    auto next = std::chrono::steady_clock::now();
    for (size_t i = 0; i + 1600 <= talk.size(); i += 1600) {
        std::this_thread::sleep_until(next += std::chrono::milliseconds(100));
        ab_live_push(l, talk.data() + i, 1600);
        ab_live_pull(l, sound.data(), 4800);
        fwrite(sound.data(), 2, 4800, out);
        while (char *e = ab_live_event(l)) {
            printf("%.1f %s\n", i / 16000., e);
            ab_string_free(e);
        }
    }
    fclose(out);
    ab_live_close(l);
    return 0;
}

int main(int argc, char **argv) {
    if (argc > 6 && !strcmp(argv[1], "live")) return live(argc, argv);
    if (argc < 5) return fprintf(stderr, "bench KIND LANG MODELS FILE.pcm|TEXT...\n"), 2;
    char err[500] = "";
    ab_engine *e = ab_open(argv[1], argv[2], argv[3], 4, err, sizeof err);
    if (!e) return fprintf(stderr, "%s\n", err), 1;
    for (int i = 4; i < argc; i++) {
        char *r = strstr(argv[i], ".pcm") ? ab_audio(e, argv[i], 0) : ab_text(e, argv[i]);
        puts(r ? r : "FAILED");
        ab_string_free(r);
    }
    fprintf(stderr, "%s, peak %.0f MB\n", ab_info(e), ab_peak_mb());
    ab_close(e);
}
