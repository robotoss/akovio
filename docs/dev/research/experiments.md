# Step 1: experiments

Step 0 collected candidates from sources. Step 1 runs them and picks the set of recognition, translation and voice that works best **together**. The step is done: see [what we picked](/dev/research/step-1-status).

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
| 2 | Launch the leading candidates briefly on an iPhone and an Android phone (D-35) | Which phone each model needs; speed, memory and warming, see the [first results](/dev/research/phone-test) | S1-10 |
| 3 | Recognition of Greek, Russian, English and Spanish (D-25): clean, noisy, far microphone | Errors per language, lost numbers and negations | S1-02 |
| 4 | Translation of the correct text, then of the recognized text | How much each part gets wrong; direct or through English | S1-02 |
| 5 | The same with 0, 1, 2 and 3 previous phrases | Whether context helps our languages | S1-02 |
| – | Put off (D-50): [reduce recognition errors](/dev/research/ai-repair) without AI: second pass, voting among variants, word scores | How many phrases they fix and how many they damage, added delay and memory | S1-09 |
| 6 | The same 30 phrases in every voice, names hidden | The owner's choice per language, time to first sound | S1-03 |
| 7 | The whole translation on a phone with a microphone and headphones, the owner listens | Lag, mistakes, natural sound, whether it is usable | S1-04, S1-07 |
| 8 | The same chain for 60 minutes without a charger on the iPhone and a Pixel 9 | Speed, memory, heat, battery | S1-07 |

The first sample comes from YouTube, and songs are an extra test (D-26), see [Test speech](/dev/quality/corpus). Only the early launch and the last experiment need phones. Folding phones, storage (S1-05, S1-06) and the comparison of similar apps (S1-08) moved out of step 1 (D-50).

## Sets to compare

We test only models that run offline on a phone (D-34), and we try every suitable one (D-36). Results are compared with the best of our own runs. We keep our own ranking: the authors' claim next to our measurement, with and without correction from context (D-33).

First we measure the parts alone, then whole chains. If the best parts come from different rows, they form a new set.

| Set | Recognition | Translation | Voice | Why |
|---|---|---|---|---|
| **A. Small** | TinyASR | TinyTranslate | Piper: el rapunzelina, ru denis | Smallest, open licenses for models |
| **B. Proven translator** | TinyASR | Firefox Translations (Bergamot) | Supertonic 3 | Mature translator, one voice engine for all languages |

These are only the first two sets. The full list of candidates is in [Models for the phone](/dev/research/phone-models); new sets are put together from the best parts.

Details and sources: [Recognition](/dev/research/recognition), [Translation](/dev/research/translation), [Voices and audio](/dev/research/voices-and-audio). To see how we test speaking clause by clause, read [Reducing delay](/dev/research/latency).

::: warning Known problems before we start
- TinyTranslate has no published quality for any pair with Greek. We have [measured it ourselves](/dev/research/first-run#translation).
- The Greek TinyASR pack knows no English and gives no confidence score.
- Piper uses GPL components and Supertonic is archived by its maker.
- Spanish was added after the research: its voice for set A is not chosen yet.
:::

## How we choose

| Check | Rule |
|---|---|
| Meaning | A set may get numbers wrong or lose a “not” more often than the best result we measured only within [the limits we picked](/dev/research/short-pieces#error-limit) (D-54) |
| Delay | The median up to 3 s, 95% of phrases up to 5 s ([why](/dev/research/latency#limit)) |
| Size | App with one language pair up to 1 GB ([ADR 0003](/dev/adr/0003-size-budget)) |
| Voice | The owner listens to male and female voices without knowing the names (D-29). Nobody can judge Greek as a native speaker yet (D-28) |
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
