#!/usr/bin/env python3
"""Live-speech bench for step 1: every model hears one and the same playback.

    benchmarks/.cache/venv/bin/python benchmarks/live_bench.py run MODEL LANG CLIP SOUND.f32 REFERENCE.txt
    benchmarks/.cache/venv/bin/python benchmarks/live_bench.py translate MODEL LANG CLIP REFERENCE.txt ENGLISH.txt
    python3 benchmarks/live_bench.py score       table of everything in benchmarks/out/live
    benchmarks/.cache/venv/bin/python benchmarks/live_bench.py selftest

SOUND.f32 comes from tap.swift (16 kHz mono float) and REFERENCE.txt holds the subtitles of the same
stretch. Keep both on a memory disk: only counts are written here, never sound or text.
"""
import argparse
import json
import re
import tempfile
import time
from pathlib import Path

import asr_bench as A

OUT = A.ROOT / "benchmarks" / "out" / "live"


# Hesitations: some subtitles keep them, some models drop them, the translation does not need them
FILLERS = {l: re.compile(rf"(?<!\w)({w})(?!\w)[.,…]*", re.I) for l, w in
           {"en": "erm|er|um|uh|uhm|hmm|mm", "ru": "э+м*|м{2,}|а{2,}", "es": "eh+|em|mhm|mm+", "el": "ε+|εμ|μμ+"}.items()}


def pieces(pcm, low=15, high=25, rate=16000):
    """Cut at the quietest 0.2 s between low and high seconds. All models get the same pieces."""
    import numpy as np
    start, result, step = 0, [], rate // 5
    while len(pcm) - start > high * rate:
        zone = pcm[start + low * rate:start + high * rate]
        loud = (zone[:len(zone) // step * step].reshape(-1, step) ** 2).mean(1)
        cut = start + low * rate + int(np.argmin(loud)) * step + step // 2
        result.append((start, cut))
        start = cut
    return result + [(start, len(pcm))]


def trim(reference, text):
    """Drop what was heard before and after the referenced stretch (an ad, the clip running on)."""
    ref, raw = A.words(reference), text.split()
    hyp = [(w, i) for i, token in enumerate(raw) for w in A.words(token)]
    above = [(0, j) for j in range(len(hyp) + 1)]  # (edits, where the match starts): any start is free
    for i, r in enumerate(ref, 1):
        row = [(i, 0)]
        for j, (h, _) in enumerate(hyp, 1):
            row.append(min((above[j - 1][0] + (r != h), above[j - 1][1]), (above[j][0] + 1, above[j][1]), (row[-1][0] + 1, row[-1][1])))
        above = row
    end = min(range(len(above)), key=lambda j: above[j][0])
    start = above[end][1]
    return " ".join(raw[hyp[start][1]:hyp[end - 1][1] + 1]) if end > start else ""


def run(a):
    import numpy as np
    import soundfile
    engine, langs = A.ENGINE[a.model]
    if a.lang not in langs.split():
        raise SystemExit(f"{a.model} does not know {a.lang}")
    pcm = np.fromfile(a.sound, dtype=np.float32)
    with tempfile.TemporaryDirectory(dir=Path(a.sound).parent) as tmp:  # stays on the memory disk
        files = []
        for i, (x, y) in enumerate(pieces(pcm)):
            files.append(f"{tmp}/{i:03}.wav")
            soundfile.write(files[-1], pcm[x:y], 16000, subtype="PCM_16")
        start = time.perf_counter()
        text = " ".join(t for t, _ in engine(a.model, a.lang, files))
        wall = time.perf_counter() - start
    Path(a.sound).with_name(f"{a.clip}_{a.model}.txt").write_text(text)
    reference = Path(a.reference).read_text()
    reference, text = FILLERS[a.lang].sub(" ", reference), FILLERS[a.lang].sub(" ", text)
    t = A.measure([{"reference": reference, "output": trim(reference, text)}], a.lang)
    OUT.mkdir(parents=True, exist_ok=True)
    meta = {"model": a.model, "lang": a.lang, "clip": a.clip, "audioSeconds": round(len(pcm) / 16000, 1), "wallSeconds": round(wall, 1),
            "reference": "subtitles", "date": time.strftime("%Y-%m-%d")}
    (OUT / f"{a.clip}_{a.model}.json").write_text(json.dumps({"meta": meta, "counts": t}, indent=1))
    print(f"{a.clip} {a.model}: word errors {100 * t['errors'] / t['words']:.1f}% of {t['words']}, {wall:.0f} s", flush=True)


def translate(a):
    """Into English, sentence by sentence: the correct subtitles and what every recognition model heard."""
    import mt_bench as T
    folder, reference, english = Path(a.reference).parent, Path(a.reference).read_text(), Path(a.english).read_text()
    texts = {"subtitles": reference} | {p.stem.removeprefix(f"{a.clip}_"): trim(reference, p.read_text()) for p in sorted(folder.glob(f"{a.clip}_*.txt"))}
    t, result = T.TRANSLATOR[a.model](a.lang, "en"), {}
    for name, text in texts.items():
        out = " ".join(t(s) for s in re.split(r"(?<=[.!?…])\s+", text) if s.strip())
        result[name] = round(T.chrf([(out, english)]), 1)  # one score for the whole stretch
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{a.clip}_mt-{a.model}.json").write_text(json.dumps({"meta": {"translator": a.model, "lang": a.lang, "clip": a.clip,
                                                                  "date": time.strftime("%Y-%m-%d")}, "chrF": result}, indent=1))
    print(a.clip, a.model, result, flush=True)


def score(_):
    print("| lang | clip | model | seconds | words | WER % | numbers lost | negations lost | negations added |\n|---|---|---|---|---|---|---|---|---|")
    table = [json.loads(p.read_text()) for p in OUT.glob("*.json")]
    translated = [d for d in table if "chrF" in d]
    table = [d for d in table if "counts" in d]
    for d in sorted(table, key=lambda d: (d["meta"]["lang"], d["meta"]["clip"], d["counts"]["errors"])):
        m, t = d["meta"], d["counts"]
        print(f"| {m['lang']} | {m['clip']} | {m['model']} | {m['audioSeconds']} | {t['words']} | {100 * t['errors'] / t['words']:.1f} | "
              f"{t['numbersMissed']}/{t['numbers']} | {t['negationsLost']}/{t['negations']} | {t['negationsAdded']} |")
    print("\n| clip | translator | input | chrF |\n|---|---|---|---|")
    for d in sorted(translated, key=lambda d: (d["meta"]["clip"], d["meta"]["translator"])):
        for name, c in d["chrF"].items():
            print(f"| {d['meta']['clip']} | {d['meta']['translator']} | {name} | {c} |")


def selftest(_):
    import numpy as np
    pcm = np.ones(16000 * 60, dtype=np.float32)
    pcm[16000 * 20:16000 * 20 + 6400] = 0
    cuts = pieces(pcm)
    assert cuts[0][0] == 0 and cuts[-1][1] == len(pcm) and all(a[1] == b[0] for a, b in zip(cuts, cuts[1:]))
    assert 20 <= cuts[0][1] / 16000 <= 20.4 and all(y - x <= 25 * 16000 for x, y in cuts)
    assert pieces(pcm[:16000]) == [(0, 16000)]
    assert A.words(FILLERS["en"].sub(" ", "Erm... her, er, number")) == ["her", "number"]
    assert A.words(FILLERS["ru"].sub(" ", "Эээ, это ммм… метро")) == ["это", "метро"] and A.words(FILLERS["el"].sub(" ", "Ε, είναι")) == ["είναι"]
    assert trim("b c d", "ad ad B, x d. tail") == "B, x d." and trim("a b", "a b") == "a b" and trim("a", "") == ""
    print("selftest passed")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(required=True)
    r = s.add_parser("run")
    r.add_argument("model", choices=A.ENGINE)
    r.add_argument("lang", choices=A.FLEURS)
    for name in ("clip", "sound", "reference"):
        r.add_argument(name)
    r.set_defaults(fn=run)
    r = s.add_parser("translate")
    r.add_argument("model", choices=("firefox", "tinytranslate"))
    r.add_argument("lang", choices=("el", "ru", "es"))
    for name in ("clip", "reference", "english"):
        r.add_argument(name)
    r.set_defaults(fn=translate)
    s.add_parser("score").set_defaults(fn=score)
    s.add_parser("selftest").set_defaults(fn=selftest)
    args = p.parse_args()
    args.fn(args)
