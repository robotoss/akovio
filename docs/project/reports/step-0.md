# Step 0 report: documentation and agreement

**2027-01-01** · documentation and research only. There is no app code, and nothing has been measured on a phone.

## What is ready

- This site in English and Russian: [for users](/guide/), [for developers](/dev/) and [about the project](/project/).
- Separate folders for the app, models, benchmarks, docs and tools.
- Project skills and agents for writing, research, review and testing.
- 24 [decisions](/project/decisions) by the owner and eight [architecture records](/dev/adr/), one of them still a proposal.
- Research with dated sources on [delay](/dev/research/latency), [recognition](/dev/research/recognition), [translation](/dev/research/translation), [voices](/dev/research/voices-and-audio) and [competitors](/dev/research/competitors). Facts about [devices](/dev/design/adaptive), [background audio](/dev/architecture/audio), [privacy](/dev/privacy/) and [stores](/dev/release/) were checked against Apple, Google and EU pages.
- A plan for [step 1](/dev/research/experiments): what we run, in which combinations, and how we choose.

## What research changed

| Finding | What we do |
|---|---|
| Waiting for a full sentence is the largest avoidable delay | Speak clause by clause with a 2–3 s lag, keep 2–3 phrases of context |
| Telegram's models are small: about 500 MB with the app for Greek and Russian (estimate) | First candidates for recognition and translation |
| Nobody has published Greek → Russian quality for models this small | Build our own test set before choosing |
| The Greek model knows no English | Mixed speech is not promised in the first release |
| Neither library reports how sure it is | S1 must find a signal for “roughly” and “I think” |
| Apple-hosted packs need iOS 26 | GitHub holds the master copy and serves older phones |
| Google develops Android interfaces in Compose first; Views are only maintained | Keep Views for now, decide again in step 2 (Q-27) |
| EU rules on synthetic speech have applied since August 2026 | Say openly that the voice is machine generated; ask a lawyer before release |
| We found no free app that translates Greek and Russian continuously in headphones, offline | Build our own on existing libraries |

## How it was checked

| Check | Result |
|---|---|
| English and Russian pages match, project data is consistent | Passed locally |
| Site build and internal links | Passed locally |
| Layout of every page: phone, laptop and desktop widths, dark and light | 100 pages, 400 checks for cut text, overflow and contrast: no problems found |
| Independent review of the original brief against the docs | 30 findings, all handled |
| Five independent readers: ordinary user, developer, owner | The first three rejected the site: unclear what is for whom. We rebuilt it and fixed what the next two found |
| GitHub Actions workflow | `NOT_RUN`, nothing has been pushed |
| Any model on any phone | `NOT_RUN` |
| Competing apps installed and compared | `NOT_RUN` |

## What is still open

- Whether the owner approves step 0: they are reading the docs.
- Which exact phones we measure on: decided in step 1 (Q-02).
- Name and logo have not been checked against existing trademarks; needed by step 9 (Q-08).
- The remaining [open questions](/project/decisions#open-questions) use our recommendation until the owner answers.

## Next

Step 1 is [experiments with models](/dev/research/experiments): voices, recognition and translation first separately, then as whole chains, until the best set is chosen. Product code starts only after step 2.
