#!/usr/bin/env python3
"""Run Akovio Bench on a connected phone and collect the results.

    python3 run_phone.py android push            copy models, recordings and the plan
    python3 run_phone.py android run [WORD ...]  start runs whose name contains a WORD,
                                                 one app launch each; ~WORD leaves runs out
    python3 run_phone.py android pull            collect what is already there
    python3 run_phone.py android sound           collect the sound the voices made
    python3 run_phone.py android clean           remove the app with all its files
    python3 run_phone.py summary                 table of everything collected

For an iPhone: iphone:UDID instead of android. Results go to benchmarks/out/phone/PHONE.
Before every run the script waits until the phone is cool: no heat warning, and on Android
a battery below 37 °C.
"""
import json
import statistics
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA, OUT = HERE / "build" / "data", HERE.parent / "out" / "phone"
APP, COOL, REST = "org.akovio.bench", 37.0, 20


def sh(*cmd, check=True):
    p = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    if check and p.returncode:
        raise SystemExit(f"{' '.join(map(str, cmd[:6]))}: {(p.stderr or p.stdout)[-600:]}")
    return p.stdout


class Android:
    home = f"/sdcard/Android/data/{APP}/files"

    def __init__(self, serial=None):
        adb = Path.home() / "Library/Android/sdk/platform-tools/adb"
        serial = serial or next((l.split()[0] for l in sh(adb, "devices").splitlines()[1:] if l.endswith("device") and not l.startswith("emulator")), None)
        if not serial:
            raise SystemExit("no Android phone connected")
        self.adb = [adb, "-s", serial]
        self.name = self.shell("getprop ro.product.model").strip().replace(" ", "-")

    def shell(self, cmd, check=True):
        return sh(*self.adb, "shell", cmd, check=check)

    def start(self, run=None):
        self.shell(f"am force-stop {APP}; am start -n {APP}/.app.MainActivity" + (f" --es run {run}" if run else ""))

    def push(self):
        self.start()  # the system creates the folder
        time.sleep(2)
        sh(*self.adb, "push", "--sync", f"{DATA}/.", self.home + "/")

    def result(self, run):
        return self.shell(f"cat {self.home}/results/{run}.json 2>/dev/null", check=False)

    def forget(self, run):
        self.shell(f"rm -f {self.home}/results/{run}.json")

    def sound(self, out):
        (out / "sound").mkdir(exist_ok=True)
        sh(*self.adb, "pull", f"{self.home}/results/.", out / "sound")

    def alive(self):
        return bool(self.shell(f"pidof {APP}", check=False).strip())

    def celsius(self):
        return int(next(l for l in self.shell("dumpsys battery").splitlines() if "temperature" in l).split()[-1]) / 10

    def clean(self):
        sh(*self.adb, "uninstall", APP)


class IPhone:
    def __init__(self, udid):
        self.udid, self.name = udid, f"iphone-{udid[-6:]}"
        self.process = None

    def ctl(self, *args, check=True):
        return sh("xcrun", "devicectl", "device", *args, check=check)

    def start(self, run=None):
        self.ctl("process", "launch", "--device", self.udid, "--terminate-existing", APP, *(["--run", run] if run else []))

    def push(self):
        for f in ("plan.json", "models", "audio"):
            if (DATA / f).exists():  # a plan with voices has no recordings
                self.copy("to", DATA / f, f"Documents/{f}")

    def copy(self, way, source, destination, check=True):
        self.ctl("copy", way, "--device", self.udid, "--domain-type", "appDataContainer", "--domain-identifier", APP,
                 "--source", source, "--destination", destination, check=check)

    def result(self, run):
        tmp = HERE / "build" / "pulled.json"
        tmp.unlink(missing_ok=True)
        self.copy("from", f"Documents/results/{run}.json", tmp, check=False)
        return tmp.read_text() if tmp.exists() else ""

    def forget(self, run):
        empty = HERE / "build" / "empty.json"
        empty.write_text("{}")
        self.copy("to", empty, f"Documents/results/{run}.json", check=False)

    def sound(self, out):
        self.copy("from", "Documents/results", out / "sound")

    def alive(self):
        return "AkovioBench.app" in self.ctl("info", "processes", "--device", self.udid)

    def celsius(self):
        return None  # iOS does not tell; the run itself records the heat state

    def clean(self):
        self.ctl("uninstall", "app", "--device", self.udid, APP)


def wait_cool(phone):
    time.sleep(REST)
    for _ in range(60):
        t = phone.celsius()
        if t is None or t < COOL:
            return
        print(f"  {t} °C, waiting", flush=True)
        time.sleep(30)
    raise SystemExit("the phone does not cool down")


def describe(r):
    lines = r.get("lines", [])
    if not lines:
        return f"{r.get('run')}: no lines, {r.get('error') or 'stopped'}"
    load, mb = sum(r["loadMs"]), (r.get("after") or {}).get("peakMb", -1)
    head = f"{r['run']:<46} {'ok' if r.get('finished') else 'STOPPED'} {r.get('error') or ''} load {load / 1000:.1f} s, peak {mb:.0f} MB"
    heard = [l for l in lines if l.get("seconds")]
    if r["run"].startswith("voice_"):
        said = [json.loads(l["outputs"][0]) for l in lines[1:]]  # the first phrase only warms up
        slow = sorted(s["ms"] for s in said)
        head += (f", {statistics.median(slow):.0f} ms per phrase, slowest 5% {slow[int(.95 * (len(slow) - 1))]:.0f} ms, first sound after "
                 f"{statistics.median(s['first'] for s in said):.0f} ms, {sum(slow) / 1000 / sum(s['seconds'] for s in said):.2f} s of work per second of sound")
    elif heard:  # work per 10 s of speech; the first sentence is left in
        per = sorted(10 * l["ms"][0] / 1000 / l["seconds"] for l in heard)
        head += f", {statistics.median(per):.1f} s per 10 s of speech, slowest 5% {per[int(.95 * (len(per) - 1))]:.1f} s"
    else:
        per = sorted(l["ms"][0] for l in lines)
        head += f", {statistics.median(per):.0f} ms per sentence, slowest 5% {per[int(.95 * (len(per) - 1))]:.0f} ms"
    late = [l for l in lines if l.get("late") is not None]
    if late:
        def part(a, b):
            v = [l["late"] / 1000 for l in late if a <= l["at"] < b]
            return f"{statistics.median(v):.1f}" if v else "-"
        head += f", behind speech {part(0, 120)} s at the start, {part(480, 1e9)} s at the end, heat {late[0]['heat']} -> {late[-1]['heat']}"
    return head


def pick(runs, words):
    """Names with any WORD; a word like ~chain leaves runs out."""
    yes, no = [w for w in words if w[0] != "~"], [w[1:] for w in words if w[0] == "~"]
    return [r for r in runs if (not yes or any(w in r for w in yes)) and not any(w in r for w in no)]


def main():
    if sys.argv[1] == "summary":
        for f in sorted(OUT.glob("*/*.json")):
            print(f.parent.name, describe(json.loads(f.read_text())))
        return
    kind, _, ident = sys.argv[1].partition(":")
    phone = Android(ident) if kind == "android" else IPhone(ident)
    runs = [r["id"] for r in json.loads((DATA / "plan.json").read_text())["runs"]]
    out = OUT / phone.name
    out.mkdir(parents=True, exist_ok=True)
    action, words = sys.argv[2], sys.argv[3:]
    if action == "push":
        phone.push()
    elif action == "sound":
        phone.sound(out)
    elif action == "clean":
        phone.clean()
    elif action == "pull":
        for run in runs:
            if text := phone.result(run):
                (out / f"{run}.json").write_text(text)
    elif action == "run":
        queue, hot = pick(runs, words), 0
        while queue:
            run = queue[0]
            wait_cool(phone)
            phone.forget(run)
            phone.start(run)
            text, started, dead = "", time.time(), 0
            while time.time() - started < 1500:
                time.sleep(5)
                text = phone.result(run)
                if '"finished":true' in text or '"error"' in text:
                    break
                dead = 0 if phone.alive() else dead + 1
                if dead == 2:  # killed or crashed: the partial file shows how far it got
                    break
            if text:
                (out / f"{run}.json").write_text(text)
            r = json.loads(text or "{}")
            print(describe(r), flush=True)
            # iOS tells its heat state only to the app, so a run that began on a hot phone is repeated
            if r.get("before", {}).get("heat") in ("moderate", "severe", "critical") and hot < 8:
                hot += 1
                print("  began hot, resting 3 min and repeating", flush=True)
                time.sleep(180)
                continue
            queue.pop(0)


main()
