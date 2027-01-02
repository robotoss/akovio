# benchmarks

Replay harness, public fixtures, result schemas and reports. Results: `reports/2027-01-02-first-run` (clean speech), `reports/2027-01-02-live-speech` (YouTube clips).

| File | What it does |
|---|---|
| `fetch_models.py` | Downloads the models from `models/candidates.json` and checks them |
| `asr_bench.py` | Recognition: word errors, lost numbers and negations |
| `mt_bench.py` | Translation: direct or through English, from correct or recognized text |
| `tap.swift` | Lets the models hear one app on a Mac without saving the sound. macOS asks for permission |
| `live_bench.py` | Live speech: recognition and translation of one playback, stores counts only |

Downloads live in `.cache/`, raw results in `out/`. Neither is committed.

Only speech with clear permission to publish may be stored here. Method: `docs/dev/quality/benchmarks.md`.
