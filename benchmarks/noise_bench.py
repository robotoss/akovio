#!/usr/bin/env python3
"""The same recordings as asr_bench.py, made harder: other people talking, a phone far away in a room.

    PY=.cache/venv/bin/python
    $PY noise_bench.py run MODEL LANG [CONDITION ...]   150 sentences, every condition by default
    $PY noise_bench.py score
    $PY noise_bench.py listen                            one sentence in every condition, to check by ear
    $PY noise_bench.py selftest

Everything is computed from FLEURS, nothing is recorded:
  babble20, babble10, babble5   eight other people read aloud at once, 20, 10 or 5 dB quieter than the speaker
  far                           the speaker is 3 m from the phone in a room with an echo of 0.5 s
  far+babble10                  both
This is not a real street: no wind, cars or music, and nobody raises their voice because of the noise.
"""
import argparse
import json
import tempfile
import time
import zlib
from pathlib import Path

import numpy as np

from asr_bench import CACHE, ENGINE, FLEURS, ROOT, audio, measure, rows

OUT = ROOT / "benchmarks" / "out" / "noise"
CONDITIONS = ("clean", "babble20", "babble10", "babble5", "far", "far+babble10")
SENTENCES, ECHO, DISTANCE, RATE = 150, 0.5, 3.0, 16000


def level(x):
    """Loudness of the speech itself: the mean power of the louder half of 20 ms pieces."""
    n = len(x) // 320 * 320
    power = np.sort((x[:n].reshape(-1, 320) ** 2).mean(1))
    return float(np.sqrt(power[len(power) // 2:].mean()))


def babble(seconds, lang, chance):
    """Eight voices at once, from the recordings of all four languages that are not in the test sentences."""
    total = np.zeros(seconds, np.float32)
    for _ in range(8):
        voice = np.zeros(0, np.float32)
        while len(voice) < seconds + RATE:
            x = audio(chance.choice(others()))
            voice = np.concatenate([voice, x / max(level(x), 1e-6)])
        at = chance.integers(0, len(voice) - seconds)
        total += voice[at:at + seconds]
    return total


def others(known=[]):
    if not known:
        for l, code in FLEURS.items():
            used = {Path(r["wav"]).name for r in rows(l, 0)}
            files = sorted(f for f in (CACHE / "fleurs" / code / "test").glob("*.wav") if f.name not in used)
            known.extend(map(str, files))
    return known


def room(chance):
    """A simple room: the direct sound, then an echo that fades by 60 dB in ECHO seconds. At DISTANCE metres
    the echo carries more power than the direct sound (critical distance about 0.9 m for a room of 60 m3)."""
    n = int(ECHO * RATE)
    tail = chance.normal(size=n) * 10 ** (-3 * np.arange(n) / n)
    tail[:int(.003 * RATE)] = 0
    tail *= np.sqrt((DISTANCE / .9) ** 2 / (tail ** 2).sum())
    tail[0] = 1
    return tail


def spoil(x, condition, lang, seed):
    from scipy.signal import fftconvolve
    chance = np.random.default_rng(zlib.crc32(seed.encode()))  # the same noise for every model
    if "far" in condition:
        x = fftconvolve(x, room(chance))[:len(x) + RATE // 2]
    if "babble" in condition:
        noise = babble(len(x), lang, chance)
        x = x + noise * (level(x) / level(noise) * 10 ** (-int(condition.split("babble")[1]) / 20))
    return (x * min(1, .9 / max(abs(x).max(), 1e-6)) if condition != "clean" else x).astype(np.float32)


def run(a):
    import soundfile as sf
    engine, langs = ENGINE[a.model]
    if a.lang not in langs.split():
        raise SystemExit(f"{a.model} does not know {a.lang}")
    data = rows(a.lang, 0)[:SENTENCES]
    OUT.mkdir(parents=True, exist_ok=True)
    for condition in a.conditions or CONDITIONS:
        with tempfile.TemporaryDirectory() as d:
            files = []
            for r in data:
                files.append(f"{d}/{r['id']}.wav")
                sf.write(files[-1], spoil(audio(r["wav"]), condition, a.lang, f"{a.lang}{r['id']}"), RATE, subtype="PCM_16")
            result = [{"id": r["id"], "reference": r["reference"], "output": text} for r, (text, _) in zip(data, engine(a.model, a.lang, files), strict=True)]
        meta = {"model": a.model, "lang": a.lang, "condition": condition, "sentences": len(data), "date": time.strftime("%Y-%m-%d")}
        (OUT / f"{a.model}_{a.lang}_{condition}.json").write_text(json.dumps({"meta": meta, "rows": result}, ensure_ascii=False, indent=1))
        t = measure(result, a.lang)
        print(a.model, a.lang, condition, f"{100 * t['errors'] / t['words']:.1f}%", flush=True)


def score(_):
    got = {}
    for f in OUT.glob("*.json"):
        d = json.loads(f.read_text())
        m = d["meta"]
        got[m["lang"], m["model"], m["condition"]] = measure(d["rows"], m["lang"])
    print("misheard words, % / numbers lost / negations lost / empty answers")
    print("| lang | model | " + " | ".join(CONDITIONS) + " |\n|" + "---|" * (len(CONDITIONS) + 2))
    for l, model in sorted({k[:2] for k in got}):
        cells = [got.get((l, model, c)) for c in CONDITIONS]
        print(f"| {l} | {model} | " + " | ".join(f"{100 * t['errors'] / t['words']:.1f} / {t['numbersMissed']} of {t['numbers']} / {t['negationsLost']} of {t['negations']} / {t['empty']}" if t else "-" for t in cells) + " |")


def listen(_):
    import soundfile as sf
    (OUT / "listen").mkdir(parents=True, exist_ok=True)
    for l in FLEURS:
        r = rows(l, 1)[0]
        for c in CONDITIONS:
            sf.write(OUT / "listen" / f"{l}_{c}.wav", spoil(audio(r["wav"]), c, l, f"{l}{r['id']}"), RATE)
    print(OUT / "listen")


def selftest(_):
    chance = np.random.default_rng(0)
    x = audio(rows("en", 1)[0]["wav"])
    noise = babble(len(x), "en", chance)
    for db in (20, 5):
        mixed = spoil(x, f"babble{db}", "en", "s")
        k = float(np.dot(mixed, x) / np.dot(x, x))  # undo the loudness change
        rest = mixed / k - x
        assert abs(20 * np.log10(level(x) / level(rest)) - db) < 1, db
    assert np.array_equal(spoil(x, "clean", "en", "s"), x)
    assert np.array_equal(spoil(x, "far+babble10", "en", "s"), spoil(x, "far+babble10", "en", "s"))
    h = room(chance)
    assert 9 < 10 * np.log10((h[1:] ** 2).sum()) < 12  # the echo is louder than the direct sound
    assert len(others()) > 100 and not {Path(f).name for f in others()} & {Path(r["wav"]).name for l in FLEURS for r in rows(l, 0)}
    print("selftest passed")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(required=True)
    r = s.add_parser("run")
    r.add_argument("model", choices=ENGINE)
    r.add_argument("lang", choices=FLEURS)
    r.add_argument("conditions", nargs="*")
    r.set_defaults(fn=run)
    for name, fn in (("score", score), ("listen", listen), ("selftest", selftest)):
        s.add_parser(name).set_defaults(fn=fn)
    args = p.parse_args()
    args.fn(args)
