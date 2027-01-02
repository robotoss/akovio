// Runs one file or one sentence on the Mac, to check bench.cpp against asr_bench.py and mt_bench.py.
#include <cstdio>
#include <cstring>

#include "bench.h"

int main(int argc, char **argv) {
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
