#!/usr/bin/env python3
"""Translation bench for step 1: every translator gets the same sentences.

    benchmarks/.cache/venv/bin/python benchmarks/mt_bench.py run MODEL el-ru [--via-en] [--heard ASR_MODEL] [--limit N]
    python3 benchmarks/mt_bench.py score        table of everything in benchmarks/out/mt
    python3 benchmarks/mt_bench.py selftest     checks the counting rules

Sentences: the same 325 FLEURS sentences as in asr_bench.py; they are translations of
each other, so the other language's text is the reference. --heard takes the text that a
recognition model produced (benchmarks/out/asr) instead of the correct transcript.
Speed here describes this Mac only and says nothing about a phone.
"""
import argparse
import ctypes
import gzip
import json
import os
import subprocess
import time
import urllib.request
from collections import Counter
from pathlib import Path

os.environ.update(ORT_DISABLE_TELEMETRY="1", HF_HUB_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1", TOKENIZERS_PARALLELISM="false")

from asr_bench import ENGINES, FLEURS, MODELS, NEGATIONS, OUT as ASR_OUT, ROOT, THREADS, numbers, rows, spoken_numbers, words  # noqa: E402

OUT = ROOT / "benchmarks" / "out" / "mt"
NAME = {"el": "Greek", "ru": "Russian", "en": "English", "es": "Spanish"}

# ---------- translators: an object that turns one sentence into another ----------

def unpack(path):
    if not path.exists():
        path.write_bytes(gzip.decompress(Path(f"{path}.gz").read_bytes()))
    return str(path).encode()


class TinyTranslate:
    def __init__(self, src, tgt):
        home = MODELS / "dkaraush/tinytranslate/models"
        lib = self.lib = ctypes.CDLL(str(ENGINES / "tinytranslate/target/release/libtinytranslate.dylib"))
        p, c, z = ctypes.c_void_p, ctypes.c_char_p, ctypes.c_size_t
        for f in ("core_load_file", "load_file", "translate"):
            getattr(lib, f"tinytranslate_{f}").restype = p
        lib.tinytranslate_core_load_file.argtypes = [c, c, z]
        lib.tinytranslate_load_file.argtypes = [p, c, c, c, c, c, z]
        lib.tinytranslate_set_threads.argtypes = [p, ctypes.c_uint32]
        lib.tinytranslate_translate.argtypes = [p, c, z, ctypes.c_int, ctypes.c_uint32, ctypes.c_uint16, p]
        lib.tinytranslate_string_free.argtypes = [p]
        err = ctypes.create_string_buffer(500)
        core = lib.tinytranslate_core_load_file(unpack(home / "core.ttpack"), err, 500)
        packs = [unpack(home / f"{n}.ttpack") for n in (src, f"{src}_in", tgt, f"{tgt}_out")]
        self.t = core and lib.tinytranslate_load_file(core, *packs, err, 500)
        if not self.t:
            raise RuntimeError(err.value.decode())
        lib.tinytranslate_set_threads(self.t, THREADS)

    def __call__(self, text):
        raw = text.encode()
        ptr = self.lib.tinytranslate_translate(self.t, raw, len(raw), 0, 0, 0, None)
        if not ptr:
            raise RuntimeError("no translation")
        try:
            return ctypes.string_at(ptr).decode()
        finally:
            self.lib.tinytranslate_string_free(ptr)


class Firefox:
    """Mozilla models through translate-kit, a build of the Bergamot engine for phones."""

    def __init__(self, src, tgt, arch=None):
        home = MODELS / "mozilla/translations" / f"{src}-{tgt}"
        home = home / (arch or ("tiny" if "el" in (src, tgt) else "base-memory"))
        pair = src + tgt
        p, c = ctypes.c_void_p, ctypes.c_char_p

        class Spec(ctypes.Structure):
            _fields_ = [("src", c), ("tgt", c), ("model", c), ("vocabs", ctypes.POINTER(c)), ("count", ctypes.c_size_t),
                        ("shortlist", c), ("config", c), ("workers", ctypes.c_int)]

        class Result(ctypes.Structure):
            _fields_ = [("text", p), ("quality", p), ("length", ctypes.c_size_t)]

        self.Result, self.lib = Result, ctypes.CDLL(str(ENGINES / "translate-kit/libtranslatekit.dylib"))
        self.lib.tk_last_error.restype = c
        self.lib.tk_translate.argtypes = [p, c, ctypes.c_int, ctypes.POINTER(Result)]
        self.lib.tk_translation_result_free.argtypes = [ctypes.POINTER(Result)]
        ctx, self.model = p(), p()
        self.check(self.lib.tk_init(ctypes.byref(ctx)))
        vocab = (c * 1)(unpack(home / f"vocab.{pair}.spm"))
        spec = Spec(src.encode(), tgt.encode(), unpack(home / f"model.{pair}.intgemm.alphas.bin"), vocab, 1,
                    unpack(home / f"lex.50.50.{pair}.s2t.bin"), None, 1)
        self.check(self.lib.tk_load_model(ctx, ctypes.byref(spec), ctypes.byref(self.model)))

    def check(self, status):
        if status:
            raise RuntimeError(self.lib.tk_last_error().decode())

    def __call__(self, text):
        r = self.Result()
        self.check(self.lib.tk_translate(self.model, text.encode(), 0, ctypes.byref(r)))
        out = ctypes.string_at(r.text).decode()
        self.lib.tk_translation_result_free(ctypes.byref(r))
        return out


class Opus:
    def __init__(self, src, tgt):
        import torch
        from transformers import MarianMTModel, MarianTokenizer
        three = {"el": "ell", "ru": "rus", "en": "eng", "es": "spa"}
        home = MODELS / "Helsinki-NLP" / f"opus-mt_tiny_{three[src]}-{three[tgt]}"
        torch.set_num_threads(THREADS)
        self.tok, self.model = MarianTokenizer.from_pretrained(home), MarianMTModel.from_pretrained(home).float().eval()

    def __call__(self, text):
        import torch
        with torch.inference_mode():
            ids = self.model.generate(**self.tok([text], return_tensors="pt", truncation=True, max_length=250), num_beams=4, max_new_tokens=250)
        return self.tok.decode(ids[0], skip_special_tokens=True)


class Nllb:
    CODE = {"el": "ell_Grek", "ru": "rus_Cyrl", "en": "eng_Latn", "es": "spa_Latn"}

    def __init__(self, src, tgt):
        import ctranslate2
        import sentencepiece
        home = next((MODELS / "JustFrederik").iterdir())
        self.sp = sentencepiece.SentencePieceProcessor(str(home / "sentencepiece.bpe.model"))
        self.t = ctranslate2.Translator(str(home), device="cpu", intra_threads=THREADS, compute_type="int8")
        self.src, self.tgt = self.CODE[src], self.CODE[tgt]

    def __call__(self, text):
        r = self.t.translate_batch([[self.src, *self.sp.encode(text, out_type=str), "</s>"]], target_prefix=[[self.tgt]], beam_size=4, max_decoding_length=250)
        return self.sp.decode(r[0].hypotheses[0][1:])

    def many(self, texts):
        """Several times faster, no time per sentence. Rounding differs a little: 21 of 24 sentences came out identical."""
        r = self.t.translate_batch([[self.src, *self.sp.encode(t, out_type=str), "</s>"] for t in texts], target_prefix=[[self.tgt]] * len(texts),
                                   beam_size=4, max_decoding_length=250, max_batch_size=16)
        return [self.sp.decode(x.hypotheses[0][1:]) for x in r]


class Lmt60:
    PORT = 18733

    def __init__(self, src, tgt):
        home = ENGINES / "llama/llama-b13886"
        self.src, self.tgt = NAME[src], NAME[tgt]
        self.p = subprocess.Popen([home / "llama-server", "-m", MODELS / "mradermacher/LMT-60-0.6B-GGUF/LMT-60-0.6B.Q4_K_M.gguf", "--host", "127.0.0.1",
                                   "--port", str(self.PORT), "-c", "4096", "-np", "1", "--jinja", "--offline"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(120):
            try:
                urllib.request.urlopen(f"http://127.0.0.1:{self.PORT}/health", timeout=1)
                return
            except OSError:
                if self.p.poll() is not None:
                    break
                time.sleep(0.5)
        self.close()
        raise RuntimeError("llama-server did not start")

    def __call__(self, text):
        prompt = f"Translate the following text from {self.src} into {self.tgt}:\n{self.src}: {text}\n{self.tgt}:"  # from the model card
        body = json.dumps({"messages": [{"role": "user", "content": prompt}], "temperature": 0, "max_tokens": 300,
                           "chat_template_kwargs": {"enable_thinking": False}}).encode()
        request = urllib.request.Request(f"http://127.0.0.1:{self.PORT}/v1/chat/completions", body, {"Content-Type": "application/json"})
        with urllib.request.urlopen(request, timeout=120) as r:
            return json.load(r)["choices"][0]["message"]["content"].strip()

    def close(self):
        self.p.terminate()
        self.p.wait()


TRANSLATOR = {"tinytranslate": TinyTranslate, "firefox": Firefox, "firefox-base": lambda s, t: Firefox(s, t, "base" if (s, t) == ("en", "ru") else None),
              "opus-tiny": Opus, "nllb-600m": Nllb, "lmt60-0.6b": Lmt60}


# ---------- counting ----------

def chrf(pairs, order=6, beta=2):
    """Corpus chrF2, 0-100: how many short letter sequences match the reference."""
    total = [[0, 0, 0] for _ in range(order)]
    for hyp, ref in pairs:
        hyp, ref = "".join(hyp.split()), "".join(ref.split())
        for n in range(1, order + 1):
            h, r = (Counter(s[i:i + n] for i in range(len(s) - n + 1)) for s in (hyp, ref))
            for k, v in enumerate((sum((h & r).values()), sum(h.values()), sum(r.values()))):
                total[n - 1][k] += v
    scores = []
    for hit, h, r in total:
        p, q = hit / h if h else 0, hit / r if r else 0
        scores.append((1 + beta ** 2) * p * q / (beta ** 2 * p + q) if p + q else 0)
    return 100 * sum(scores) / order


def measure(data, tgt):
    """source is always the correct transcript, so an error of recognition counts as a loss of the whole chain."""
    t = Counter()
    for r in data:
        src, ref, out = r["source"], r["reference"], r["output"]
        for n in numbers(src) & numbers(ref):  # both texts agree on this number
            t["numbers"] += 1
            t["numbersLost"] += n not in spoken_numbers(out, tgt)
        negative = [bool(set(words(x)) & NEGATIONS[l]) for x, l in ((src, r["src"]), (ref, tgt), (out, tgt))]
        t["negations"] += negative[0] and negative[1]
        t["negationsLost"] += negative[0] and negative[1] and not negative[2]
        t["positives"] += not negative[0] and not negative[1]
        t["negationsAdded"] += not negative[0] and not negative[1] and negative[2]
        t["empty"] += not out.strip()
    return t


def run(a):
    src, tgt = a.pair.split("-")
    other = {r["id"]: r["reference"] for r in rows(tgt, 0)}
    data = [{"id": r["id"], "src": src, "source": r["reference"], "reference": other[r["id"]], "input": r["reference"]} for r in rows(src, a.limit)]
    if a.heard:
        heard = {r["id"]: r["output"] for r in json.loads((ASR_OUT / f"{a.heard}_{src}.json").read_text())["rows"]}
        for r in data:
            r["input"] = heard[r["id"]].replace("<unk>", "")
    hops = [(src, "en"), ("en", tgt)] if a.via_en else [(src, tgt)]
    for r in data:
        r["output"], r["ms"] = r["input"], 0
    for hop in hops:  # one model in memory at a time
        t = TRANSLATOR[a.model](*hop)
        try:
            t("Hello.")
            if hasattr(t, "many") and not a.timed:
                for r, text in zip(data, t.many([r["output"] for r in data]), strict=True):
                    r["output"], r["ms"] = text, None
                continue
            for r in data:
                start = time.perf_counter()
                r["output"] = t(r["output"]) if r["output"].strip() else ""
                r["ms"] = round(r["ms"] + (time.perf_counter() - start) * 1000, 1)
        finally:
            if hasattr(t, "close"):
                t.close()
    out = OUT / "sample" if a.limit else OUT  # short runs never replace full ones
    out.mkdir(parents=True, exist_ok=True)
    meta = {"model": a.model, "pair": a.pair, "route": "via en" if a.via_en else "direct", "input": a.heard or "correct text", "sentences": len(data),
            "threads": THREADS, "set": "FLEURS test 70bb2e84, shared sentences", "date": time.strftime("%Y-%m-%d")}
    name = "_".join(filter(None, [a.model, a.pair, "via-en" if a.via_en else "", a.heard or ""]))
    (out / f"{name}.json").write_text(json.dumps({"meta": meta, "rows": data}, ensure_ascii=False, indent=1))
    print(f"{name}: chrF {chrf((r['output'], r['reference']) for r in data):.1f}", flush=True)


def score(_):
    print("| pair | input | model | route | sentences | chrF | numbers lost | negations lost | negations added | empty | median ms on Mac |\n|---|---|---|---|---|---|---|---|---|---|---|")
    table = []
    for path in OUT.glob("*.json"):
        d = json.loads(path.read_text())
        m, t = d["meta"], measure(d["rows"], d["meta"]["pair"][-2:])
        table.append(((m["pair"], m["input"] != "correct text", m["input"]), -chrf((r["output"], r["reference"]) for r in d["rows"]), m, t, sorted(r["ms"] or 0 for r in d["rows"])))
    for _, c, m, t, ms in sorted(table, key=lambda x: x[:2]):
        print(f"| {m['pair']} | {m['input']} | {m['model']} | {m['route']} | {m['sentences']} | {-c:.1f} | {t['numbersLost']}/{t['numbers']} | "
              f"{t['negationsLost']}/{t['negations']} | {t['negationsAdded']}/{t['positives']} | {t['empty']} | {ms[len(ms) // 2] or '–'} |")


def selftest(_):
    def m(source, reference, output, src="en", tgt="ru"):
        return measure([{"src": src, "source": source, "reference": reference, "output": output}], tgt)
    assert chrf([("abc def", "abc def")]) > 99.9 and chrf([("xyz", "abc")]) == 0
    assert numbers("5,200.5 kg at 11:20, 15th") == {"52005", "11", "20", "15"}
    assert m("Pay 5,000", "Заплатите 5000", "Заплатите 85 000")["numbersLost"] == 1
    assert m("Pay 5,000", "Заплатите 5 000", "Заплатите 5.000")["numbersLost"] == 0
    assert m("3 dogs", "3 собаки", "три собаки")["numbersLost"] == 0
    assert m("I do not know", "Я не знаю", "Я знаю")["negationsLost"] == 1
    assert m("I don't know", "Я не знаю", "Я не знаю")["negationsLost"] == 0
    assert m("I know", "Я знаю", "Я не знаю")["negationsAdded"] == 1
    for src in FLEURS:
        for tgt in FLEURS:
            if src != tgt:
                other = {r["id"]: r["reference"] for r in rows(tgt, 0)}
                t = measure([{"src": src, "source": r["reference"], "reference": other[r["id"]], "output": other[r["id"]]} for r in rows(src, 0)], tgt)
                assert not (t["numbersLost"] or t["negationsLost"] or t["negationsAdded"]), (src, tgt, t)
                print(f"{src}-{tgt}: {t['numbers']} numbers, {t['negations']} negations to keep")
    print("selftest passed")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(required=True)
    r = s.add_parser("run")
    r.add_argument("model", choices=TRANSLATOR)
    r.add_argument("pair", choices=[f"{a}-{b}" for a in FLEURS for b in FLEURS if a != b])
    r.add_argument("--via-en", action="store_true")
    r.add_argument("--timed", action="store_true", help="never translate in batches, so that every sentence has its time")
    r.add_argument("--heard", help="use the text produced by this recognition model")
    r.add_argument("--limit", type=int, default=0)
    r.set_defaults(fn=run)
    s.add_parser("score").set_defaults(fn=score)
    s.add_parser("selftest").set_defaults(fn=selftest)
    args = p.parse_args()
    args.fn(args)
