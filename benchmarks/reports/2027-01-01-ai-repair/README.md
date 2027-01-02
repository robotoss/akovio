# AI repair of recognition errors: source notes, 2027-01-01

Raw notes behind `docs/dev/research/ai-repair.md` and ADR 0009. Kept so that nobody has to start this research again from zero.

| File | Topic |
|---|---|
| `01_llm_correction_papers.md` | Papers on correcting transcripts with language models |
| `02_repair_without_rewriting.md` | Second pass, hints, voting, word confidence |
| `03_speech_translation_chain.md` | Repair before, during and after translation |
| `04_community_practice.md` | Hacker News, GitHub, Hugging Face |
| `05_small_trained_correctors.md` | Small trained correctors and phone speed |

How far to trust them:

- They were collected by AI research agents. All numbers belong to the cited authors; we ran nothing.
- We checked most of the figures used on the docs page against the original pages. The other figures were not checked: open the source before relying on one.
- The notes mark what came from page summaries or search excerpts. Reddit could not be read.
- Recommendations inside the notes are the agents' opinions. The decision is in ADR 0009.
- TinyASR pull requests #24 and #83 were still open on this date.
