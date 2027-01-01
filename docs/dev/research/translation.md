# Translation

S1 compares three translators: TinyTranslate, Firefox Translations and Hy-MT3 1.8B. Below is why we chose them, and which ways of repairing recognition errors are worth testing. Research date: **2027-01-01**. We have measured none of this ourselves.

## What we test in S1

| S1 role | Candidate | Why | Main risk |
|---|---|---|---|
| Primary | TinyTranslate | Smallest packs, direct translation with no pivot, Apache-2.0, ships in a Telegram Android beta | No published Greek quality |
| Baseline and fallback | Mozilla Firefox Translations (Bergamot) | Mature, MPL-2.0, published Greek↔English scores | EL↔RU goes through English; packs are larger |
| Quality reference on a workstation | Hy-MT3 1.8B | Direct, Apache-2.0, runs on a flagship GPU | 1.35 GB at 4 bits, over the [size limit](/dev/adr/0003-size-budget) |

Do not put a small language model into the base path. First measure the translator alone. Then test in a separate experiment whether the model helps repair errors when it runs only in case of doubt.

::: warning Greek is the open question
We found no published quality number for TinyTranslate on any pair with Greek, and no EL↔RU number for any small model. S1 has to produce its own.
:::

## TinyTranslate is the Telegram release

The Telegram Android beta changelog of [13.5.0 (7496)](https://t.me/TAndroidBeta/395), 29 December 2026, adds experimental local translation of messages, transcriptions and video captions "with tinytranslate models" (read through the [@betainfo](https://t.me/s/betainfo?q=TinyTranslate) repost and [press](https://the-geek.ru/news/telegram-oflajn-perevod-soobshhenij-tinytranslate)). It is a beta feature. We found no post by Telegram's founder or on the Telegram blog about it; his [29 December post](https://t.me/durov/585) is about the speech model TinyASR. Public Telegram source on `master` contains TinyASR but no TinyTranslate yet. We found no TinyTranslate repository in Telegram's Hugging Face organization.

| Fact | Value | Evidence |
|---|---|---|
| Repository | [dkaraush/tinytranslate](https://github.com/dkaraush/tinytranslate), created 2026-12-28, "In early development" | upstream |
| License | Apache-2.0 for code and model files (code was GPL-3.0 until 29 December) | upstream, commit history |
| Code | Rust, C header, no external dependencies in `Cargo.toml` | read |
| Languages | 82; each direction is source encoder, shared core, target decoder | upstream claim |
| Features | Streaming output, beam 1–8, gender and formality flags, placeholders for text that must not change | [header](https://github.com/dkaraush/tinytranslate/blob/main/include/tinytranslate.h) |
| Missing | No glossary, no confidence, no N-best in the C API | header |
| Mobile | Android beta in Telegram; iOS build **untested** | changelog |

Training used Hy-MT3 30B and Qwen3.8 27B among other sources. We did not audit the training data rights.

### Quality published by the author

COMET on FLORES-200 and WMT24++, higher is better, from the [benchmark file](https://github.com/dkaraush/tinytranslate/blob/main/benchmark.html). **Author-reported.**

| System | RU→EN FLORES | EN→RU FLORES | EN→RU WMT24++ |
|---|---|---|---|
| TinyTranslate | 86.5 | 89.6 | 84.5 |
| Bergamot | 85.8 | 87.8 | 80.0 |
| Hy-MT3 1.8B | 86.8 | 89.4 | 85.7 |
| TranslateGemma 4B | 86.6 | 90.1 | 86.4 |
| Google ML Kit | 80.3 | 73.9 | 61.1 |

The FLORES sets are 200 sentences per direction. They say nothing about speech, slang or recognition errors.

## Alternatives

### Older but relevant models

File sizes come from the Hugging Face API. "Estimate" marks our arithmetic.

| Model | Size | Greek and Russian | License | Verdict |
|---|---|---|---|---|
| [Firefox Translations](https://github.com/mozilla/translations) | 21–47 MB per direction | Both, through English | MPL-2.0 | Baseline |
| [OPUS-MT big el-en](https://huggingface.co/Helsinki-NLP/opus-mt-tc-big-el-en) | 594 MB float; int8 export about 350 MB per direction | No direct EL↔RU found | Apache-2.0, CC-BY-4.0 | Too big per direction |
| [NLLB-200 600M](https://huggingface.co/facebook/nllb-200-distilled-600M) | 2.46 GB float | Yes | CC-BY-NC-4.0 | Too big; non-commercial packs are allowed, so a small quantized version may be tested |
| [MADLAD-400 3B](https://huggingface.co/google/madlad400-3b-mt) | 0.97 GB at 2 bits, 1.65 GB at 4 | Yes | Apache-2.0 | Too big |
| [TranslateGemma 4B](https://huggingface.co/google/translategemma-4b-it) | 8.6 GB float | Yes | Gemma terms | Too big |
| [SalamandraTA 2B](https://huggingface.co/BSC-LT/salamandraTA-2b-instruct) | 4.5 GB float; about 1.2 GB at 4 bits (estimate) | Yes | Apache-2.0 | Too big |
| [EuroLLM 1.7B](https://huggingface.co/utter-project/EuroLLM-1.7B-Instruct) | 3.3 GB float; about 1 GB at 4 bits (estimate) | Yes | Apache-2.0 | Too big |
| [Tiny Aya](https://huggingface.co/CohereLabs/tiny-aya-global) | 3.35 billion parameters | Yes | CC-BY-NC-4.0 | Too big |

At 8 bits every model above 1 billion parameters is over 1 GB, so no 8-bit column is useful for them.

### Releases from October 2026 to 1 January 2027

| Release | Date | What it is | Verdict and reason |
|---|---|---|---|
| TinyTranslate | 28–29 Dec | 82-language modular MT | Primary candidate |
| [Hy-MT3](https://huggingface.co/tencent/Hy-MT3-1.8B) 1.8B, 7B, 30B | 17 Nov | 102 languages; [paper](https://arxiv.org/abs/2611.27673) | 1.8B: Q4 1.35 GB, Q8 1.91 GB. Reference only |
| [MArMoT 270M](https://huggingface.co/Helsinki-NLP/marmot-16B-270M) | 8 Dec | Modular, EL↔RU trained directly | No license stated, no quality found. Desktop test only |
| [Wren-Translate 270M, 340M](https://huggingface.co/blog/ELEJOAI/wren-translate-70-language-on-device-translation-b) | 2–16 Dec | 70 languages, compact int8 version 187–223 MB (vendor figure) | Gated access, redistribution unclear; worth a test if Greek is confirmed |
| [VoxNexus-MT 0.6B](https://huggingface.co/voxnexusai/VoxNexus-MT-0.6B) | 25 Nov | 32 languages | Rejected: no Greek, custom license, gated |
| [PLaMo 3 Translate 0.8B](https://huggingface.co/pfnet/plamo-3-translate-0.8b-GGUF) | 27 Oct | 53 languages, context and glossary | Rejected: no Greek, community license |
| [IRIS-Translate 1.0](https://huggingface.co/track9/IRIS-Translate-1.0) | 16 Dec | English↔Persian only | Rejected: wrong languages |
| [LFM3 1.7B](https://huggingface.co/LiquidAI/LFM3-1.7B) | 23 Oct | General small model | Rejected: no Greek, LFM license |

Also seen: a 60M model for a single pair, English↔Brazilian Portuguese (29 December), and new Qwen text models, but only from 27B up. We may have missed something.

A note on MArMoT. Components for EL, RU and EN add up to about 1.46 GB in float32, so about 365 MB at 8 bits or 180 MB at 4 bits (**estimate**, quality after quantization unknown). We cannot use it until a license is published.

## EL→RU: direct or through English

| Question | Direct (TinyTranslate, Hy-MT3) | Pivot (Bergamot) |
|---|---|---|
| Translation passes | One | Two |
| Delay | One decode | About two decodes (**estimate**); the second waits for stable English |
| Errors | One chance to lose a number or a "not" | Errors add up; English also drops grammatical gender and "ты/вы" |
| Published EL→RU quality | None | None |

A "direct" model with a shared core may still behave like a hidden pivot. We found no study that compares Greek→Russian directly and through English; older studies on other pairs point both ways, depending on data and pivot language. Bergamot's own FLORES COMET22 is 0.855 for EL→EN and 0.875 for EN→RU ([Mozilla registry](https://storage.googleapis.com/moz-fx-translations-data--303e-prod-translations-data/db/models.json)); these two numbers do **not** give the quality of the chain. S1 compares both routes on the same EL sentences.

## How much space translation takes

Translation only, in MB (10^6 bytes), once installed. TinyTranslate packs are stored gzipped; the installed sizes come from the gzip length field of the files.

| Option | EL→RU only | EL, RU, EN all directions | Eight languages | Download |
|---|---|---|---|---|
| TinyTranslate | 53 | 91 | 194 | 79 (three), 168 (eight) |
| Firefox Translations | 58 | 115 | 484 | 73 (three), 322 (eight) |
| MArMoT, 4 bits (estimate) | — | about 180 | about 440 | unknown |
| Hy-MT3 1.8B Q4 | 1348 | 1348 | 1348 | 1348 |

The totals with app, recognition and voice are in [ADR 0003](/dev/adr/0003-size-budget). For the Greek and Russian pair TinyTranslate takes about 70 MB in both directions.

## Small language models on phones

| Model | File | License | Speed reported | Note |
|---|---|---|---|---|
| [Gemma 3 270M](https://huggingface.co/unsloth/gemma-3-270m-it-GGUF) | 253 MB Q4_K_M, 180 MB 2-bit | Gemma terms | [0.75% battery for 25 chats](https://developers.googleblog.com/en/introducing-gemma-3-270m/), Pixel 9 Pro | Probably weak at repairing Greek (our guess) |
| [Qwen3 0.6B](https://huggingface.co/litert-community/Qwen3-0.6B) | 344 MB, 4-bit LiteRT | Apache-2.0 | Decode 81 tok/s Galaxy S26 GPU, 43 Pixel 8a | Peak memory 1.5–2.1 GB in those tests |
| [Qwen3.5 0.8B](https://huggingface.co/unsloth/Qwen3.5-0.8B-GGUF) | 533 MB Q4_K_M, 338 MB 2-bit | Apache-2.0 | none found | Over the limit at Q4_K_M |
| [Hy-MT3 1.8B](https://huggingface.co/litert-community/Hy-MT3-1.8B) | 1.83 GB int8 LiteRT | Apache-2.0 | Galaxy S26 GPU: 26 tok/s, first token 1.3–1.5 s on a 1024-token prompt | Free memory fell by 3.3 GiB; slows down when hot |

Speeds are **upstream claims** from different tests and are not comparable with each other. We found no trustworthy battery figure for a recent iPhone.

- The limit applies to one language pair, which leaves about 500 MB: one 0.6B model at 4 bits fits on disk.
- Memory, not disk, is likely the first limit: recognition, voice and translation run at the same time.
- A fixed instruction and glossary can be processed once and reused: [LiteRT-LM session cloning](https://developers.googleblog.com/en/on-device-genai-in-chrome-chromebook-plus-and-pixel-watch-with-litert-lm/) copies the cached state instead of recomputing it (2025 post; check the current API).
- Rewriting one spoken sentence of 40–80 tokens would add about 0.5–2 s at 43–81 tok/s (**estimate**).

## Repairing recognition errors

| Method | Evidence | Use |
|---|---|---|
| Plain LLM rewrite | In one [study](https://arxiv.org/html/2505.24347v3) a plain prompt raised Chinese character error rate from 5.06% to 53.10% (large model) | Never |
| LLM correction in several steps with checks | Same study: 383 sentences fixed, 98 correct ones damaged | Only when ASR itself signals doubt |
| N-best correction | [N-best T5](https://arxiv.org/abs/2303.00456) reports gains up to 12% WER with a fine-tuned model | Needs N-best from ASR |
| Translator trained on ASR noise | [Inverted Projection](https://aclanthology.org/2021.iwslt-1.28/) | Best delay, needs training |
| Speech translation without text | A [pocket model](https://aclanthology.org/2026.iwslt-1.22/) of about 1B exists, not for EL or RU | Watch only; the source text is lost |

For error detection, a [study of models under 2B](https://arxiv.org/abs/2511.09748) (English→German) found that those below 0.6B miss more entity and number errors. We found no measurement of how often a small phone model invents numbers or drops negations when repairing Greek or Russian.

## Numbers, negation, context and slang

- **Numbers:** find them with code, replace them with placeholders such as `<e0>`, translate, then restore. TinyTranslate offers such tokens. Russian agreement after a number may suffer; test it.
- **Negation:** count negation markers before and after; on a mismatch, add a hedge. This is our proposal, untested.
- **Glossary:** Hy-MT3 has a terminology prompt in its model card. TinyTranslate has no glossary; only masking with placeholders.
- **Context:** none of the small direct translators we shortlisted for the phone takes previous sentences. Gender and formality flags are the only context TinyTranslate accepts.
- **Cypriot Greek:** [GRDD+](https://arxiv.org/html/2511.03772v3) has dialect text and human naturalness ratings for generated Cypriot, but no translation evaluation; it states no data license. We found no translation benchmark for Cypriot.

## Which signals should trigger a hedge

The hedge rule is in [ADR 0002](/dev/adr/0002-hedged-output). No signal below is calibrated.

| Signal | Where | Status |
|---|---|---|
| ASR confidence and competing hypotheses | Recognizer | To be checked in recognition research |
| Number and negation mismatch | Our code | Proposal |
| Quality scores per token | Bergamot [response options](https://github.com/mozilla/translations/blob/main/inference/src/translator/response_options.h) | Exists in code, not calibrated |
| Token probabilities | TinyTranslate | Not in the C API; needs a patch |
| Greedy and beam outputs disagree | Any translator | Costs a second decode |

A missing signal means "unknown", never "certain".

## What we do not know and how we will test it

| Unknown | Next experiment |
|---|---|
| Greek quality of TinyTranslate | EL↔RU and EL↔EN on FLORES-200 and our speech set, against Bergamot and Hy-MT3 |
| iOS build, speed, memory | Build the Rust library for iPhone; measure first word, full sentence, peak RAM, heat |
| Pivot or direct | Same EL sentences through both routes; count number and negation errors |
| Recognition noise | Gold transcript against real ASR output |
| Cypriot | Small set checked by a native speaker |
| MArMoT license | Ask the authors or wait |
| Whether repair helps | Qwen3 0.6B, run only in case of doubt; report fixes and damage separately |

## Sources

All checked 2027-01-01; links are next to the claims above. Model sizes: Hugging Face API file listings and the Mozilla [model settings records](https://firefox.settings.services.mozilla.com/v1/buckets/main/collections/translations-models-v2/records). Release dates of models are Hugging Face repository creation dates unless stated.
