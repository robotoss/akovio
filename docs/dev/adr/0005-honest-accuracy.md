# 0005. No accuracy promises without testing

**Accepted** · 2027-01-01 · owner decisions D-07, D-22, D-23, D-28 · requirements R19, R21

## Context

We have not yet found a reviewer for Greek, standard or Cypriot (D-28, open question Q-05). A model that supports the code `el` is not proven to understand the dialect. Waiting for a full expert evaluation would block the project.

## Decision

Support is described as approximate. The app, the guide and the store page say plainly that mistakes happen, and ask people to report them.

- Every language has a visible support level: **checked**, **approximate** or **experimental**. Greek starts as approximate, Cypriot Greek as experimental.
- “Checked” requires dated test results and a review by someone who speaks the language.
- “Report a mistake” prepares a report on the device. It contains no speech or text by default. The user may add a phrase, sees everything before sending, and sends it through the system share sheet.
- Nothing is ever sent automatically.

The owner confirmed the three levels (D-22). Standard Greek comes first; we may work on the Cypriot dialect afterwards (D-23).

## Consequences

- A native speaker's review is wanted, but the release does not depend on it. It remains open question Q-05.
- Automatic tests on numbers, names and negations remain mandatory. Honest wording does not replace them.
- Reports become regression cases only after the sender agrees and personal details are removed.

## Revisit when

If a reviewer is found, or reports show the same kind of mistake repeatedly in one language.
