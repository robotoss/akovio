#!/usr/bin/env python3
"""How should live speech be cut into pieces for recognition and translation?

The FLEURS recordings of the other benches are joined by ten into streams of about two minutes.
Every way of cutting hears a stream only up to "now", as it would on a phone.

    PY=.cache/venv/bin/python
    $PY chunk_bench.py run tinyasr el tune       every way, first 100 sentences
    $PY chunk_bench.py run tinyasr el test pause6 w2-3-1c   chosen ways, the other 225
    $PY chunk_bench.py translate tinyasr el ru test pause6  pieces through English with Firefox
    $PY chunk_bench.py score
    $PY chunk_bench.py selftest

Ways. whole: every recording as it is, the best case, nothing is cut. fixedN: every N s.
pauseN: at a pause of 0.25 s once the piece has 1.5 s, at the latest after N s, then at the quietest
point of the last 2 s. pauseN+: the same, but the model also hears the 3 s before the piece and only
the new words are kept. wS-B-H: every S s the model hears the new sound once more together with the B s
before it, and the words of the last H s wait for the next time. A "c" at the end: words are given out
by parts of a phrase, after a punctuation mark or a pause, and never more than 12 at once.
hybridN: cut at a pause like pauseN+; after N s without one, only the finished part of the phrase is
given out, or all but the last second if there is none, and the rest stays for the next piece.
easeN (tried after the first live listening, worse): like pauseN, but the longer the piece, the shorter the pause that is enough: 0.25 s at 1.5 s,
0.06 s from 4 s on.

The wait is measured from the end of a word in the sound to the moment its piece can be translated.
It includes the recognition time of the slowest phone, a Redmi Note 10: an estimate from its measured
speed, not a measurement.
"""
import argparse
import ctypes
import json
import statistics
import subprocess
import tempfile
import time
from pathlib import Path

from asr_bench import CACHE, ENGINES, FLEURS, MODELS, ROOT, audio, measure, rows

OUT = ROOT / "benchmarks" / "out" / "chunks"
RATE, FRAME = 16000, 512
PHONE = {"tinyasr": {"el": .116, "ru": .050, "en": .046, "es": .039}, "cohere-nano": {"el": .48}, "gigaam-v4": {"ru": .19}}  # s of work per s of sound
SETS = {"tune": slice(0, 100), "test": slice(100, 320), "voices": None}  # voices: other recordings of the sentences
WAYS = ["whole", "fixed3", "fixed5", "pause4", "pause6", "pause8", "pause4+", "pause6+", "pause8+", "w2-3-1"]
PAUSE, LEAST, BEFORE, PART, MOST = .25, 1.5, 3.0, 4, 12


class TinyASR:
    def __init__(self, lang, threads):
        home = MODELS / "TelegramMessenger/TinyASR/models"
        pack = {"el": "el", "es": "en-es-it-pt"}.get(lang, "en-ru-uk")
        lib = self.lib = ctypes.CDLL(str(ENGINES / "tinyasr/target/release/libtinyasr.dylib"))
        p, c, z, u = ctypes.c_void_p, ctypes.c_char_p, ctypes.c_size_t, ctypes.c_uint32
        for f, res, args in (("load_file", p, [c, c, c, z]), ("set_threads", None, [p, u]), ("file_new", p, [p, c, u, c, z]),
                             ("file_push", None, [p, ctypes.POINTER(ctypes.c_float), z]), ("file_finish", None, [p]),
                             ("file_next", c, [p]), ("file_free", None, [p])):
            fn = getattr(lib, f"tinyasr_{f}")
            fn.restype, fn.argtypes = res, args
        self.err, self.lang = ctypes.create_string_buffer(500), lang.encode()
        self.m = lib.tinyasr_load_file(str(home / f"{pack}.tzf").encode(), str(home / "silero_vad.onnx").encode(), self.err, 500)
        if not self.m:
            raise RuntimeError(self.err.value.decode())
        lib.tinyasr_set_threads(self.m, threads)

    def __call__(self, pcm):
        """Words as [text, start, end, join]."""
        f, result = self.lib.tinyasr_file_new(self.m, self.lang, 0, self.err, 500), []
        if not f:
            raise RuntimeError(self.err.value.decode())
        self.lib.tinyasr_file_push(f, pcm.ctypes.data_as(ctypes.POINTER(ctypes.c_float)), len(pcm))
        self.lib.tinyasr_file_finish(f)
        while piece := self.lib.tinyasr_file_next(f):
            result += [[w["text"], w["start"], w["end"], bool(w.get("join"))] for w in json.loads(piece)]
        self.lib.tinyasr_file_free(f)
        return result


def plain(words):
    return "".join(w[0] if w[3] else " " + w[0] for w in words).strip()


def speech(pcm):
    """Probability of speech for every 32 ms, from Silero VAD."""
    import numpy as np
    import onnxruntime as ort
    o = ort.SessionOptions()
    o.intra_op_num_threads = 1
    vad = ort.InferenceSession(str(MODELS / "TelegramMessenger/TinyASR/models/silero_vad.onnx"), o)
    state, tail, result = np.zeros((2, 1, 128), np.float32), np.zeros(64, np.float32), []
    for i in range(0, len(pcm) - FRAME + 1, FRAME):
        part = np.concatenate([tail, pcm[i:i + FRAME]])
        prob, state = vad.run(None, {"input": part[None], "state": state, "sr": np.array(RATE, np.int64)})
        tail = part[-64:]
        result.append(float(prob[0, 0]))
    return result


def cuts(way, seconds, voice):
    """Pieces as (start, end, when the cut is decided), in seconds. Looks only at the past."""
    most, f = float(way.strip("fixedpaus+")), FRAME / RATE
    result, start = [], 0.0
    if way.startswith("fixed"):
        while start < seconds:
            result.append((start, min(start + most, seconds), min(start + most, seconds)))
            start += most
        return result
    quiet, heard = 0.0, 0.0  # s of silence just now, s of speech in this piece
    for i, p in enumerate(voice):
        now = (i + 1) * f
        quiet, heard = (quiet + f, heard) if p < .5 else (0.0, heard + f)
        if heard == 0 and now - start > 1:  # nobody speaks: keep a second, drop the rest
            start = now - 1
        enough = PAUSE - max(0, min(1, (now - start - LEAST) / 2.5)) * (PAUSE - .06) if way.startswith("ease") else PAUSE
        if quiet >= enough and now - start >= LEAST and heard > 0:
            result.append((start, now, now))
            start, heard = now, 0.0
        elif now - start >= most:
            a = max(int((start + LEAST) / f) + 1, i - int(2 / f))
            cut = (min(range(a, i + 1), key=lambda k: voice[k]) + 1) * f
            result.append((start, cut, now))
            start = cut
            heard = sum(v >= .5 for v in voice[int(cut / f):i + 1]) * f
    if heard:
        result.append((start, seconds, seconds))
    return result


def bare(word):
    return "".join(c for c in word.lower() if c.isalnum())


def phrase(words, now, last):
    """How many of the words can be given out now: up to the last good place to stop, or none."""
    good = [i for i in range(1, len(words) + 1) if (words[i - 1][0][-1] in ".!?;:,…" or i < len(words) and words[i][1] - words[i - 1][2] > .4)
            and not (i < len(words) and words[i][3]) and (i >= PART or words[i - 1][0][-1] in ".!?;")]
    if last or words and now - words[-1][2] > 2:  # the speaker is silent
        return len(words)
    if len(words) >= MOST:
        return max([i for i in good if i <= MOST], default=MOST)
    return good[-1] if good else 0


def listen(way, asr, pcm, voice, speed):
    """Pieces as {text, words, at}: at is when the text is ready, by the speed of the slow phone."""
    seconds, result, ready = len(pcm) / RATE, [], 0.0

    def hear(a, b, now):
        nonlocal ready
        words = asr(pcm[int(a * RATE):int(b * RATE)])
        ready = max(ready, now) + (b - a) * speed  # the phone is busy with one piece at a time
        return [[t, s + a, e + a, j] for t, s, e, j in words]

    def add(words):
        if words:
            result.append({"text": plain([[*words[0][:3], False], *words[1:]]), "ends": [round(w[2], 2) for w in words], "at": round(ready, 2)})

    if way[0] == "w":
        step, before, hold = map(float, way[1:].rstrip("c").split("-"))
        done, now, kept = 0.0, 0.0, []
        while now < seconds:
            now = min(now + step, seconds)
            last = now == seconds
            if any(v >= .5 for v in voice[int(done * RATE / FRAME):int(now * RATE / FRAME)]):
                words = hear(max(0, done - before), now, now)
                new = [w for w in words if (w[1] + w[2]) / 2 > done and (last or w[2] <= now - hold)]
                done = new[-1][2] if new else max(done, now - 12)
            else:
                new, ready = [], max(ready, now)
            if not way.endswith("c"):
                add(new)
                continue
            kept += new
            while n := phrase(kept, now, last):
                add(kept[:n])
                kept = kept[n:]
        return result
    if way.startswith("hybrid"):
        most, f = float(way[6:]), FRAME / RATE
        done, quiet, spoken, said, rested = 0.0, 0.0, 0.0, "", True
        for i, p in enumerate(voice):
            now, last = (i + 1) * f, i == len(voice) - 1
            quiet, spoken = (quiet + f, spoken) if p < .5 else (0.0, spoken + f)
            if spoken == 0:
                if now - done > 1:  # nobody speaks: keep a second, drop the rest
                    done = now - 1
                continue
            pause = last or quiet >= PAUSE and now - done >= LEAST
            if not pause and now - done < most:
                continue
            # After a pause the last piece ended in silence, so any word that reaches the cut is new: often a
            # short "not" that the model places a little early. Inside speech the middle of the word decides.
            words = [w for w in hear(max(0, done - BEFORE), now, now) if (w[2] > done - .1 if rested else (w[1] + w[2]) / 2 > done)]
            # the same word may fall on both sides of a cut
            if words and said and words[0][1] < done + .3 and bare(words[0][0]) == said:
                words = words[1:]
            if not pause:
                sure = [w for w in words if w[2] <= now - 1]
                words = sure[:phrase(sure, now, False)] or sure
            add(words)
            said, rested = bare(words[-1][0]) if words else "", pause
            done = now if pause else words[-1][2] if words else now - 1
            spoken = sum(v >= .5 for v in voice[int(done / f):i + 1]) * f
        return result
    for a, b, now in cuts(way, seconds, voice):
        words = hear(max(0, a - BEFORE) if way.endswith("+") else a, b, now)
        add([w for w in words if (w[1] + w[2]) / 2 > a])
    return result


def chosen(lang, part):
    every = rows(lang, 0)
    if part != "voices":
        return every[SETS[part]]
    first, seen, result = {Path(r["wav"]).name for r in every}, set(), []
    known = {r["id"]: r for r in every}
    folder = CACHE / "fleurs" / FLEURS[lang]
    for line in sorted((folder / "test.tsv").read_text().splitlines()):
        number, name, text = line.split("\t")[:3]
        if number in known and name not in first and number not in seen:
            seen.add(number)
            result.append({"id": number, "wav": str(folder / "test" / name), "reference": text})
    return result[:200]


def run(a):
    import numpy as np
    every = chosen(a.lang, a.set)
    groups = [every[i:i + 10] for i in range(0, len(every), 10)]
    sounds = [[audio(r["wav"]) for r in g] for g in groups]
    streams = [np.concatenate(s) for s in sounds]
    cache = OUT / "voice" / f"{a.lang}_{a.set}.json"
    if not cache.exists():
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(json.dumps([speech(s) for s in streams]))
    voices, speed = json.loads(cache.read_text()), a.speed or PHONE[a.model][a.lang]
    asr = TinyASR(a.lang, a.threads) if a.model == "tinyasr" else None
    for way in a.ways or WAYS:
        start = time.perf_counter()
        if way == "whole":
            def parts(i):
                at = np.cumsum([0] + [len(s) / RATE for s in sounds[i]])
                return list(zip(at, at[1:], at[1:]))
        else:
            def parts(i):
                return cuts(way, len(streams[i]) / RATE, voices[i])
        if asr and way != "whole":
            heard = [listen(way, asr, s, v, speed) for s, v in zip(streams, voices)]
        else:
            heard = plainly(a, [(i, p) for i in range(len(groups)) for p in parts(i)], streams, asr, speed)
        result = [{"id": g[0]["id"], "reference": " ".join(r["reference"] for r in g), "output": " ".join(p["text"] for p in h), "pieces": h} for g, h in zip(groups, heard)]
        meta = {"model": a.model, "lang": a.lang, "set": a.set, "way": way, "sentences": len(every), "seconds": round(time.perf_counter() - start, 1)}
        (OUT / f"{a.model}_{a.lang}_{a.set}_{way}.json").write_text(json.dumps({"meta": meta, "rows": result}, ensure_ascii=False))
        print(describe(meta, result), flush=True)


def plainly(a, parts, streams, asr, speed):
    """Pieces without word times: one text per piece. Words are spread evenly to estimate the wait."""
    sounds = [streams[i][int(s * RATE):int(e * RATE)] for i, (s, e, _) in parts]
    if asr:
        texts = [plain(asr(x)) for x in sounds]
    else:
        phone = ROOT / "benchmarks/phone/build"
        texts = []
        with tempfile.TemporaryDirectory() as d:
            files = []
            for n, x in enumerate(sounds):
                files.append(f"{d}/{n}.pcm")
                (x * 32768).clip(-32768, 32767).astype("<i2").tofile(files[-1])
            for n in range(0, len(files), 400):
                out = subprocess.run([phone / "macos/bench", a.model, a.lang, phone / "data/models", *files[n:n + 400]], capture_output=True, text=True, check=True).stdout
                texts += [json.loads(line)["text"].strip() for line in out.splitlines()]
    assert len(texts) == len(parts)
    result, ready = [[] for _ in streams], [0.0] * len(streams)
    for (i, (s, e, now)), t in zip(parts, texts):
        ready[i] = max(ready[i], now) + (e - s) * speed
        if n := len(t.split()):
            result[i].append({"text": t, "ends": [round(float(s + (e - s) * (k + 1) / n), 2) for k in range(n)], "at": round(float(ready[i]), 2)})
    return result


def quantile(v, q):
    return sorted(v)[int(q * (len(v) - 1))] if v else 0


def describe(meta, result):
    t = measure(result, meta["lang"])
    wait = [p["at"] - e for r in result for p in r["pieces"] for e in p["ends"]]
    size = [len(p["ends"]) for r in result for p in r["pieces"]]
    return (f"{meta['model']} {meta['lang']} {meta['set']} {meta['way']:<8} word errors {100 * t['errors'] / t['words']:5.1f}%, "
            f"numbers lost {t['numbersMissed']}/{t['numbers']}, negations lost {t['negationsLost']}/{t['negations']}, "
            f"wait median {statistics.median(wait):.1f} s, 95% {quantile(wait, .95):.1f} s, {statistics.median(size):.0f} words a piece")


def score(_):
    for f in sorted(OUT.glob("*.json")):
        d = json.loads(f.read_text())
        if "way" in d["meta"]:
            print(describe(d["meta"], d["rows"]))


def translate(a):
    """Every piece on its own, through English. chrF is counted over whole streams."""
    from mt_bench import Firefox, chrf, measure as lost
    other = {r["id"]: r["reference"] for r in rows(a.to, 0)}
    every = chosen(a.lang, a.set)
    refs = [" ".join(other[r["id"]] for r in every[i:i + 10]) for i in range(0, len(every), 10)]
    hops = [Firefox(s, t) for s, t in ([(a.lang, "en")] if a.lang != "en" else []) + ([("en", a.to)] if a.to != "en" else [])]
    for way in a.ways or ["whole"]:
        d = json.loads((OUT / f"{a.model}_{a.lang}_{a.set}_{way}.json").read_text())
        data = []
        for r, ref in zip(d["rows"], refs, strict=True):
            out = []
            for text in (p["text"] for p in r["pieces"]):
                for hop in hops:
                    text = hop(text) if text.strip() else ""
                out.append(text)
            data.append({"src": a.lang, "source": r["reference"], "reference": ref, "output": " ".join(out)})
        score = chrf((x["output"], x["reference"]) for x in data)
        t = lost(data, a.to)
        folder = OUT / "mt"
        folder.mkdir(exist_ok=True)
        (folder / f"{a.model}_{a.lang}-{a.to}_{a.set}_{way}.json").write_text(json.dumps({"chrf": score, "rows": data}, ensure_ascii=False))
        print(f"{a.model} {a.lang}-{a.to} {a.set} {way:<8} chrF {score:.1f}, numbers lost {t['numbersLost']}/{t['numbers']}", flush=True)


def selftest(_):
    f = FRAME / RATE
    voice = [1.0] * round(3 / f) + [0.0] * round(.5 / f) + [1.0] * round(9 / f)
    total = len(voice) * f
    got = cuts("pause6", total, voice)
    assert abs(got[0][1] - 3.25) < .1, got           # at the pause
    assert all(b <= now + 1e-9 and now - a <= 6.1 for a, b, now in got), got  # never longer than asked, never from the future
    assert all(abs(x[1] - y[0]) < 1e-9 for x, y in zip(got, got[1:])) and got[-1][1] == total, got  # nothing lost between pieces
    short = [1.0] * round(4 / f) + [0.0] * 3 + [1.0] * round(3 / f)
    assert len(cuts("ease6", len(short) * f, short)) == 2 and abs(cuts("ease6", len(short) * f, short)[0][1] - 4.06) < .05  # a short pause is enough late
    assert cuts("pause6", 10, [0.0] * 312) == []      # silence gives nothing
    assert [round(x[1]) for x in cuts("fixed3", 7, [])] == [3, 6, 7]
    import numpy as np
    said = [["a", 0, 1, False], ["b", 1, 2, False], [".", 2, 2, True], ["c", 3, 5.5, False], ["d", 6, 7, False]]

    def asr(pcm):  # the samples carry their own time, so the mock knows what it hears
        if not len(pcm):
            return []
        a, b = pcm[0], pcm[-1] + 1 / RATE
        return [[t, s - a, e - a, j] for t, s, e, j in said if s >= a - 1e-3 and e <= b + 1e-3]
    pcm = np.arange(8 * RATE) / RATE
    for way in ("w2-3-1", "w2-3-1c", "w1-6-0.5c", "hybrid3", "hybrid6"):
        got = listen(way, asr, pcm, [1.0] * 250, 0)
        assert " ".join(p["text"] for p in got).replace(" .", ".") == "a b. c d", (way, got)  # every word once
    said = [["ja", 0, 2.9, False], ["no", 3.1, 3.27, False], ["es", 3.5, 4, False]]  # "no" begins right after a pause, placed early
    got = listen("hybrid6", asr, np.arange(5 * RATE) / RATE, [1.0] * 92 + [0.0] * 9 + [1.0] * 55, 0)
    assert " ".join(p["text"] for p in got) == "ja no es", got
    print("ok")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(required=True)
    for name, fn in (("run", run), ("translate", translate), ("score", score), ("selftest", selftest)):
        q = s.add_parser(name)
        q.set_defaults(fn=fn)
        if name in ("run", "translate"):
            q.add_argument("model", choices=PHONE)
            q.add_argument("lang")
            if name == "translate":
                q.add_argument("to")
            q.add_argument("set", choices=SETS)
            q.add_argument("ways", nargs="*")
            q.add_argument("--threads", type=int, default=2)
            q.add_argument("--speed", type=float, help="s of work per s of sound, for another phone")
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
