# benchmarks

Replay harness, public fixtures, result schemas and reports. Results: `reports/2027-01-02-first-run` (clean speech), `reports/2027-01-02-live-speech` (YouTube clips). Phones: `docs/dev/research/phone-test.md`.

| File | What it does |
|---|---|
| `fetch_models.py` | Downloads the models from `models/candidates.json` and checks them |
| `asr_bench.py` | Recognition: word errors, lost numbers and negations |
| `mt_bench.py` | Translation: direct or through English, from correct or recognized text |
| `tap.swift` | Lets the models hear one app on a Mac without saving the sound. macOS asks for permission |
| `live_bench.py` | Live speech: recognition and translation of one playback, stores counts only |
| `noise_bench.py` | The same recordings with voices around and a phone 3 m away |
| `chunk_bench.py` | Ways to cut live speech into pieces: errors, estimated wait, translation of the pieces |
| `context_bench.py` | Does the translator do better when it sees earlier phrases |
| `voice_bench.py` | The same 30 phrases in every voice, a page for blind listening |
| `phone/` | Akovio Bench, a temporary app that runs the models on phones (D-40). `build.sh` builds it, `prepare.py` lays out the data, `run_phone.py` runs it over the cable, `compare.py` compares the texts with the Mac |

Downloads live in `.cache/`, raw results in `out/`. Neither is committed.

Only speech with clear permission to publish may be stored here. Method: `docs/dev/quality/benchmarks.md`.
