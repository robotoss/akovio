# First run on a Mac, 2027-01-02

Recognition and translation candidates on the same 325 FLEURS sentences per language (test part, revision `70bb2e84`, CC-BY-4.0). Explained in `docs/dev/research/first-run.md`.

- `recognition.md`: every recognition model and language.
- `translation.md`: every translator and direction, from correct and from recognized text.

Machine: Apple M4 Pro, 48 GB, macOS. Model versions and hashes: `models/candidates.json`; engines: `models/engines.json`. Cohere Nano, Nemotron, Whisper and LMT-60 used the GPU, the rest 4 CPU threads (TranscribePsy2: 2).

Known limits:

- Clean read speech only. No phone, no noise, no live speech, no context from previous phrases.
- NLLB translated in batches; on 24 sentences 21 came out identical to one-by-one translation.
- LMT-60 was run without beam search, while its authors use 5 beams.
- Some lost numbers and negations are differences in wording, see the counting rules in the scripts.
- chrF is our own implementation of corpus chrF2, not sacreBLEU.

Repeat: `asr_bench.py run MODEL LANG`, `mt_bench.py run MODEL PAIR`, then `score` in each.
