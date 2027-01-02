#!/usr/bin/env python3
"""Recognition bench for step 1: every model hears the same public recordings.

    benchmarks/.cache/venv/bin/python benchmarks/asr_bench.py run MODEL LANG [--limit N]
    python3 benchmarks/asr_bench.py score        table of everything in benchmarks/out/asr
    python3 benchmarks/asr_bench.py selftest     checks the counting rules

Recordings: FLEURS test, one recording for each sentence that exists in all four
languages, in the order of sentence ids. Results stay in benchmarks/out/asr.
Speed here describes this Mac only and says nothing about a phone.
"""
import argparse
import ctypes
import gzip
import json
import os
import re
import subprocess
import tempfile
import time
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

os.environ["ORT_DISABLE_TELEMETRY"] = "1"  # before ONNX Runtime starts

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "benchmarks" / ".cache"
MODELS, ENGINES, OUT = CACHE / "models", CACHE / "engines", ROOT / "benchmarks" / "out" / "asr"
FLEURS = {"el": "el_gr", "ru": "ru_ru", "en": "en_us", "es": "es_419"}
NEGATIONS = {
    "el": {"δεν", "δε", "μην", "μη", "όχι", "ούτε", "χωρίς"},
    "ru": {"не", "нет", "ни", "нельзя", "без"},
    "en": {"not", "no", "never", "cannot", "without", "nor"},
    "es": {"no", "nunca", "ni", "tampoco", "sin"},
}
THREADS = 4


# ---------- data ----------

def rows(lang, limit):
    def table(code):
        return [l.split("\t") for l in (CACHE / "fleurs" / code / "test.tsv").read_text().splitlines()]
    tables = {l: table(c) for l, c in FLEURS.items()}
    shared = set.intersection(*({r[0] for r in t} for t in tables.values()))
    seen, result = set(), []
    for r in sorted(tables[lang], key=lambda r: (int(r[0]), r[1])):
        if r[0] in shared and r[0] not in seen:
            seen.add(r[0])
            result.append({"id": r[0], "wav": str(CACHE / "fleurs" / FLEURS[lang] / "test" / r[1]), "reference": r[2]})
    return result[:limit] if limit else result


def audio(path):
    import numpy as np
    import soundfile
    data, rate = soundfile.read(path, dtype="float32")
    assert rate == 16000 and data.ndim == 1, path
    return np.ascontiguousarray(data)


# ---------- engines: each yields (text, milliseconds or None) in the order of files ----------

def tinyasr(name, lang, files):
    """name: tinyasr (full pass) or tinyasr-live (streaming, 100 ms pieces)."""
    home = MODELS / "TelegramMessenger/TinyASR/models"
    pack = {"el": "el", "ru": "en-ru-uk", "en": "en-ru-uk", "es": "en-es-it-pt"}[lang]
    for f in (f"{pack}.tzf", "silero_vad.onnx"):
        if not (home / f).exists():
            (home / f).write_bytes(gzip.decompress((home / f"{f}.gz").read_bytes()))
    lib = ctypes.CDLL(str(ENGINES / "tinyasr/target/release/libtinyasr.dylib"))
    p, c, z, u = ctypes.c_void_p, ctypes.c_char_p, ctypes.c_size_t, ctypes.c_uint32
    floats = ctypes.POINTER(ctypes.c_float)
    for fn, res, args in (
        ("tinyasr_load_file", p, [c, c, c, z]), ("tinyasr_set_threads", None, [p, u]),
        ("tinyasr_file_new", p, [p, c, u, c, z]), ("tinyasr_file_push", None, [p, floats, z]),
        ("tinyasr_file_finish", None, [p]), ("tinyasr_file_next", c, [p]), ("tinyasr_file_free", None, [p]),
        ("tinyasr_session_new", p, [p, c, p, u, ctypes.c_int, c, z]), ("tinyasr_session_push", c, [p, floats, z]),
        ("tinyasr_session_finish", c, [p]), ("tinyasr_session_free", None, [p]),
    ):
        getattr(lib, fn).restype, getattr(lib, fn).argtypes = res, args
    err = ctypes.create_string_buffer(500)
    model = lib.tinyasr_load_file(str(home / f"{pack}.tzf").encode(), str(home / "silero_vad.onnx").encode(), err, 500)
    if not model:
        raise RuntimeError(err.value.decode())
    lib.tinyasr_set_threads(model, THREADS)
    for path in files:
        pcm = audio(path)
        ptr, words = pcm.ctypes.data_as(floats), []
        start = time.perf_counter()
        if name == "tinyasr":
            f = lib.tinyasr_file_new(model, lang.encode(), 0, err, 500)
            if not f:
                raise RuntimeError(err.value.decode())
            lib.tinyasr_file_push(f, ptr, len(pcm))
            lib.tinyasr_file_finish(f)
            while piece := lib.tinyasr_file_next(f):
                words += json.loads(piece)
            lib.tinyasr_file_free(f)
        else:
            s = lib.tinyasr_session_new(model, lang.encode(), None, 0, 0, err, 500)
            if not s:
                raise RuntimeError(err.value.decode())
            def take(raw):
                for e in json.loads(raw or b"[]"):
                    if e["type"] == "commit":
                        words.extend(e["words"])
                    elif e["type"] == "replace":
                        words[:] = e["words"]
            for i in range(0, len(pcm), 1600):
                part = pcm[i:i + 1600]
                take(lib.tinyasr_session_push(s, part.ctypes.data_as(floats), len(part)))
            take(lib.tinyasr_session_finish(s))
            lib.tinyasr_session_free(s)
        text = ""
        for w in words:
            text += w["text"] if w.get("join") else " " + w["text"]
        yield text.strip(), (time.perf_counter() - start) * 1000


def sherpa(name, lang, files):
    import sherpa_onnx
    R = sherpa_onnx.OfflineRecognizer
    if name == "gigaam-v4":
        d = MODELS / "csukuangfj/sherpa-onnx-nemo-transducer-punct-giga-am-v4-ru-en-2026-11-28"
        r = R.from_transducer(str(d / "encoder.int8.onnx"), str(d / "decoder.onnx"), str(d / "joiner.onnx"),
                              str(d / "tokens.txt"), num_threads=THREADS, model_type="nemo_transducer")
    elif name == "parakeet-redux":
        d = MODELS / "csukuangfj/sherpa-onnx-nemo-parakeet-tdt-0.6b-redux-int4"
        r = R.from_transducer(str(d / "encoder.int4.onnx"), str(d / "decoder.int8.onnx"), str(d / "joiner.int8.onnx"),
                              str(d / "tokens.txt"), num_threads=THREADS, model_type="nemo_transducer")
    else:
        d = MODELS / "csukuangfj/sherpa-onnx-nemo-canary-180m-flash-en-es-de-fr-int8"
        r = R.from_nemo_canary(str(d / "encoder.int8.onnx"), str(d / "decoder.int8.onnx"), str(d / "tokens.txt"),
                               src_lang=lang, tgt_lang=lang, num_threads=THREADS)
    for path in files:
        pcm = audio(path)
        start = time.perf_counter()
        s = r.create_stream()
        s.accept_waveform(16000, pcm)
        r.decode_stream(s)
        yield s.result.text.strip(), (time.perf_counter() - start) * 1000


def transcribe_cpp(name, lang, files):
    gguf = {"nemotron-unified": "nemotron-labs-unified-asr-0.6b-gguf/nemotron-labs-unified-asr-0.6b-Q4_K_M.gguf",
            "cohere-nano": "cohere-transcribe-2.0-nano-gguf/cohere-transcribe-2.0-nano-Q4_K_M.gguf",
            "gigaam-multi": "gigaam-multilingual-v2-e2e-rnnt-gguf/gigaam-multilingual-v2-e2e-rnnt-Q4_K_M.gguf"}[name]
    with tempfile.NamedTemporaryFile("w", suffix=".list") as listing:
        listing.write("\n".join(files) + "\n")
        listing.flush()
        out = subprocess.run([ENGINES / "transcribe.cpp/build/bin/transcribe-cli", "-q", "-m", MODELS / "handy-computer" / gguf,
                              "-l", lang, "--batch", listing.name, "--batch-jsonl"], capture_output=True, text=True)
    got = {}
    for line in out.stdout.splitlines():
        if line.startswith("{"):
            d = json.loads(line)
            if "file" in d:
                got[d["file"]] = d
    if missing := [f for f in files if f not in got]:
        raise RuntimeError(f"{len(missing)} files without a result: {out.stderr[-500:]}")
    for f in files:
        d = got[f]
        ms = [d.get(k) for k in ("mel_ms", "encode_ms", "decode_ms")]
        yield d["text"].strip(), sum(ms) if None not in ms else None


def whisper(_, lang, files):
    with tempfile.TemporaryDirectory() as tmp:
        outputs = [Path(tmp) / str(i) for i in range(len(files))]
        cmd = [ENGINES / "whisper.cpp/build/bin/whisper-cli", "-m", MODELS / "ggerganov/whisper.cpp/ggml-large-v3-turbo-q5_0.bin",
               "-l", lang, "-t", str(THREADS), "-np", "-nt", "-otxt"]
        for f, o in zip(files, outputs):
            cmd += ["-f", f, "-of", o]
        r = subprocess.run(cmd, capture_output=True, text=True)
        for f, o in zip(files, outputs):
            t = o.with_suffix(".txt")
            if not t.exists():
                raise RuntimeError(f"no result for {f}: {r.stderr[-500:]}")
            yield " ".join(t.read_text().split()), None


def transcribepsy(_, lang, files):
    """One process per file, so its time includes loading the model and is not reported."""
    model = next((MODELS / "qvac").rglob("transcribepsy2*.gguf"))

    def one(f):
        r = subprocess.run([ENGINES / "qvac/build-parakeet/parakeet", "--model", model, "--wav", f, "--language", "en" if lang == "en" else "other",
                            "--threads", "2"], capture_output=True, text=True)
        if r.returncode:
            raise RuntimeError(r.stderr[-500:])
        return " ".join(r.stdout.split()), None
    with ThreadPoolExecutor(3) as pool:
        yield from pool.map(one, files)


ENGINE = {"transcribepsy2": (transcribepsy, "el ru en es"), "tinyasr": (tinyasr, "el ru en es"), "tinyasr-live": (tinyasr, "el ru en es"), "gigaam-v4": (sherpa, "ru en"),
          "parakeet-redux": (sherpa, "el ru en es"), "canary-180m": (sherpa, "en es"),
          "nemotron-unified": (transcribe_cpp, "el ru en es"), "cohere-nano": (transcribe_cpp, "el en es"), "gigaam-multi": (transcribe_cpp, "ru en es"),
          "whisper-turbo-q5": (whisper, "el ru en es")}


# ---------- counting ----------

# Numbers spelled as words. Listed forms only: a rare form that is missing here counts as a lost number.
NUMBER_WORDS = {
    "en": """1 one first|2 two second|3 three third thirds|4 four fourth|5 five fifth|6 six sixth|7 seven seventh|8 eight eighth|9 nine ninth|10 ten tenth|11 eleven eleventh|12 twelve twelfth
        13 thirteen thirteenth|14 fourteen fourteenth|15 fifteen fifteenth|16 sixteen sixteenth|17 seventeen seventeenth|18 eighteen eighteenth|19 nineteen nineteenth|20 twenty twentieth twenties
        30 thirty thirtieth thirties|40 forty forties|50 fifty fifties|60 sixty sixties|70 seventy seventies|80 eighty eighties|90 ninety nineties|100 hundred|1000 thousand thousands""",
    "ru": """1 один одна одно одного одной одну одном первый первая первое первого первой первом первую|2 два две двух двум двумя второй вторая второе второго втором вторую|3 три трех трем тремя третий третья третье третьего третьей
        4 четыре четырех четырем четвертый четвертая четвертого|5 пять пяти пятый пятая пятого|6 шесть шести шестой шестого|7 семь семи седьмой седьмого|8 восемь восьми восьмой восьмого|9 девять девяти девятый девятого
        10 десять десяти десятый десятого|11 одиннадцать одиннадцати одиннадцатый одиннадцатого|12 двенадцать двенадцати двенадцатый двенадцатого|13 тринадцать тринадцати тринадцатый тринадцатого|14 четырнадцать четырнадцати
        15 пятнадцать пятнадцати пятнадцатый пятнадцатого|16 шестнадцать шестнадцати шестнадцатый|17 семнадцать семнадцати семнадцатый|18 восемнадцать восемнадцати восемнадцатый|19 девятнадцать девятнадцати девятнадцатый девятнадцатого
        20 двадцать двадцати двадцатый двадцатого|30 тридцать тридцати тридцатый|40 сорок сорока|50 пятьдесят пятидесяти|60 шестьдесят шестидесяти|70 семьдесят семидесяти|80 восемьдесят восьмидесяти|90 девяносто девяноста
        100 сто ста|200 двести двухсот|300 триста трехсот|400 четыреста четырехсот|500 пятьсот пятисот|600 шестьсот шестисот|700 семьсот семисот|800 восемьсот восьмисот|900 девятьсот девятисот|1000 тысяча тысячи тысяч тысячу тысячам""",
    "es": """1 un uno una primer primero primera|2 dos segundo segunda|3 tres tercer tercero tercera|4 cuatro cuarto cuarta|5 cinco quinto quinta|6 seis sexto sexta|7 siete séptimo séptima|8 ocho octavo octava|9 nueve noveno novena
        10 diez décimo décima|11 once|12 doce|13 trece|14 catorce|15 quince|16 dieciséis|17 diecisiete|18 dieciocho|19 diecinueve|20 veinte|21 veintiuno veintiún veintiuna|22 veintidós|23 veintitrés|24 veinticuatro
        25 veinticinco|26 veintiséis|27 veintisiete|28 veintiocho|29 veintinueve|30 treinta|40 cuarenta|50 cincuenta|60 sesenta|70 setenta|80 ochenta|90 noventa|100 cien ciento|200 doscientos doscientas|300 trescientos trescientas
        400 cuatrocientos cuatrocientas|500 quinientos quinientas|600 seiscientos seiscientas|700 setecientos setecientas|800 ochocientos ochocientas|900 novecientos novecientas|1000 mil miles""",
    "el": """1 ένα ένας μία μια έναν ενός μιας πρώτος πρώτη πρώτο πρώτου πρώτης|2 δύο δυο δεύτερος δεύτερη δεύτερο δεύτερης δεύτερου|3 τρία τρεις τριών τρίτος τρίτη τρίτο τρίτης|4 τέσσερα τέσσερις τεσσάρων τέταρτος τέταρτη τέταρτο
        5 πέντε πέμπτος πέμπτη πέμπτο|6 έξι έκτος έκτη έκτο|7 επτά εφτά έβδομη έβδομο|8 οκτώ οχτώ όγδοη όγδοο|9 εννέα εννιά ένατη ένατο|10 δέκα δέκατη δέκατο|11 έντεκα ένδεκα|12 δώδεκα|13 δεκατρία δεκατρείς δεκατριών
        14 δεκατέσσερα δεκατέσσερις|15 δεκαπέντε|16 δεκαέξι|17 δεκαεπτά δεκαεφτά|18 δεκαοκτώ δεκαοχτώ|19 δεκαεννέα δεκαεννιά|20 είκοσι|30 τριάντα|40 σαράντα|50 πενήντα|60 εξήντα|70 εβδομήντα|80 ογδόντα|90 ενενήντα
        100 εκατό εκατόν|200 διακόσια διακόσιοι διακόσιες διακοσίων|300 τριακόσια τριακόσιοι τριακόσιες τριακοσίων|400 τετρακόσια τετρακόσιοι τετρακόσιες|500 πεντακόσια πεντακόσιοι πεντακόσιες|600 εξακόσια εξακόσιοι εξακόσιες
        700 επτακόσια εφτακόσια επτακόσιοι|800 οκτακόσια οχτακόσια οκτακόσιοι|900 εννιακόσια εννιακόσιοι|1000 χίλια χίλιοι χίλιες χιλιάδες χιλιάδων""",
}
NUMBER_WORDS = {l: {w: int(e.split()[0]) for e in re.split(r"[|\n]", t) for w in e.split()[1:]} for l, t in NUMBER_WORDS.items()}
ROMAN = re.compile(r"(?=[mdclxvi]{2})m{0,3}(cm|cd|d?c{0,3})(xc|xl|l?x{0,3})(ix|iv|v?i{0,3})")


def numbers(text):
    """Numbers written in digits: {"6", "30"} for "06:30". Numbers with a sign such as ¾ and zero minutes are left out."""
    text = re.sub(r"\d*[¼½¾⅓⅔⅛]", " ", text)
    return {n for w in words(text) for d in re.findall(r"\d[\d§]*", w) if (n := d.replace("§", "").lstrip("0"))}


def spoken_numbers(text, lang):
    """Every number a listener could get from the text: digits, number words and Roman numerals."""
    found, total, part, last = set(numbers(text)), 0, 0, None
    tokens = [t for t in words(text) if t not in {"and", "y", "και"}]
    for t in [*tokens, ""]:
        n = NUMBER_WORDS[lang].get(t)
        if n is None and t.isdigit() and len(t) < 4:
            n = int(t)
        if n is None:
            if total + part:
                found.add(str(total + part))
            total, part, last = 0, 0, None
            if ROMAN.fullmatch(t):
                v = [dict(zip("ivxlcdm", (1, 5, 10, 50, 100, 500, 1000)))[c] for c in t]
                found.add(str(sum(-a if a < b else a for a, b in zip(v, [*v[1:], 0]))))
            continue
        found.add(str(n))
        if n == 1000:
            total, part = total + (part or 1) * 1000, 0
        elif n == 100 and lang == "en":
            part = (part or 1) * 100
        elif last is None or part == 0 or (n < 10 and part % 10 == 0 and part % 100 != 10) or (n < 100 and part % 100 == 0):
            part += n
        else:  # a new number starts; English years are read in pairs: nineteen forty
            if 10 <= n < 100 and 10 <= part < 100:
                part = part * 100 + n
            else:
                found.add(str(total + part))
                total, part = 0, n
        last = n
        found.add(str(total + part))
    return found

def words(text):
    text = unicodedata.normalize("NFKC", text.replace("<unk>", "")).lower().replace("ё", "е").replace("’", "'")
    text = re.sub(r"n't\b", " not", text)
    while (joined := re.sub(r"(\d)[\s.,](\d{3})(?!\d)", r"\1\2", text)) != text:
        text = joined
    text = re.sub(r"(?<=\d)[.,](?=\d)", "§", text)  # keep decimals together
    text = "".join(ch if ch.isalnum() or ch == "§" or unicodedata.category(ch) == "Mn" else " " for ch in text)
    return text.split()


def align(ref, hyp):
    """Return the edit count and, for every reference word, the matched word or None."""
    n, m = len(ref), len(hyp)
    d = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        d[i][0] = i
    for j in range(m + 1):
        d[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            d[i][j] = min(d[i - 1][j - 1] + (ref[i - 1] != hyp[j - 1]), d[i - 1][j] + 1, d[i][j - 1] + 1)
    match, i, j = [None] * n, n, m
    while i and j:
        if d[i][j] == d[i - 1][j - 1] + (ref[i - 1] != hyp[j - 1]):
            match[i - 1] = hyp[j - 1]
            i, j = i - 1, j - 1
        elif d[i][j] == d[i - 1][j] + 1:
            i -= 1
        else:
            j -= 1
    return d[n][m], match


def measure(result, lang):
    t = dict.fromkeys("words errors errorsNoSigma chars charErrors numbers numbersMissed negations negationsLost negationsAdded empty".split(), 0)
    for r in result:
        ref, hyp = words(r["reference"]), words(r["output"])
        errors, match = align(ref, hyp)
        t["words"] += len(ref)
        t["errors"] += errors
        if lang == "el":  # some models have no final sigma in their vocabulary; show how much that costs
            t["errorsNoSigma"] += align([w.rstrip("ς") for w in ref], [w.rstrip("ς") for w in hyp])[0]
        a, b = list("".join(ref)), list("".join(hyp))
        t["chars"] += len(a)
        t["charErrors"] += align(a, b)[0]
        t["empty"] += not hyp
        wanted = numbers(r["reference"])
        t["numbers"] += len(wanted)
        t["numbersMissed"] += len(wanted - spoken_numbers(r["output"], lang))
        for w, got in zip(ref, match):
            if w in NEGATIONS[lang]:
                t["negations"] += 1
                t["negationsLost"] += got not in NEGATIONS[lang]
        t["negationsAdded"] += max(0, sum(w in NEGATIONS[lang] for w in hyp) - sum(w in NEGATIONS[lang] for w in ref))
    return t


def run(a):
    engine, langs = ENGINE[a.model]
    if a.lang not in langs.split():
        raise SystemExit(f"{a.model} does not know {a.lang}")
    data = rows(a.lang, a.limit)
    start = time.perf_counter()
    result = [{**r, "wav": Path(r["wav"]).name, "output": text, "ms": ms and round(ms, 1)}
              for r, (text, ms) in zip(data, engine(a.model, a.lang, [r["wav"] for r in data]), strict=True)]
    wall = time.perf_counter() - start
    seconds = sum(len(audio(r["wav"])) for r in data) / 16000
    out = OUT / "sample" if a.limit else OUT  # short runs never replace full ones
    out.mkdir(parents=True, exist_ok=True)
    meta = {"model": a.model, "lang": a.lang, "sentences": len(data), "audioSeconds": round(seconds, 1), "wallSeconds": round(wall, 1),
            "threads": THREADS, "set": "FLEURS test 70bb2e84, shared sentences", "date": time.strftime("%Y-%m-%d")}
    (out / f"{a.model}_{a.lang}.json").write_text(json.dumps({"meta": meta, "rows": result}, ensure_ascii=False, indent=1))
    t = measure(result, a.lang)
    print(f"{a.model} {a.lang}: word errors {100 * t['errors'] / t['words']:.1f}%, {len(data)} sentences, {wall:.0f} s", flush=True)


def score(_):
    print("| lang | model | sentences | WER % | WER % without final ς | CER % | numbers lost | negations lost | negations added | empty |\n|---|---|---|---|---|---|---|---|---|---|")
    table = []
    for path in OUT.glob("*.json"):
        d = json.loads(path.read_text())
        m, t = d["meta"], measure(d["rows"], d["meta"]["lang"])
        table.append((list(FLEURS).index(m["lang"]), t["errors"] / t["words"], m, t))
    for _, wer, m, t in sorted(table, key=lambda x: x[:2]):
        print(f"| {m['lang']} | {m['model']} | {m['sentences']} | {100 * wer:.1f} | {f"{100 * t['errorsNoSigma'] / t['words']:.1f}" if m['lang'] == 'el' else '–'} | {100 * t['charErrors'] / t['chars']:.1f} | "
              f"{t['numbersMissed']}/{t['numbers']} | {t['negationsLost']}/{t['negations']} | {t['negationsAdded']} | {t['empty']} |")


def selftest(_):
    def m(ref, hyp, lang="en"):
        return measure([{"reference": ref, "output": hyp}], lang)
    assert words("It's 5,200.50 kg, don't!") == ["it", "s", "5200§50", "kg", "do", "not"]
    assert words("ΌΧΙ, δεν") == ["όχι", "δεν"]
    assert words("Ещё 10 000") == ["еще", "10000"]
    assert m("a b c", "a x c")["errors"] == 1 and m("a b c", "")["errors"] == 3 and m("a b", "a b c")["errors"] == 1
    t = m("pay 5000 now", "pay 85000 now")
    assert (t["numbers"], t["numbersMissed"]) == (1, 1)  # 5000 must not match 85000
    for lang, text, n in (("ru", "пять тысяч триста", "5300"), ("en", "six thousand three hundred and twelve", "6312"), ("en", "in nineteen forty", "1940"),
                          ("es", "treinta y cinco", "35"), ("el", "χίλια διακόσια πενήντα", "1250"), ("ru", "85 тысяч", "85000"), ("ru", "XIX век", "19"),
                          ("el", "δέκα πράκτορες", "10"), ("es", "las 6:30", "6"), ("en", "two hundred thousand", "200000")):
        assert n in spoken_numbers(text, lang), (text, spoken_numbers(text, lang))
    assert "40000" not in spoken_numbers("менее тысяч жителей", "ru") and "5000" not in spoken_numbers("85000", "en")
    assert numbers("06:30, 12:00, 29¾, 2.4GHz") == {"6", "30", "12", "24"}
    t = m("I do not go", "I do go")
    assert (t["negations"], t["negationsLost"], t["negationsAdded"]) == (1, 1, 0)
    assert m("I can go", "I cannot go")["negationsAdded"] == 1
    assert m("δεν πάω", "δε πάω", "el")["negationsLost"] == 0
    assert m("Yes.", "yes")["errors"] == 0
    t = m("ο λόγος", "ο λόγο<unk>", "el")
    assert (t["errors"], t["errorsNoSigma"]) == (1, 0)
    for lang in FLEURS:
        ids = [r["id"] for r in rows(lang, 0)]
        assert len(ids) == len(set(ids)) == 325, (lang, len(ids))
    assert len({tuple(r["id"] for r in rows(l, 0)) for l in FLEURS}) == 1
    print("selftest passed")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(required=True)
    r = s.add_parser("run")
    r.add_argument("model", choices=ENGINE)
    r.add_argument("lang", choices=FLEURS)
    r.add_argument("--limit", type=int, default=0)
    r.set_defaults(fn=run)
    s.add_parser("score").set_defaults(fn=score)
    s.add_parser("selftest").set_defaults(fn=selftest)
    args = p.parse_args()
    args.fn(args)
