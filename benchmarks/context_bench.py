#!/usr/bin/env python3
"""Does a translator do better when it also sees the earlier phrases?

    PY=.cache/venv/bin/python
    $PY context_bench.py pairs firefox              short pairs where only the earlier phrase tells the right word
    $PY context_bench.py pieces firefox el-ru tune  live pieces from chunk_bench.py (hybrid6, heard by TinyASR)
    $PY context_bench.py score
    $PY context_bench.py selftest

Neither translator takes earlier phrases, so they are put in front of the new one with a mark between
them, and only the text after the mark is kept. Ends of sentences in the earlier phrases become commas:
Firefox would otherwise translate every sentence on its own. If the mark does not come back exactly once,
the phrase is translated alone and counted as "no mark". Through English both steps get their own memory.

pieces: FLEURS sentences do not follow from one another, so the memory helps only inside a sentence and
may hurt at its start. "strange" gives the same amount of memory from another recording: what harm does
it do when the earlier phrases have nothing to do with the new one?
"""
import argparse
import json
import random
import re
import time

from asr_bench import NEGATIONS, ROOT, rows, words
from chunk_bench import OUT as CHUNKS, chosen
from mt_bench import TRANSLATOR, chrf, measure

OUT = ROOT / "benchmarks" / "out" / "context"
PAIRS = ROOT / "benchmarks/fixtures/context-pairs.json"
MARKS = {"bar": "|", "bars": "||", "tag": "<e0>", "note": "[1]"}


def split(out, mark):
    """The text after the mark, or None when the mark is lost or doubled."""
    parts = re.split(re.escape(mark), out) if mark != "||" else re.split(r"\|\s?\|", out)
    return parts[1].strip(" \n").lstrip(".,| ") if len(parts) == 2 and parts[1].strip(" .,|") else None


def joined(memory, text, mark):
    before = " ".join(re.sub(r"[.!?;…:]+(?=\s|$)", ",", m.strip()) for m in memory if m.strip()).rstrip(", ")
    return f"{before} {mark} {text}"


class Memory:
    """One translator that sees up to `size` earlier phrases."""

    def __init__(self, translator, size, mark):
        self.t, self.size, self.mark = translator, size, MARKS[mark]
        self.calls = self.lost = 0

    def __call__(self, text, memory):
        memory = [m for m in memory[-self.size:] if m.strip()] if self.size else []
        if not text.strip():
            return ""
        if not memory:
            return self.t(text)
        self.calls += 1
        out = split(self.t(joined(memory, text, self.mark)), self.mark)
        if out is None:
            self.lost += 1
            return self.t(text)
        return out


def has(pattern, text):
    return bool(re.search(rf"(?<!\w)(?:{pattern})(?!\w)", text.lower().replace("’", "'")))


def verdict(out, right, wrong):
    return "right" if has(right, out) and not has(wrong, out) else "wrong" if has(wrong, out) and not has(right, out) else "unclear"


def pairs(a):
    data = json.loads(PAIRS.read_text())
    result = []
    for pair, items in data["pairs"].items():
        src, tgt = pair.split("-")
        t, filler = TRANSLATOR[a.model](src, tgt), data["filler"][src]
        for mark in a.marks:
            for size in range(4):
                if size == 0 and mark != a.marks[0]:
                    continue
                m = Memory(t, size, mark)
                for place, line in (("near", lambda c: [*filler, c]), ("far", lambda c: [filler[0], c, filler[1]])):
                    for first, second, text, one, two in items:
                        for earlier, right, wrong in ((first, one, two), (second, two, one)):
                            out = m(text, line(earlier))
                            result.append({"pair": pair, "mark": mark if size else "-", "size": size, "place": place, "earlier": earlier, "text": text, "output": out, "verdict": verdict(out, right, wrong)})
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"pairs_{a.model}.json").write_text(json.dumps(result, ensure_ascii=False, indent=1))
    show_pairs(a.model, result)


def show_pairs(model, result):
    for mark, size, place in sorted({(r["mark"], r["size"], r["place"]) for r in result}):
        some = [r for r in result if (r["mark"], r["size"], r["place"]) == (mark, size, place)]
        count = {v: sum(r["verdict"] == v for r in some) for v in ("right", "wrong", "unclear")}
        each = " ".join(f"{p} {sum(r['verdict'] == 'right' for r in some if r['pair'] == p)}" for p in dict.fromkeys(r["pair"] for r in some))
        print(f"{model} {mark:<5} earlier {size} {place:<5} right {count['right']:3}/{len(some)}, wrong {count['wrong']}, unclear {count['unclear']} | {each}")


def pieces(a):
    src, tgt = a.pair.split("-")
    d = json.loads((CHUNKS / f"tinyasr_{src}_{a.set}_hybrid6.json").read_text())["rows"]
    other, every = {r["id"]: r["reference"] for r in rows(tgt, 0)}, chosen(src, a.set)
    refs = [" ".join(other[r["id"]] for r in every[i:i + 10]) for i in range(0, len(every), 10)]
    hops = [TRANSLATOR[a.model](s, t) for s, t in ([(src, tgt)] if "en" in (src, tgt) else [(src, "en"), ("en", tgt)])]
    OUT.mkdir(parents=True, exist_ok=True)
    plain = []  # what every step gets when nothing is remembered: the memory of "strange"
    for r in d:
        steps = [[p["text"] for p in r["pieces"]]]
        for hop in hops[:-1]:
            steps.append([hop(t) if t.strip() else "" for t in steps[-1]])
        plain.append(steps)
    for way in a.ways:
        name, _, size = way.partition(":")
        size, strange = int(size or 0), name == "strange"
        mark = a.marks[0] if strange or not size else name
        memories, data, start = [Memory(h, size, mark) for h in hops], [], time.perf_counter()
        for n, (r, ref) in enumerate(zip(d, refs, strict=True)):
            past, out = [[] for _ in hops], []
            for k, piece in enumerate(r["pieces"]):
                text = piece["text"]
                for h, m in enumerate(memories):
                    foreign = plain[(n + 1) % len(d)][h]
                    before = [foreign[(k + j) % len(foreign)] for j in range(size)] if strange else past[h]
                    past[h].append(text)
                    text = m(text, before[:] if strange else before[:-1])
                out.append(text)
            data.append({"src": src, "source": r["reference"], "reference": ref, "output": " ".join(out)})
        meta = {"model": a.model, "pair": a.pair, "set": a.set, "way": way, "mark": mark, "ms": round(1000 * (time.perf_counter() - start) / sum(len(r["pieces"]) for r in d), 1),
                "lost": sum(m.lost for m in memories), "calls": sum(m.calls for m in memories)}
        (OUT / f"pieces_{a.model}_{a.pair}_{a.set}_{way.replace(':', '')}.json").write_text(json.dumps({"meta": meta, "rows": data}, ensure_ascii=False))
        show(meta, data, a.pair)


def gain(before, after):
    """Change of chrF with a 95% interval: streams are drawn again 300 times."""
    rng, n, found = random.Random(1), len(before), []
    one, two = ([chrf_counts(r["output"], r["reference"]) for r in x] for x in (before, after))
    for _ in range(300):
        pick = [rng.randrange(n) for _ in range(n)]
        found.append(chrf_sum(two[i] for i in pick) - chrf_sum(one[i] for i in pick))
    found.sort()
    return chrf_sum(two) - chrf_sum(one), found[7], found[292]


def chrf_counts(hyp, ref, order=6):
    from collections import Counter
    hyp, ref, result = "".join(hyp.split()), "".join(ref.split()), []
    for n in range(1, order + 1):
        h, r = (Counter(s[i:i + n] for i in range(len(s) - n + 1)) for s in (hyp, ref))
        result.append((sum((h & r).values()), sum(h.values()), sum(r.values())))
    return result


def chrf_sum(many):
    total = [[sum(x) for x in zip(*order)] for order in zip(*many)]
    f = [5 * p * q / (4 * p + q) if p + q else 0 for p, q in ((hit / max(h, 1), hit / max(r, 1)) for hit, h, r in total)]
    return 100 * sum(f) / len(f)


def show(meta, data, pair):
    tgt, t = pair[-2:], measure(data, pair[-2:])
    said, due = (sum(w in NEGATIONS[tgt] for r in data for w in words(r[k])) for k in ("output", "reference"))
    size = sum(len(r["output"]) for r in data) / sum(len(r["reference"]) for r in data)
    base, change = OUT / f"pieces_{meta['model']}_{pair}_{meta['set']}_none.json", ""
    if meta["way"] != "none" and base.exists():
        change = "change {:+.2f} ({:+.2f}…{:+.2f})".format(*gain(json.loads(base.read_text())["rows"], data))
    print(f"{meta['model']} {pair} {meta['set']:<6} {meta['way']:<10} chrF {chrf((r['output'], r['reference']) for r in data):.1f} {change}, numbers lost {t['numbersLost']}/{t['numbers']}, "
          f"negative words {said} (reference {due}), length {size:.2f}, no mark {meta['lost']}/{meta['calls']}, {meta['ms']} ms", flush=True)


def score(_):
    for f in sorted(OUT.glob("pairs_*.json")):
        show_pairs(f.stem[6:], json.loads(f.read_text()))
    for f in sorted(OUT.glob("pieces_*.json")):
        d = json.loads(f.read_text())
        show(d["meta"], d["rows"], d["meta"]["pair"])


def selftest(_):
    assert split("Где книга | Она на столе.", "|") == "Она на столе."
    assert split("Где книга? | | Она тут", "||") == "Она тут"
    assert split("Она на столе.", "|") is None and split("a | b | c", "|") is None and split("a |", "|") is None
    assert joined(["Where is it?", "Here. Look!"], "Yes.", "|") == "Where is it, Here, Look | Yes."
    seen = []
    m = Memory(lambda x: seen.append(x) or x, 2, "bar")
    assert m("d", ["a", "b", "c"]) == "d" and seen == ["b c | d"] and m("d", []) == "d" and m("", ["a"]) == ""
    m = Memory(lambda x: x.replace("|", ""), 1, "bar")
    assert m("d", ["a"]) == "d" and m.lost == 1
    assert verdict("Она на столе.", "она", "оно") == "right" and verdict("Оно", "она", "оно") == "wrong" and verdict("На столе", "она", "оно") == "unclear"
    assert verdict("She's a doctor", "she|she's", "he|he's") == "right" and verdict("The sheet", "she", "he") == "unclear"
    x = [("abc def", "abc deg"), ("что", "кто")]
    assert abs(chrf(x) - chrf_sum(chrf_counts(*p) for p in x)) < 1e-6
    same = [{"output": "abc", "reference": "abd"}] * 5
    assert gain(same, same) == (0, 0, 0)
    for pair, items in json.loads(PAIRS.read_text())["pairs"].items():
        for i in items:
            assert len(i) == 5 and not (set(i[3].split("|")) & set(i[4].split("|"))), (pair, i)
    print("ok")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(required=True)
    for name, fn in (("pairs", pairs), ("pieces", pieces), ("score", score), ("selftest", selftest)):
        q = s.add_parser(name)
        q.set_defaults(fn=fn)
        if name.startswith("p"):
            q.add_argument("model", choices=TRANSLATOR)
            q.add_argument("--marks", nargs="*", default=list(MARKS) if name == "pairs" else ["bar"], choices=MARKS)
        if name == "pieces":
            q.add_argument("pair")
            q.add_argument("set", choices=("tune", "test", "voices"))
            q.add_argument("ways", nargs="*", default=["none", "bar:1", "bar:2", "bar:3", "strange:2"], help="mark:phrases, none or strange:phrases")
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
