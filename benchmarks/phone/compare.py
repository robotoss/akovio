#!/usr/bin/env python3
"""Compare the texts from a phone with the Mac run of the same model on the same sentences.

    ../.cache/venv/bin/python compare.py

GigaAM: the phone uses the GGUF file, the Mac result came from the ONNX file, so texts may differ.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from asr_bench import words  # noqa: E402

OUT = HERE.parent / "out"


def errors(pairs):
    """Word errors in percent, counted over all sentences."""
    wrong = total = 0
    for ref, hyp in pairs:
        ref, hyp = words(ref), words(hyp)
        row = list(range(len(hyp) + 1))
        for i, a in enumerate(ref, 1):
            last, row[0] = row[0], i
            for j, b in enumerate(hyp, 1):
                last, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, last + (a != b))
        wrong, total = wrong + row[-1], total + len(ref)
    return 100 * wrong / total


for f in sorted((OUT / "phone").glob("*/*.json")):
    r = json.loads(f.read_text())
    name = r["run"].removesuffix("_2threads")
    if name.startswith("chain") or not r.get("lines"):
        continue
    mac = next((p for p in (OUT / "asr" / f"{name}.json", OUT / "mt" / f"{name}.json") if p.exists()), None)
    if not mac:
        print(f.parent.name, r["run"], "no Mac run")
        continue
    mac = {x["id"]: x for x in json.loads(mac.read_text())["rows"]}
    both = [(l["outputs"][0], mac[l["id"]]) for l in r["lines"]]
    same = sum(a.strip() == m["output"].strip() for a, m in both)
    line = f"{f.parent.name:<14} {r['run']:<30} same text {same}/{len(both)}"
    if "wav" in both[0][1]:
        line += f", word errors {errors((m['reference'], a) for a, m in both):.1f}% (Mac {errors((m['reference'], m['output']) for a, m in both):.1f}%)"
    print(line)
