# Cutting speech into pieces

On phones TinyASR works best with [finished pieces](/dev/research/phone-test) of speech. On 2027-01-02 we looked for a way to cut live speech so that the translation comes soon and little is lost.

**Result:** cut at a pause. After 6 s without a pause give out only the finished part of the phrase. Recognition then makes 0.2–1.1 points more word errors than on whole recordings, and translation loses 1.8–3.0 points of chrF.

::: warning What these numbers are
Runs on a Mac, read speech only, recordings joined into streams of about two minutes. Pauses in a real conversation are different. Live conversation and noise with this cutting are `NOT_RUN`. It does work on phones: [the whole translation with a voice](/dev/research/phone-test#the-whole-translation-with-a-voice). The wait is an **estimate**.
:::

## How the best way works

```mermaid How a piece is cut
flowchart TB
  Sound["Live speech"]:::native --> Pause{"Pause of 0.25 s?"}:::guard
  Pause -->|yes| All["Recognize the piece, give out all words"]:::model
  Pause -->|no, 6 s have passed| Part["Recognize, give out the finished part of the phrase"]:::model
  Part --> Rest["The rest waits for the next piece"]:::shared
  Rest --> Pause
  All --> Mt["Translate"]:::shared
  Part --> Mt
```

Each time the model also hears the 3 s before the piece, so that it does not lose words at the cut. Words already given out are not repeated. A piece is at least 1.5 s long.

## What we tried

Word errors of TinyASR on the first 100 sentences of each language. These sentences served to choose the way.

| Way | EL | RU | EN | ES |
|---|---|---|---|---|
| Nothing is cut, whole recordings | 10.5% | 6.9% | 7.1% | 6.0% |
| Every 3 s | 30.4% | 21.9% | 21.2% | 20.3% |
| Every 5 s | 21.0% | 16.0% | 15.9% | 13.0% |
| At a pause, 4 s at most | 22.7% | 12.1% | 15.8% | 10.7% |
| At a pause, 6 s at most | 16.0% | 8.9% | 11.8% | 8.0% |
| The same, hearing 3 s before the piece | 14.6% | 8.3% | 10.4% | 8.6% |
| Sliding window: every 2 s, hearing 6 s before | 12.2% | 8.4% | 10.5% | 7.3% |
| **At a pause or by meaning, 6 s** | 12.4% | 7.0% | 9.5% | 7.6% |

The sliding window gives out words soonest, but tears phrases apart, and the translation suffers. The last row was counted before we fixed the error described below.

## Check on other speakers

200 more recordings per language: the same sentences read by other people. They took no part in choosing.

| | EL | RU | EN | ES |
|---|---|---|---|---|
| Word errors, whole recordings | 9.9% | 5.6% | 8.3% | 5.3% |
| Word errors, **pieces up to 6 s** | 10.8% | 5.8% | 9.4% | 6.2% |
| Word errors, pieces up to 4 s | 10.5% | 6.3% | 9.4% | 5.7% |
| Negations lost, whole → up to 6 s | 0 → 0 of 38 | 0 → 2 of 34 | 0 → 0 of 35 | 1 → 1 of 44 |
| Numbers lost, whole → up to 6 s | 6 → 6 of 49 | 2 → 1 of 59 | 1 → 1 of 57 | 7 → 11 of 56 |
| Wait, up to 6 s: median (slowest 5%) | 3.5 s (6.1) | 2.6 s (5.2) | 2.4 s (5.1) | 2.4 s (5.1) |
| Wait, up to 4 s: median (slowest 5%) | 2.7 s (4.3) | 2.1 s (3.8) | 2.0 s (3.7) | 2.0 s (3.7) |

The wait runs from the end of a spoken word to the moment its piece is ready for translation. It includes recognition at the speed we measured on a Redmi Note 10, but not translation or voice.

## Big models {#big-models}

Cohere Nano doesn't say when each word was spoken, so we cut its speech only at pauses. On 2027-01-02, after the live listening, we tried to make the wait steadier. Greek, the first 100 phrases, at the speed of a Pixel 9:

| Way | Errors, % | Translation into Russian, chrF | Wait, slowest 5%, s |
|---|---|---|---|
| At a pause, no longer than 6 s | 12.5 | 49.5 | 6.1 |
| The longer the piece, the shorter the pause needed; no longer than 5 s | 13.7 | 48.2 | 5.1 |
| At a pause, no longer than 4 s | 16.8 | 46.2 | 4.1 |

We kept six seconds. With five the wait is shorter, but phrases break in the middle of a thought: “periodic table” fell apart, and “πίνακας” on its own became the Russian word for a desk.

## How many errors we accept {#error-limit}

The limit (D-54) for a quiet place with the speaker nearby: **up to 15% wrong words, up to 10% lost numbers, up to 5% lost negations**. Above 25% wrong words the translation can't be relied on.

- **15%.** In [a test of live captions](https://arxiv.org/abs/2503.15120) deaf and hard-of-hearing viewers rated text with 2–5% errors well and with 10–15% as middling. More than 15% was not shown.
- **25%.** With lecture transcripts [people still managed](https://www.isca-archive.org/interspeech_2006/munteanu06_interspeech.html) up to 25% errors. But they were reading, while our text is then translated and heard once.
- **Numbers and negations.** We found no study with a ready limit. This is our own choice, made after we had the measurements.

This is how the models do when speech is cut into pieces. 220 phrases per language, reading aloud, on a Mac:

| Model | Language | Errors, % | Numbers lost | Negations lost | Passes |
|---|---|---|---|---|---|
| Cohere Nano | EL | 13.3 | 3 of 53 | 2 of 53 | yes |
| Cohere Nano | EN | 8.1 | 7 of 53 | 1 of 48 | yes, just |
| Cohere Nano | ES | 4.1 | 3 of 51 | 0 of 63 | yes |
| GigaAM v4 | RU | 4.9 | 3 of 57 | 2 of 51 | yes |
| TinyASR | EL | 12.4 | 3 of 53 | **5 of 53** | no |
| TinyASR | RU | 5.7 | 1 of 57 | **3 of 51** | no |
| TinyASR | EN | 9.7 | 1 of 53 | 2 of 48 | yes |
| TinyASR | ES | 5.8 | 4 of 51 | 0 of 63 | yes |

- **Some numbers are not lost but written in words.** Cohere Nano in English has 2 of its 7 like that: “eighteen hundreds” for 1800 and “four zero three” for 403. Without them it is 5 of 53.
- **The real losses are dangerous:** “10–60 minutes” became “10 to 16”, 117 skiers became 17, “25–30 years” became “20 530”.
- **In quiet Greek, Cohere Nano and TinyASR are almost equal.** Cohere loses fewer negations and is [steadier in noise](/dev/research/noise).
- Each row has only a few losses, so one or two more change the answer in the last column. With other speakers TinyASR lost 11 of 56 numbers in Spanish, which fails the limit.

## Translation

Firefox, through English, every piece on its own. chrF on the same other speakers, higher is better.

| Direction | Whole recordings | Up to 6 s | Up to 4 s |
|---|---|---|---|
| EL→RU | 50.9 | 48.9 | 47.4 |
| RU→EL | 52.4 | 50.6 | 49.3 |
| EN→RU | 58.7 | 55.7 | 54.1 |
| EN→EL | 55.5 | 53.6 | 52.7 |
| ES→EN | 60.3 | 58.4 | 57.5 |
| RU→EN | 62.7 | 60.9 | 59.3 |

Translation loses more than recognition, because it does not see the whole sentence. [One earlier phrase](/dev/research/earlier-phrases) wins back part of the loss.

## What we learned

- **A word right after a pause is easy to lose.** Our first version dropped it as already spoken, and it was often “not”: 5 of 63 in Spanish. After the fix, 0 of 63. The product needs a test for this.
- **Accurate models suffer from cutting too.** With cuts at pauses up to 6 s, Cohere Nano in Greek went from 8.0% to 13.3%, GigaAM in Russian from 3.4% to 4.9% (220 sentences). They were not tried with cutting by meaning.
- **The wait here is not the delay on a phone.** Here we count from every word, while [the delay limit](/dev/research/latency#limit) counts from the end of a piece. By that limit Greek into Russian passes and Russian into Greek does not.

## What is open

1. Live conversation with its own pauses and interruptions.

Script: `benchmarks/chunk_bench.py`.
