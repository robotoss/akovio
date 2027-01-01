---
name: grill-owner
description: Interview the owner about open Akovio decisions and record the answers. Use at the start of every step (D-24), before architecture is fixed, before an irreversible choice, at a step gate, or when the owner says "grill me".
---

# Grill the owner

Every step from S1 on starts with this, before its first task. Take the open questions whose `neededBy` is this step or earlier, add the ones the step itself raises, and leave the rest for later.

1. Read `docs/data/decisions.json`, `docs/data/questions.json`, accepted ADRs and the requirements. Never ask again about something already decided.
2. Find facts yourself: code, docs, sources. Ask only for decisions that belong to the owner.
3. Take the questions whose prerequisites are settled. A question that depends on another open answer waits for the next round.
4. Ask up to four per round, in Russian, in plain words. Each has a recommended answer first, the alternatives, and what each one costs. One decision per question: never bundle several details into one "do you agree?".
5. Record every answer at once:
   - `docs/data/decisions.json`: next `D-xx`, the date, both languages, and `ownerWords` exactly as the owner wrote them.
   - Close or add questions in `docs/data/questions.json`. An undecided one stays `open` with a recommendation.
   - Write or amend an ADR when the decision is expensive to reverse.
6. If an answer changes a requirement, name the change to the owner in one sentence. Then find and update every page that states the old rule.

Before a gate, also list the details you added yourself and ask about each one that a user would notice.

Done when no question needed by the current step is open, and the owner has confirmed the summary.
