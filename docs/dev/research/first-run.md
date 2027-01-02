# First results on a Mac

We ran eight recognition models and five translators on the same public recordings. TinyASR keeps its authors' promise and stays tiny, other models are more accurate but at least six times bigger, and translating through English is at least as good as translating directly.

::: warning What these numbers don't tell you
- This was a Mac. Speed, memory and heat on a phone are `NOT_RUN`.
- People read written sentences aloud in quiet rooms. Live speech has its own page: [First test on live speech](/dev/research/live-speech). Noise and a distant microphone are `NOT_RUN`.
- No limit for "good enough" has been agreed yet, and no model has been chosen.
:::

## What we ran

- **Recordings:** [FLEURS](https://huggingface.co/datasets/google/fleurs), test part, CC-BY-4.0. We took the 325 sentences that exist in Greek, Russian, English and Spanish, one recording of each.
- **Conditions:** every model got the same files and was told the language. Scripts: [`asr_bench.py`](https://github.com/robotoss/akovio/blob/main/benchmarks/asr_bench.py) and [`mt_bench.py`](https://github.com/robotoss/akovio/blob/main/benchmarks/mt_bench.py).
- **Chance:** we redrew the sentences at random to see which differences hold. Where a difference could be luck, the text says so.

## Recognition

Share of wrong, missing and extra words, %. Lower is better. All numbers are measured.

| Model | EL | RU | EN | ES |
|---|---|---|---|---|
| Cohere Nano, 335 MB | **8.2** | – | **4.5** | 3.0 |
| TinyASR, 32–36 MB per pack | 10.7 | 5.7 | 7.9 | 5.6 |
| TinyASR, streaming | 10.8 | 5.9 | 7.8 | 5.6 |
| Whisper turbo, 574 MB | 14.1 | 4.8 | 4.6 | **2.9** |
| TranscribePsy2, 431 MB | 25.1 | 5.2 | 4.6 | 3.1 |
| Nemotron Unified, 485 MB | 30.3 | 6.7 | 5.2 | 3.3 |
| Parakeet Redux, 388 MB | 33.6 | 7.8 | 6.2 | 4.4 |
| Canary 180M, 207 MB | – | – | 8.5 | 7.0 |
| GigaAM v4, 247 MB | – | **3.7** | 5.9 | – |
| GigaAM Multilingual v2, 465 MB | – | **3.5** | 5.1 | 3.0 |

A dash means the model doesn't know the language. In English and Spanish, Cohere Nano and Whisper are equal within chance. We didn't run that check on the two GigaAM models in Russian, 0.2 points apart, so treat them as equal.

**TinyASR loses nothing when it streams.** We fed it pieces of 0.1 s and compared the final text. How late the words appear is `NOT_RUN`. The other models were tested on whole recordings only.

### Claimed and measured

| Model | Language | Authors' claim | We measured |
|---|---|---|---|
| TinyASR | EL / RU / EN / ES | 10.6 / 5.1 / 7.8 / 5.7 | 10.7 / 5.7 / 7.9 / 5.6 |
| Cohere Nano | EL | 7.4 | 8.2 |
| Nemotron Unified | EL | 13.4 | 30.3; 15.1 if the letter ς is ignored |
| Parakeet Redux | EL | 32 | 33.6 |

The authors may have used other sentences and counting rules, so small gaps mean nothing.

**The missing ς.** Nemotron, Parakeet and TranscribePsy2 drop the Greek letter ς at the ends of words. Probably their vocabulary lacks it. Ignoring this letter, they still get 15–19% of words wrong.

### Numbers and "not"

Lost numbers / lost negations. The heading shows how many there were. "Ten", "10" and "X" count as the same number.

| Model | EL (92 / 71) | RU (94 / 71) | EN (91 / 60) | ES (87 / 82) |
|---|---|---|---|---|
| Cohere Nano | 5 / 2 | – | 5 / 1 | 4 / 1 |
| TinyASR | 9 / 3 | 4 / 2 | 4 / 1 | 10 / 2 |
| TinyASR, streaming | 9 / 2 | 4 / 2 | 4 / 1 | 9 / 2 |
| Whisper turbo | 8 / 2 | 6 / 1 | 2 / 1 | 8 / 0 |
| TranscribePsy2 | 18 / 3 | 8 / 2 | 1 / 1 | 5 / 0 |
| Nemotron Unified | 11 / 5 | 8 / 2 | 6 / 1 | 5 / 0 |
| Parakeet Redux | 13 / 7 | 7 / 1 | 3 / 1 | 2 / 0 |
| Canary 180M | – | – | 10 / 2 | 12 / 0 |
| GigaAM v4 | – | 2 / 2 | 1 / 1 | – |
| GigaAM Multilingual v2 | – | 4 / 2 | 3 / 1 | 7 / 0 |

::: danger TinyASR drops a zero in Spanish
40,000 became 4,000, 10,000 became 1,000 and 30,000 became 3,000. Such a mistake sounds believable, so a listener won't notice it.
:::

A few of these losses are only differences in writing, such as 11.35 instead of 11:35, so the true numbers are slightly lower.

## Translation

The score is chrF: how closely the letters match a human translation, from 0 to 100. Higher is better. Compare models only within one column: scores of different languages aren't comparable. The input is the correct text.

| Translator | EL→RU | RU→EL | EL→ES | ES→EL | RU→ES | ES→RU |
|---|---|---|---|---|---|---|
| Firefox, through English | 45.9 | **46.3** | **47.8** | **45.3** | 49.3 | 47.1 |
| TinyTranslate, through English | **46.1** | 42.5 | 47.5 | 41.6 | **50.8** | **48.9** |
| TinyTranslate, direct | 44.7 | 42.2 | 46.3 | 41.4 | 49.9 | 48.3 |
| OPUS tiny, through English | 44.8 | 44.6 | 47.2 | 43.2 | 47.3 | 44.5 |
| LMT-60 0.6B, direct | 36.5 | 32.4 | 39.7 | 32.9 | 42.6 | 40.9 |
| NLLB 600M, direct | 45.3 | 43.2 | 47.7 | 42.0 | 48.4 | 45.6 |

| Translator | EL→EN | EN→EL | RU→EN | EN→RU | ES→EN | EN→ES |
|---|---|---|---|---|---|---|
| Firefox | 57.1 | **52.9** | 59.6 | 57.3 | 58.1 | 55.8 |
| TinyTranslate | 55.3 | 47.1 | **59.9** | **57.4** | **59.1** | **57.1** |
| OPUS tiny | 57.1 | 51.7 | 56.8 | 53.4 | 55.6 | 54.8 |
| LMT-60 0.6B | 51.8 | 38.5 | 57.8 | 50.1 | 57.3 | 51.1 |
| NLLB 600M | **59.2** | 50.3 | 59.8 | 53.8 | **59.1** | 55.1 |

- **Through English is not worse.** For TinyTranslate it is better for EL→RU, EL→ES and RU→ES; in the other three pairs the difference could be luck. It needs two translations in a row, so on the Mac it takes about twice as long: 39 ms a sentence instead of 21.
- **Into Greek, Firefox is clearly better** than TinyTranslate, by 4–6 points. Between Russian and Spanish TinyTranslate is ahead by about 2. EL→RU, RU→EN and EN→RU are equal within chance.
- **NLLB is the best for EL→EN** (59.2), but weaker than Firefox into Greek. It takes 647 MB, and its license is non-commercial.
- **The larger Firefox model for EN→RU gave nothing:** 57.3 for both sizes.
- **Translators rarely lose numbers.** In all 12 directions Firefox lost 3 of 1,010, TinyTranslate going direct lost 9.
- **Translators do lose "not".** Firefox lost 15 of 578, TinyTranslate 14, LMT-60 24, NLLB 36. We look for listed words such as "not" and "without", so a good translation with an opposite word also counts as a loss.

## Recognition and translation together

Firefox translates what the recognizer heard. In brackets is the loss compared with the correct text.

| Direction | TinyASR | More accurate recognizer |
|---|---|---|
| EL→RU | 43.2 (−2.7) | Cohere Nano: 43.8 (−2.1) |
| EL→EN | 52.5 (−4.6) | Cohere Nano: 53.8 (−3.3) |
| RU→EL | 44.8 (−1.5) | GigaAM: 45.3 (−1.0) |
| RU→EN | 57.3 (−2.3) | GigaAM: 57.9 (−1.7) |
| ES→RU | 45.1 (−2.0) | Cohere Nano: 46.4 (−0.7) |

These recognizers are seven to ten times larger and add 0.5–1.3 points. For EL→RU and RU→EL that is at the edge of chance. Numbers are different: with TinyASR the chain lost 95 of 1,010, almost all of them during recognition.

## Speed on a Mac

An Apple M4 Pro, one model at a time, 20 sentences, one run. This only shows which models are heavy; it doesn't predict a phone.

| Recognition | Seconds of work per 10 s of speech | Runs on |
|---|---|---|
| Nemotron Unified | 0.08 | GPU |
| Cohere Nano | 0.09 | GPU |
| GigaAM v4 | 0.11 | CPU |
| TinyASR, whole recording | 0.14 | CPU |
| Canary 180M | 0.35 | CPU |
| Parakeet Redux | 0.45 | CPU |
| Whisper turbo | 0.69, with loading | GPU |
| TinyASR, streaming | 2.2 | CPU |

Streaming TinyASR does about 16 times more work than on a whole recording, because it listens to the same speech again and again. This is the first thing to check for heat on phones. TranscribePsy2 wasn't timed.

Greek to English, median per sentence: Firefox 13 ms, TinyTranslate 21 ms, OPUS tiny 85 ms, LMT-60 128 ms (GPU), NLLB 597 ms.

## What we'd look at next

This is a suggestion, not a decision.

1. **Chains to try first:** TinyASR with Firefox as the small one; Cohere Nano for Greek and Spanish and GigaAM for Russian with Firefox as the accurate one.
2. **Protect numbers** in TinyASR, above all Spanish thousands. This belongs to task S1-09.
3. Voices, earlier phrases, noise and phones were tested later: [what we picked and what is left](/dev/research/step-1-status).

Raw tables are in [`benchmarks/reports/2027-01-02-first-run`](https://github.com/robotoss/akovio/tree/main/benchmarks/reports/2027-01-02-first-run).
