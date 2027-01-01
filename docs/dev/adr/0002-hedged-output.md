# 0002. Say it, but flag doubt

**Accepted** · 2027-01-01 · owner decision D-05 · requirement R21

## Context

Streaming recognition is sometimes unsure, and a wrong number can cost money. The first draft of the requirements kept unconfirmed amounts silent. The owner decided otherwise: auctions are only one example of use, and in any situation hearing “roughly five thousand” is more useful than hearing nothing.

## Options

| Option | For | Against |
|---|---|---|
| Stay silent, show “not confirmed” | No wrong number is ever spoken | The listener loses the meaning of the phrase |
| Speak as usual | Fast and simple | Hides the doubt, breaks R21 |
| Speak with a hedge | Keeps the meaning and shows the doubt | A hedge can be missed or misunderstood |

## Decision

The app speaks the best hypothesis it actually heard and adds a short hedge in the listener's language: “roughly”, “something like”, “it sounded like”. The screen marks the same fragment as uncertain and can show the original.

Limits that keep this honest:

1. The hedge only covers something a recognition engine really produced. The app never fills a gap with a plausible guess.
2. If there is no usable hypothesis, the app says that the fragment was unclear. It does not invent content.
3. If two numbers compete, such as 5,200 and 5,700, the app does not pick the more plausible one. It speaks both with a hedge, “5,200 or 5,700, not sure”, and shows both on screen.
4. A missing confidence signal is treated as “unknown”, never as “certain”.
5. A lost or doubtful negation is hedged the same way as a number.

The decision to speak with a hedge is the owner's, and the owner also confirmed rule 3 (D-22). We added the other rules.

## Consequences

- Translation results carry an uncertainty marker per fragment, so the speech queue and captions can treat it consistently. See [When the app is unsure](/dev/architecture/uncertainty).
- Hedge phrases are localized and tested for all eight languages.
- Tests count separately: wrong numbers spoken confidently, wrong numbers spoken with a hedge, and correct numbers hedged needlessly. The first kind is a release blocker.

## Revisit when

If listening tests show that people take hedged numbers as confirmed, or that hedges appear so often that they are ignored. Exactly how a hedge should sound is open question Q-03.
