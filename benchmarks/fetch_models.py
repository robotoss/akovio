#!/usr/bin/env python3
"""Download the files listed in models/candidates.json and check size and hash.

Files go to benchmarks/.cache/models, which git ignores. Finished files are
verified again and skipped, so the script can be restarted after a failure.

    python3 -I benchmarks/fetch_models.py           download and verify
    python3 -I benchmarks/fetch_models.py --check   verify only, no network
"""
import hashlib
import json
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEST = ROOT / "benchmarks" / ".cache" / "models"
CHUNK = 1 << 20


def target(f):
    parts = [f["repo"], f.get("pair"), f.get("architecture"), f["file"]]
    path = (DEST / "/".join(p for p in parts if p)).resolve()
    if DEST.resolve() not in path.parents:
        raise ValueError(f"path leaves the cache: {f['file']}")
    return path


def problem(f, path):
    """Return None when the file matches the manifest, otherwise the reason."""
    if not path.is_file():
        return "missing"
    size = path.stat().st_size
    if size != f["bytes"]:
        return f"size {size}, expected {f['bytes']}"
    if "sha256" in f:
        h, want = hashlib.sha256(), f["sha256"]
    elif "md5" in f:
        h, want = hashlib.md5(), f["md5"]
    else:
        h, want = hashlib.sha1(b"blob %d\0" % size), f["gitBlob"]
    with path.open("rb") as r:
        while block := r.read(CHUNK):
            h.update(block)
    return None if h.hexdigest() == want else "hash does not match"


def fetch(f):
    path = target(f)
    if problem(f, path) is None:
        return None
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(path.name + ".part")
    error = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(
                f["url"], headers={"User-Agent": "model-fetch", "Accept-Encoding": "identity"})
            with urllib.request.urlopen(req, timeout=60) as r, part.open("wb") as w:
                while block := r.read(CHUNK):
                    w.write(block)
            error = problem(f, part)
            if error is None:
                part.replace(path)
                return None
        except OSError as e:
            error = str(e)
        time.sleep(2 ** attempt * 2)
    return error


def main():
    files = json.loads((ROOT / "models" / "candidates.json").read_text())["files"]
    paths = [target(f) for f in files]
    if len(set(paths)) != len(paths):
        sys.exit("two files in the manifest share one path")
    check = "--check" in sys.argv
    work = (lambda f: problem(f, target(f))) if check else fetch
    bad, done, size = [], 0, 0
    with ThreadPoolExecutor(6) as pool:
        jobs = {pool.submit(work, f): f for f in files}
        for job in as_completed(jobs):
            f, error = jobs[job], job.result()
            if error:
                bad.append(f"{f['repo']}/{f['file']}: {error}")
                print("FAIL", bad[-1], flush=True)
            else:
                done, size = done + 1, size + f["bytes"]
                if f["bytes"] > 50e6:
                    print(f"ok {done}/{len(files)} {size / 1e9:.2f} GB {f['repo']}/{f['file']}", flush=True)
    print(f"{done} of {len(files)} files match, {size / 1e9:.2f} GB, {len(bad)} failed")
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()
