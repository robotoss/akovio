# Decisions and questions

What the owner has decided. These decisions win over any other document. The exact words of each answer are kept in `docs/data/decisions.json`.

<ProjectTable of="decisions" />

## What changed since the first requirements

| Before | Now |
|---|---|
| An uncertain amount is not spoken | It is spoken with a hedge: “roughly”, “something like”; of two similar numbers, both are spoken |
| 200–250 MB for the app with one language set | App up to 200 MB, with one language pair up to 1 GB |
| Cypriot Greek only after a native speaker’s check | Described as approximate, with an easy way to report mistakes |
| App folders at the repository root | Separate folders for docs, app and models |

Technical consequences are described in the [ADRs](/dev/adr/).

## Open questions {#open-questions}

Decisions that only the owner can make. Each has a recommendation, which is used as a working assumption until it is answered.

<ProjectTable of="questions" />

“Needed by” is the step that cannot finish without an answer. Every step starts with a round of questions to the owner (D-24), so there is no need to answer them all now.
