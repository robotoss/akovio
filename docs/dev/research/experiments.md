# Step 1: experiments

Step 0 collected candidates from sources. Step 1 runs them and picks the set of recognition, translation and voice that works best **together**. Nothing on this page has been run yet.

```mermaid From candidates to one chosen set
flowchart TB
  subgraph mac["On a Mac"]
    direction LR
    Bench["Test bench"]:::shared --> Parts["Each part alone"]:::model --> Chain["Whole chains"]:::model
  end
  subgraph phone["On phones"]
    direction LR
    Speed["Speed, memory, heat"]:::native --> Listen["Listening in headphones"]:::native
  end
  subgraph pick["Decision"]
    direction LR
    Gate{"Good enough?"}:::guard -->|yes| Best["Best set"]:::shared
    Gate -->|no| Next["Another candidate or a changed goal"]:::stop
  end
  mac --> phone --> pick
```

## Order of work

| # | Experiment | Result | Task |
|---|---|---|---|
| 1 | Build the test bench: one script, the same recordings, any set of models | Results in files that can be reproduced | S1-01 |
| 2 | Recognition of Greek, Russian and English: clean, noisy, far microphone | Errors per language, lost numbers and negations | S1-02 |
| 3 | Translation of the correct text, then of the recognized text | How much each part gets wrong; direct or through English | S1-02 |
| 4 | The same with 0, 1, 2 and 3 previous phrases | Whether context helps our languages | S1-02 |
| 5 | The same 30 phrases in every voice, names hidden | The owner's choice per language, time to first sound | S1-03 |
| 6 | Whole chains on long recordings, speaking clause by clause | Lag, mistakes, natural sound | S1-07 |
| 7 | The best two chains on real phones, 60 minutes | Speed, memory, heat, battery | S1-07 |

Experiments 1–6 need no phone. Audio routes, folding phones and storage are short separate experiments (S1-04 to S1-06). The closest existing apps are installed and compared in S1-08.

## Sets to compare

First we measure the parts alone, then whole chains. If the best parts come from different rows, they form a new set.

| Set | Recognition | Translation | Voice | Why |
|---|---|---|---|---|
| **A. Small** | TinyASR | TinyTranslate | Piper: el rapunzelina, ru denis | Smallest, open licenses for models |
| **B. Proven translator** | TinyASR | Firefox Translations (Bergamot) | Supertonic 3 | Mature translator, one voice engine for all languages |
| **C. Quality ceiling** | Nemotron 3.5 ASR 0.6B | Hy-MT3 1.8B | Pocket TTS for Greek, Silero v5 for Russian | Too big for the size limit; shows how much quality we give up |

Details and sources: [Recognition](/dev/research/recognition), [Translation](/dev/research/translation), [Voices and audio](/dev/research/voices-and-audio). To see how we test speaking clause by clause, read [Reducing delay](/dev/research/latency).

::: warning Known problems before we start
- TinyTranslate has no published quality for any pair with Greek.
- The Greek TinyASR pack knows no English and gives no confidence score.
- Piper uses GPL components and Supertonic is archived by its maker.
:::

## How we choose

| Check | Rule |
|---|---|
| Meaning | A set may get numbers wrong or lose a “not” more often than set C only within a margin the owner has accepted |
| Delay | 2–3 s behind normal speech, see [Measurements and devices](/dev/quality/benchmarks) |
| Size | App with one language pair up to 1 GB ([ADR 0003](/dev/adr/0003-size-budget)) |
| Voice | The owner and at least one Greek speaker listen without knowing the names |
| License | Terms allow us to hand out the pack ([ADR 0008](/dev/adr/0008-language-packs)) |

Exact limits are agreed after the first run, when there is a baseline. If no set passes, we say so and the owner decides what to change. We never lower privacy or number accuracy quietly.

## What remains after step 1

- `benchmarks/`: scripts, results and the table of language directions. Recordings are not published without permission.
- `models/`: exact versions, hashes and licenses of what was tested, never the weights.
- A decision on the engines and minimum phones, as an ADR.
- The [requirements for recordings](/dev/quality/corpus) and the [measuring rules](/dev/quality/benchmarks) stay the same for every candidate.

## Excluded from production builds

| Excluded | Why | Allowed use |
|---|---|---|
| Apple Translation (`TranslationSession`) | Translation is local, but Apple may collect usage metrics including bundle ID and languages | Isolated benchmark baseline |
| Google ML Kit Translation | Input and output are local, but the terms describe metrics collection | Isolated benchmark baseline |
| ML Kit GenAI Speech Translation | Alpha, AICore, limited devices; Gemini Nano V4 needs at least 4 GB free; privacy unchecked | Extra comparison baseline |
| Any SDK with documented or unverified telemetry | Breaks the strict offline and privacy promise | Same |

A baseline is never a hidden fallback. If any ML Kit path were ever reconsidered, its data disclosure and attribution rules would be mandatory. "Built into the OS" does not mean no network and no metadata: system ASR and TTS are checked separately. System audio, security and asset delivery are used within OS policy.

For the GenAI API, documents describe a two-way session with audio results; check whether the alpha documents agree with each other, and which pairs and versions work. Being able to set an input locale does not prove that it can recognize two people speaking at once.
