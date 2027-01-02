# 0009. No AI layer that corrects recognized text

**Accepted** · 2027-01-01 · owner decision D-38 · requirements R20, R21, R22

## Context

We planned a small language model on the phone that would correct misheard words by meaning. Before building it we [collected what others have published](/dev/research/ai-repair). Small models that rewrite text more often made it worse, and we found no measurements for Greek, Russian or Spanish on a phone.

This record exists so that nobody returns to the idea in half a year, starts from zero and repeats the same mistake.

## Options

| Option | For | Against |
|---|---|---|
| Ready small model rewrites the text | Easy to add | Breaks correct text, can flip the meaning, takes most of the 2–3 s lag and up to 500 MB |
| The same model works on the English text | It knows English best | The sound of the original word is already lost; no studies found |
| Our own model trained to correct | Helps in published tests | Hundreds of thousands of examples per language, and the gain is modest |
| **No AI layer; second pass, voting and a hedge** | Invents nothing, needs no extra model | Fixes only what the recognizer can hear |

## Decision

- Step 1 and the first release have **no AI layer** that corrects text. Its models are not tested now.
- Recognition errors are reduced by choosing a better recognizer, a second pass with full context and voting among its variants.
- Where doubt remains, the app [adds a hedge](/dev/adr/0002-hedged-output).
- The idea is postponed, not forbidden. The research and its numbers stay in the repository.

## Consequences

- Up to 500 MB and 1–3 s per phrase stay free for recognition, translation and voice. The time is our calculation, not a measurement.
- Some misheard words will stay wrong. The listener hears a hedge instead of a smooth guess, if the app noticed the doubt.
- Qwen, Gemma and mmBERT are already downloaded and stay in the local cache.

## When to revisit

Come back to this when at least one of these is true:

- our measurements show many errors that a person can fix from the text alone, and the second pass and voting don't remove them;
- a model that fits on a phone appears with an independently measured gain in Greek, Russian or Spanish recognition errors;
- we have enough real pairs "recognized text – correct text" to train our own model.

Then start from these rules instead of from zero:

1. Read [the research](/dev/research/ai-repair) and check what has changed since 2027-01-01.
2. Don't begin with a ready model and a prompt: that is the path that failed for others.
3. Edit only doubtful words. Never let the model change numbers, negations or names.
4. Compare with doing nothing, on the same recordings. Count broken phrases as well as fixed ones, and judge the translation, not only the text.
5. If time runs out, keep the original text.
