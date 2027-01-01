# The project in a minute

Akovio is a free, open-source speech interpreter for iPhone and Android that works without the internet. We are building it because we found no app that is free, offline, translates continuously into headphones and knows both Greek and Russian.

<StepsLine />

We are at **step 0**: the research is collected, and the documentation is written and waiting for the owner's approval. The checks on GitHub have not run yet. There is no app code, and no model has been run yet.

## Main decisions and why

| Decision | Why |
|---|---|
| Everything runs on the phone, no cloud | Conversations are private, and the internet isn't everywhere |
| Live translation in headphones first, conversation later | This is how the owner plans to use it: headphones on, phone on the table or in the hand (D-18) |
| Translate in parts, 2–3 seconds behind | Waiting for the end of a sentence takes too long. We remember recent phrases so the meaning isn't lost ([ADR 0007](/dev/adr/0007-clause-speech)) |
| When unsure, say it with a hedge | If the app stays silent, the listener loses the meaning of the phrase ([ADR 0002](/dev/adr/0002-hedged-output)) |
| History keeps only text, no audio | This is an interpreter, not a voice recorder (D-21) |
| App up to 200 MB, with one language pair up to 1 GB | To leave room for good voices without letting the app grow endlessly ([ADR 0003](/dev/adr/0003-size-budget)) |
| iPhone first, then Android | The owner's decision: one platform first, then the other (D-21) |

All of them are in [Decisions and questions](/project/decisions). [What we use and why](/dev/stack) explains the technology and models.

## What we need from the owner {#owner}

1. **Read** this page, [What is Akovio](/guide/), [What we use and why](/dev/stack) and the [decisions](/project/decisions). The rest is optional.
2. **Say whether it is fine**, or send comments.

The owner has already answered the questions for step 0; the other [open questions](/project/decisions#open-questions) wait for their steps. The commit and step 1 happen only on a separate request. Once the docs reach `main`, the site publishes itself.

Next comes [step 1](/dev/research/experiments): we run the models and choose the best combination.

## Want to help?

There is no app yet, so the most useful thing is to check facts and translations and find mistakes in the docs. We especially need people who speak Greek, including Cypriot Greek. [How to join in](/dev/workflow/) explains where to start.

## How much is done

<StatusSummary />

Details are in the [step 0 report](/project/reports/step-0). We don't show a percentage, because the tasks differ too much in size.
