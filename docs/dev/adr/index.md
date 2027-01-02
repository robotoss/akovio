# Architecture decisions

An ADR records one decision that would be expensive to reverse: what was chosen, why, and when to reconsider. Small choices stay in the code review.

| ADR | Decision | Status |
|---|---|---|
| [0001](/dev/adr/0001-repository-layout) | Docs, models and app code live in separate top-level folders | Accepted |
| [0002](/dev/adr/0002-hedged-output) | Uncertain speech is voiced with a hedge, not dropped | Accepted |
| [0003](/dev/adr/0003-size-budget) | App up to 200 MB, with one language pair up to 1 GB | Accepted |
| [0004](/dev/adr/0004-turn-based-conversation) | In the first release, people take turns speaking | Accepted |
| [0005](/dev/adr/0005-honest-accuracy) | Accuracy is described as approximate, mistakes can be reported | Accepted |
| [0006](/dev/adr/0006-shared-core) | Shared Kotlin core, fully native UI and audio | Proposed |
| [0007](/dev/adr/0007-clause-speech) | Translate clause by clause, keep 2–3 phrases of context | Accepted |
| [0008](/dev/adr/0008-language-packs) | Engines in the app, packs from stores with a master copy on GitHub | Accepted |
| [0009](/dev/adr/0009-no-ai-repair) | No AI layer that corrects recognized text; the idea is postponed | Accepted |

## Still to be decided

These need evidence from the experiments in step 1. Until an ADR is accepted, code must not depend on any particular answer.

| Topic | Decided in |
|---|---|
| Engine selection: ASR, MT, TTS, language identification, runtime | S2 |
| Exact rules for when a clause is ready | S2 |
| Audio ownership on each platform | S2 |
| Encrypted storage, keys and behaviour on a locked screen | S2 |
| Final minimum OS versions (target: iOS 17, Android 10) | S2 |
| Recognition repair without AI: second pass, voting | S2 |
| Adaptive layout and session continuity | S2 |
| Distribution and licensing | S2 |

## Format

Every ADR has the date and status, context, options compared, the decision, its consequences (privacy, latency, size, license, UX) and the conditions for revisiting it. A replaced ADR is kept and marked as superseded.
