# When the app is unsure

When the app did not hear clearly or doubts the translation, it voices what it heard and adds a hedge. What the listener hears is decided in [ADR 0002](/dev/adr/0002-hedged-output); the repair design is a proposal that still has to prove its value. Repair by a language model is postponed ([ADR 0009](/dev/adr/0009-no-ai-repair)): for now it means a second pass or another variant from the recognizer.

::: warning Never fill a gap with a guess
The app voices what an engine really heard, with a hedge if there is doubt. It does not add plausible content.
:::

## Three paths

```mermaid Fast, repair and abstain paths
flowchart TB
  Hyp["Raw hypothesis"]:::model --> Pol{"Stability, confidence, context"}:::guard
  Pol -->|clear| Fast["Fast path: normalize, translate"]:::shared
  Pol -->|doubtful| Rep["Repair path: rerank, re-decode or correct"]:::model
  Pol -->|unusable| Abs["Abstain: say it was unclear"]:::stop
  Fast --> Guard{"Semantic guard"}:::guard
  Rep --> Guard
  Guard --> Led["Target stability, commit ledger"]:::shared
  Abs --> Led
  Led --> Out["Speech and captions"]:::native
```

The paths are logical. One engine may combine them if the contracts and quality hold. No fragment has to wait for an extra model.

Repair is optional:

- It runs only when confidence is low and is limited in time, context and compute. When a limit is reached, the original version or an uncertainty mark is used; text is never lost silently.
- Repair before translation, inside it and after it are compared. Post-editing must not translate again or add facts.
- If audio is re-decoded, only a short problem window from a bounded RAM buffer is used. No audio goes to disk.
- Stable and committed text changes only by the [commit rules](/dev/architecture/data-flow). Spoken text is never rewritten.
- A serious error found after playback gets a short, clearly linked correction. The app corrects itself aloud only for numbers and negations ([ADR 0007](/dev/adr/0007-clause-speech)).
- The app never translates its own voice in a loop.

## What the listener hears

| Situation | Spoken | On screen |
|---|---|---|
| Clear | Translation | Translation |
| Doubtful, one hypothesis | Hedge plus what was heard | Fragment marked uncertain, original available |
| Two numbers compete, such as 5,200 and 5,700 | Both with a hedge: “5,200 or 5,700, not sure” | Both values |
| No usable hypothesis | Says the fragment was unclear | Gap marked |
| Doubtful negation | Hedged like a number | Marked |

A missing confidence signal means “unknown”, never “certain”. In a conversation the user may ask the other person to repeat. In live translation the app marks the place quietly and does not stop the stream for every word. Fast, Natural and Accurate may use different policies, but none allows invented content.

## Numbers and auction statuses

Numbers are extracted from the source text in parallel with translation, so a translation error cannot hide a wrong number. The interface may highlight completed amounts, currencies, lots, “sold”, and the current and next bid.

- An offer is never presented as a confirmed bid.
- The app never places bids or takes any other action on what it hears.
- A separate auction mode is not planned. Whether it is worth having is decided after the S1 experiments.

## Semantic guard

The guard checks normalized numbers, signs, currencies, dates, units, names and reference numbers, negations, conditions, modality, speaker and direction.

Matching digits do not prove correctness if recognition already damaged the source, so the source is checked separately. The guard is not a truth detector: its false alarms and misses are measured. On a conflict it does not guess.

## Context window

The context is a bounded rolling window with direction, source and target text, glossary version, domain hint and allowed languages. It is reset when the session, language or participant changes, or recovery fails. Private history is not used for context or training by default.

## What is recorded

A repair result holds structured facts: status, evidence kind (other acoustic candidate, dictionary, contextual suggestion), original, candidate, reason code and uncertainty. The model's reasoning is not stored.

Debug fixtures keep raw and repaired source as separate immutable records. Normal history, only when enabled, keeps the agreed minimum: source text, translation and a correction flag. Audio, candidates and prompts are never saved automatically.

## Speech is data

::: danger Spoken words are never instructions
Everything that arrives at run time, including speech and glossaries, is data. A model translator has no tools, network, shell, history or file access, and returns bounded structured output. Tests include prompt injection inside a phrase to translate.
:::

## Glossary packs

Optional local packs, proposed: general, car auctions, travel, everyday talk; others only with proven value. The user does not have to pick a topic first.

A pack is not necessarily a model: it can be a small versioned set of word forms, synonyms, transliterations, allowed units, approved translations and pronunciation hints. Recognition biasing, translation constraints and pronunciation stay separate. A pack does not override the everyday meaning of a word without context. Adding your own terms locally is a later proposal (P1/P2); import accepts only a safe data-only format with size limits and no code execution.

Illustrative test cases, not claims about real dialect usage:

| Heard | Expected |
|---|---|
| `εντάξει, full service history` | “Хорошо, полная история обслуживания” |
| `όχι πέντε χιλιάδες, τέσσερις` | “Не пять тысяч, четыре”, adding “thousand” only if context confirms |
| `reserve price`, `sold`, `current bid`, `starting price` | Four different auction statuses |

Real Cypriot slang must come from native speakers and licensed corpora; no invented dialect words. Names, brands, mixed phrases and unknown entities are kept as they are. See [context and repair research](/dev/research/translation-quality) and [mixed languages](/dev/research/translation-quality#mixed-languages).
