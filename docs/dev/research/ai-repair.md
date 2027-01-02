# Can AI fix misheard words?

Short answer: a small model that rewrites text by meaning is more likely to harm than help. Listening again with full context, choosing among the recognizer's own variants and honestly showing doubt look safer. This page collects what others have published up to 2027-01-01 and what we do instead.

::: warning None of this is our measurement
All numbers belong to the authors of the papers and projects. Different tests cannot be compared with each other. For Greek, Russian and Spanish on a phone the status of every method is `NOT_RUN`.
:::

"Word errors" below is the share of wrong, missing and extra words. Lower is better.

::: info Decision: not now
We planned such a layer and dropped it for now: [ADR 0009](/dev/adr/0009-no-ai-repair). It also says when to return to the idea and where to start. This page keeps the evidence, all the numbers, including those not shown here, are in [AI repair: all the numbers](/dev/research/ai-repair-evidence), and the raw notes are in [`benchmarks/reports/2027-01-01-ai-repair`](https://github.com/robotoss/akovio/tree/main/benchmarks/reports/2027-01-01-ai-repair).
:::

## Why free rewriting is risky

| What was tested | Word errors before → after |
|---|---|
| [Llama 8B without training](https://arxiv.org/html/2405.15216), clean English speech | 2.2% → 16.7% |
| [The same study](https://arxiv.org/html/2405.15216): a 0.5B model trained to correct, which also uses the recognizer's sound scores | 2.2% → 1.6% |
| [Gemma 3 4B](https://alphacephei.com/nsh/2025/03/15/generative-error-correction.html), Russian, five variants as input | 15.9% → 16.7% |
| [A 7B model before translation](https://aclanthology.org/2026.amta-research.3.pdf), simulated speech impairment | 4.3% → 7.7% |
| [Correction without checking confidence](https://arxiv.org/html/2509.25048), impaired English speech | 10.8% → 20.0% |

- **Meaning can flip.** One model turned a misheard "they are all criminals" into ["there are no criminals"](https://arxiv.org/html/2405.15216).
- **Correct text breaks too.** Even the large cloud model Gemini 2.5 Flash, seeing text only, [damaged 18% of error-free synthetic Russian phrases and 4% of recorded ones](https://arxiv.org/html/2610.30385).
- **Numbers suffer.** A model trained on Hindi [fixed 7 English numbers and broke 17](https://aclanthology.org/2026.eacl-short.45.pdf).
- **Small models know little Greek.** In a [Greek knowledge test](https://arxiv.org/pdf/2602.05150) where guessing gives 30%, Qwen3 0.6B scores 36–41%.
- **It is slow.** From the [publisher's speeds](https://huggingface.co/litert-community/Qwen3.5-0.8B) we calculate 1.2–3.3 s to rewrite a 15-word clause. Our whole lag is 2–3 s.

Large cloud models do often help. They don't fit on a phone, so their results say nothing about ours.

## What developers report

- **Dictus, iPhone:** neither Apple's model nor Qwen3.5 2B could restore misheard words. The [report](https://github.com/getdictus/dictus-ios/blob/0dc82ba073153be15a1afa5ec4080ab15f0ad8ba/docs/research/141-polish-study.md) concludes that this is the recognizer's job. It is a small test of 20 recordings.
- **Hex, iPhone:** an English cleanup model lost the negation in Spanish: ["Te digo que no puedo ir" became "Te puedo ir"](https://github.com/anomalyco/hex/blob/b4d167802098db1c8cd91184900fb88ff6d7e1a0/ios/HEXShared/Formatting/SpokenCleanupRules.swift). The authors switched to simple rules.
- **OpenWhispr, VoiceInk, FluidVoice:** the model sometimes [answers the dictated question](https://github.com/OpenWhispr/openwhispr/issues/833) instead of tidying the text.
- **Hacker News:** people who are happy mostly dictate in English with large models and can reread the result. Our listener can't.

Reddit refused automatic access, so we did not read it. We found no open interpreter that repairs text before translating.

## Options compared

| Option | Evidence | Main risk | Our view |
|---|---|---|---|
| Second pass with full context | 10–27% fewer errors in three Google papers: [1](https://arxiv.org/abs/1908.10992), [2](https://arxiv.org/abs/2010.14606), [3](https://arxiv.org/abs/2011.10798) | A bad cut can lose words | First; TinyASR already has it |
| Hint with names and terms | In TinyASR, listed Russian words were found in [94% of cases instead of 81%](https://github.com/dkaraush/tinyasr/pull/83) | Repeats an earlier mistake | For names only. In Spanish it doesn't work until a fix is accepted |
| Vote among the recognizer's variants | Russian phone calls: [15.9% → 14.8%](https://alphacephei.com/nsh/2025/03/15/generative-error-correction.html), no AI | Needs several variants | Second; TinyASR must be patched to return them |
| A small language model chooses a variant | Greek medical dictation: [30.3% → 27.4%](https://arxiv.org/html/2509.23550) on a weak recognizer, 14.9% → 14.7% on a strong one | May pick a smoother wrong variant | Postponed with the AI layer; the first one to try if we return |
| Translator trained on recognition errors | [+2 to +6 BLEU points](https://arxiv.org/pdf/2103.13610) on noisy text, no extra time at run time | Wrong main words stay wrong | Later; needs training |
| Small model trained to correct | Helps in English and Hindi | Needs hundreds of thousands of examples per language | Postponed with the AI layer |
| Ready small model rewrites text | Mostly worse | Smooth but false phrases | Not now |
| The same, in English on the way to another language | No studies found | The sound of the original word is already lost | Not now |

## What we do

1. **Measure without repair.** Find out who is at fault: the recognizer or the translator. Count how often the right word is already among the variants. If it almost never is, choosing will not help.
2. **Turn on the second pass** and compare recognizers. A better recognizer beats repair after a bad one.
3. **Vote** among the recognizer's variants.
4. **Show doubt.** Use word scores and hedge first of all on numbers, negations and names.

Every step runs on the same recordings with the step on and off. We count phrases fixed, correct phrases broken, changed numbers and negations, and added time. The owner agrees the threshold after the first run. Until a step proves useful, it stays off.

### How to notice doubt

- **Word scores.** An open [pull request](https://github.com/dkaraush/tinyasr/pull/24) adds them to TinyASR. On clean English it flags 14% of words and catches 54% of the errors. A hedge on every flagged word would be tiresome, so the score alone is not enough.
- **Fast result against full pass.** Words that differ may be doubtful. We found no published figures.
- **A language model looking for odd words.** An untrained one is [right in only 27–36% of its flags](https://arxiv.org/html/2203.07172), so mmBERT can't trigger a hedge alone.

None of them notices a word that the recognizer dropped completely. A lost "not" needs its own test.

::: info What we changed in the plan
The AI layer is postponed. Also, before this research the first step was to recognize a piece again with the last phrases as a hint. TinyASR's [code](https://github.com/dkaraush/tinyasr/blob/main/src/context.rs) shows that the hint only makes rare words from that text more likely and doesn't understand meaning. So it stays for names, and the second pass takes first place.
:::
