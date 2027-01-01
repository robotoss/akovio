---
name: skeptical-review
description: Try to disprove the claims of a finished Akovio change or document. Use after the ordinary review for M and L tasks, before a step gate, and before any public claim.
---

# Skeptical review

Work read-only and independently of the author. Read the task, requirements, diff and raw reports before the author's summary.

Before checking, list what could have gone wrong. Then look for counterexamples:

- **Offline and private:** any network path, SDK telemetry, speech text in logs, a new permission?
- **Meaning:** lost words at chunk borders, invented numbers, flipped negation, a confident tone over a doubtful result, a phrase spoken twice?
- **Races:** stop, cancel, route change, lock and fold at the same time; late callbacks; two captures?
- **Storage:** plaintext in WAL, cache or export; a key that outlives deletion?
- **Tests:** do they check real behaviour or only mocks? Was the red step real? Does a retry hide instability?
- **Claims:** is a number measured, or copied from a model card? Does the license cover the weights and the voice?
- **Shape:** dependency direction, needless abstraction, native feel, accessibility.

Report each finding as `BLOCKER | MAJOR | MINOR | NOTE`, file and line, how to reproduce. End with `PASS`, `BLOCK` or `CONDITIONAL` (with a checkable condition) and the remaining risk. If the same agent wrote the change, say that the review was not independent.
