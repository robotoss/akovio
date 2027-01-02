#!/usr/bin/env python3
"""Check native/textprep.cpp on the Mac: the same numbers as voice_bench.py gives, and Russian digits read out.

    ../.cache/venv/bin/python check_textprep.py
"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from voice_bench import MODELS, PHRASES, numbers, stress  # noqa: E402

LETTERS = "|!'+,-.:;?hабвгдежзийклмнопрстуфхцчшщъыьэюяёєіїјўґғҕҗҙқҝҡңҥҫүұҳҷҹһӑӗәӝӟӣӥӧөӯӱӳӵӏ—… "  # as in silero_ids()
CASES = {
    "0": "ноль", "21": "двадцать один", "1 000": "тысяча", "40 000 человек": "сорок тысяч человек", "2 000 000": "два миллиона",
    "1.500": "тысяча пятьсот", "1,500,000": "один миллион пятьсот тысяч", "3 000 000 001": "три миллиарда один", "-5": "минус пять", "5-10": "пять-десять",
    "3,5": "три целых пять десятых", "1.25": "одна целая двадцать пять сотых", "15%": "пятнадцать процентов", "2,5 %": "две целых пять десятых процента",
    "15:30": "пятнадцать тридцать", "9:05": "девять ноль пять", "в 1987 году": "в тысяча девятьсот восемьдесят семь году",
    "$1": "один доллар", "€40 000": "сорок тысяч евро", "3 $": "три доллара", "$5 миллионов": "пять миллионов долларов", "5 млн €": "пять миллионов евро", "2 тыс. евро": "две тысячи евро",
    "3 марта": "третьего марта", "31 мая": "тридцать первого мая", "2 таблетки": "две таблетки", "007": "ноль ноль семь", "№5": "номер пять", "20°C": "двадцать градусов",
    "+357 22": "плюс триста пятьдесят семь двадцать два", "Hotel Zoe": "хотел зое", "Café": "кафе", "Λεμεσός": "лемесос", "10 000 000 000 000": None, "iPhone 15": None,
    "03.01.2027": "третьего января две тысячи двадцать семь", "1.2.3": None, "21 000": "двадцать одна тысяча", "1 001 000": "один миллион одна тысяча", "Ёлка, йод…": "ёлка, йод…", "": "", " … ": "", "В 15:30.": "в пятнадцать тридцать.", "5км": "пять км",
}


def main():
    bad = 0
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        for kind, home in (("silero", None), ("supertonic", MODELS / "csukuangfj2/sherpa-onnx-supertonic-3-tts-int8-2026-05-11")):
            (d / kind).mkdir()
            if home:
                (d / kind / "unicode_indexer.bin").symlink_to(home / "unicode_indexer.bin")
        known = {w: i for w, i in stress().items() if re.fullmatch("[а-яё]+", w) and len(re.findall("[аеёиоуыэюя]", w)) > 1}  # as in prepare.py
        (d / "silero/stress.txt").write_text("".join(f"{w}\t{i}\n" for w, i in sorted(known.items())))
        (d / "main.cpp").write_text('#include "engine.h"\n#include <iostream>\nint main(int, char **a) { for (std::string s; std::getline(std::cin, s);)'
                                    ' std::cout << voice_numbers(a[1], a[2], s, a[3]) << "\\n"; }')
        subprocess.run(["clang++", "-std=c++17", "-O2", "-Wall", "-Wextra", "-I", HERE / "native", d / "main.cpp", HERE / "native/textprep.cpp", "-o", d / "prep"], check=True)

        def prep(kind, lang, texts):
            out = subprocess.run([d / "prep", kind, lang, d], input="\n".join(texts) + "\n", capture_output=True, text=True, check=True).stdout.split("\n")
            return out[:len(texts)]

        def letters(ids):
            return "|".join("".join(LETTERS[int(x) - 2] for x in part.split()[1:-1]) for part in ids.split("|") if part)

        for lang, name in (("ru", "silero-ekaterina"), ("el", "supertonic-8"), ("en", "supertonic-3"), ("es", "supertonic-5")):
            want, got = numbers(lang, name), prep(name.split("-")[0], lang, [p[lang] for p in PHRASES])
            print(lang, name, sum(a == b for a, b in zip(want, got)), "of", len(want), "the same")
            for p, a, b in zip(PHRASES, want, got):
                if a != b:
                    print("  ", p[lang], *(["\n     bench", letters(a), "\n     phone", letters(b)] if lang == "ru" else [a, b]))
        for (text, want), ids in zip(CASES.items(), prep("silero", "ru", CASES)):
            got = letters(ids).replace("+", "")
            if want is None:
                print("  ", text, "->", got)
            elif got != want:
                bad += 1
                print("WRONG", repr(text), "->", repr(got), "expected", repr(want))
        long = " ".join(p["ru"] for p in PHRASES)
        cut = letters(prep("silero", "ru", [long])[0]).split("|")
        print(len(cut), "parts of a long text, the longest", max(len(x.replace("+", "")) for x in cut))
        bad += len(cut) < 2
    print("FAILED" if bad else "numbers ok")
    return bad


sys.exit(bool(main()))
