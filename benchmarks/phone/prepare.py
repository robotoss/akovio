#!/usr/bin/env python3
"""Lay out the models, recordings and plan that go to a phone, in phone/build/data.

Recordings: the first 20 sentences of the shared FLEURS set per language, the same as on the Mac.
Hard links keep the folder from taking space twice.

    ../.cache/venv/bin/python prepare.py          recognition and translation
    ../.cache/venv/bin/python prepare.py all      both
    ../.cache/venv/bin/python prepare.py voices   voices only: the 30 phrases of voice_bench.py
"""
import json
import os
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from asr_bench import MODELS, audio, rows  # noqa: E402
from voice_bench import PHRASES, VOICES, numbers, pocket_files, stress  # noqa: E402

DATA = HERE / "build" / "data"
SHORT = 20
CHAIN_MINUTES = 10
# The best voices by ear; Greek by the automatic check
SPOKEN = [("ru", "silero-ekaterina"), ("el", "supertonic-8"), ("en", "supertonic-3"), ("es", "supertonic-5"),
          ("ru", "pokka-m"), ("en", "pokka-en-us-m2"), ("es", "pokka-m"),
          ("el", "pocket-kostas"), *(("el", f"supertonic-8-{n}steps") for n in (5, 4))]


def link(src, name):
    dst = DATA / "models" / name
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.unlink(missing_ok=True)
    os.link(src, dst)


def models():
    tiny = MODELS / "TelegramMessenger/TinyASR/models"
    for f in ("el.tzf", "en-ru-uk.tzf", "en-es-it-pt.tzf", "silero_vad.onnx"):
        link(tiny / f, f"tinyasr/{f}")
    for repo, name in (("cohere-transcribe-2.0-nano", "cohere-nano"), ("gigaam-v4-e2e-rnnt", "gigaam-v4"), ("gigaam-multilingual-v2-e2e-rnnt", "gigaam-multi")):
        for f in (MODELS / "handy-computer" / f"{repo}-gguf").glob("*.gguf"):
            link(f, name + ".gguf")
    for l in ("el", "ru", "es"):
        for src, tgt in ((l, "en"), ("en", l)):
            home = MODELS / "mozilla/translations" / f"{src}-{tgt}" / ("tiny" if l == "el" else "base-memory")
            for f, name in ((f"model.{src}{tgt}.intgemm.alphas.bin", "model.bin"), (f"vocab.{src}{tgt}.spm", "vocab.spm"),
                            (f"lex.50.50.{src}{tgt}.s2t.bin", "lex.bin")):
                link(home / f, f"firefox/{src}-{tgt}/{name}")
    tt = MODELS / "dkaraush/tinytranslate/models"
    for n in ["core"] + [x for l in ("el", "ru", "en", "es") for x in (l, f"{l}_in", f"{l}_out")]:
        link(tt / f"{n}.ttpack", f"tinytranslate/{n}.ttpack")


def voice_runs():
    for f in (MODELS / "csukuangfj2/sherpa-onnx-supertonic-3-tts-int8-2026-05-11").iterdir():
        if f.suffix in (".onnx", ".bin"):
            link(f, f"supertonic/{f.name}")
    for n in ("acoustic", "vocoder"):
        link(MODELS / f"ttsfree/silero-v5-cis-base-nostress-onnx/{n}.fp16.onnx", f"silero/{n}.onnx")
    # For textprep.cpp: sorted, only the words where the stress has to be told
    (DATA / "models/silero/stress.txt").write_text("".join(f"{w}\t{i}\n" for w, i in sorted(stress().items())
                                                           if re.fullmatch("[а-яё]+", w) and len(re.findall("[аеёиоуыэюя]", w)) > 1))
    pokka = MODELS / "bgub/pokka/pokka-mini-q8"
    for f in pokka.rglob("*"):
        if f.is_file():
            link(f, f"pokka/{f.relative_to(pokka)}")
    (DATA / "models/pocket").mkdir()
    for n, f in pocket_files("kostas", DATA / "models/pocket").items():
        link(f, f"pocket/{n}.onnx")
    runs = []
    for lang, name in SPOKEN:
        kind, *voice = VOICES[lang][name]
        # The first phrase goes twice: the first run is slower and is not counted
        lines = [{"id": i, "text": x} for i, x in zip(["warm", *(p["id"] for p in PHRASES)], (lambda n: [n[0], *n])(numbers(lang, name)))]
        runs += [{"id": f"voice_{name}_{lang}" + ("" if n == 4 else f"_{n}threads"), "steps": [{"engine": kind, "lang": "-".join(map(str, [lang, *voice]))}],
                  "items": lines, "threads": n, "minutes": 0} for n in (4, 2)]
    return runs


def finish(runs):
    (DATA / "plan.json").write_text(json.dumps({"runs": runs}, ensure_ascii=False))
    size = sum(f.stat().st_size for f in DATA.rglob("*") if f.is_file()) / 1e6
    print(f"{len(runs)} runs, {size:.0f} MB in {DATA}")


def main():
    shutil.rmtree(DATA, ignore_errors=True)
    if sys.argv[1:] == ["voices"]:
        return finish(voice_runs())
    models()
    sentences = {}
    for lang in ("el", "ru", "en", "es"):
        (DATA / "audio").mkdir(exist_ok=True)
        sentences[lang] = rows(lang, 0)
        for r in sentences[lang][:60]:
            (audio(r["wav"]) * 32768).round().clip(-32768, 32767).astype("<i2").tofile(DATA / "audio" / f"{lang}_{r['id']}.pcm")
    heard = {l: [{"id": r["id"], "file": f"audio/{l}_{r['id']}.pcm"} for r in s[:60]] for l, s in sentences.items()}
    texts = {l: [{"id": r["id"], "text": r["reference"]} for r in s[:60]] for l, s in sentences.items()}
    runs = []

    def add(name, steps, items, minutes=0, threads=4):
        runs.append({"id": name, "steps": [{"engine": e, "lang": l} for e, l in steps], "items": items, "threads": threads, "minutes": minutes})

    for engine, langs in (("tinyasr", "el ru en es"), ("tinyasr-live", "el ru en es"), ("cohere-nano", "el en es"), ("gigaam-v4", "ru en"), ("gigaam-multi", "ru en es")):
        for l in langs.split():
            add(f"{engine}_{l}", [(engine, l)], heard[l][:SHORT])
    for pair in ("el-en", "ru-en", "es-en", "en-el", "en-ru", "en-es"):
        for engine in ("firefox", "tinytranslate"):
            add(f"{engine}_{pair}", [(engine, pair)], texts[pair[:2]])
    # Fewer threads: a phone has only two to six fast cores
    for engine, l in (("tinyasr", "ru"), ("tinyasr-live", "ru"), ("cohere-nano", "en"), ("gigaam-v4", "ru"), ("gigaam-multi", "ru")):
        add(f"{engine}_{l}_2threads", [(engine, l)], heard[l][:SHORT], threads=2)
    # Greek or Russian to Russian or Greek goes through English
    for engine, src, tgt in (("tinyasr-live", "el", "ru"), ("tinyasr", "el", "ru"), ("cohere-nano", "el", "ru"), ("gigaam-v4", "ru", "el"), ("gigaam-multi", "ru", "el")):
        add(f"chain_{engine}_{src}-{tgt}", [(engine, src), ("firefox", f"{src}-en"), ("firefox", f"en-{tgt}")], heard[src], CHAIN_MINUTES)
    add("chain_tinyasr-live_tinytranslate_el-ru", [("tinyasr-live", "el"), ("tinytranslate", "el-ru")], heard["el"], CHAIN_MINUTES)
    finish(runs + (voice_runs() if sys.argv[1:] == ["all"] else []))


main()
