# AI repair: all the numbers

Every important figure from our study of how to fix recognition errors, good and bad, so nobody has to collect them again. The conclusions are in [Can AI fix misheard words?](/dev/research/ai-repair) and [ADR 0009](/dev/adr/0009-no-ai-repair).

::: warning Not our measurements
AI research agents collected these on 2027-01-01, and every number belongs to its authors. We checked the figures marked ✓ against the original page. Open the source before relying on any other. Different tests can't be compared with each other.
:::

How to read the tables:

- **WER** (word error rate) is the share of wrong, missing and extra words. **CER** is the same for characters, **TER** for tokens with punctuation, **cWER** is the name a model card uses. Lower is better.
- **BLEU** and **COMET** score translation quality. Higher is better.
- **N-best** is the recognizer's list of variants; **1-best** is its top one.
- "Before → after" is in percent unless stated otherwise.

The full notes are in [`benchmarks/reports/2027-01-01-ai-repair`](https://github.com/robotoss/akovio/tree/main/benchmarks/reports/2027-01-01-ai-repair).

## Correcting with language models

### Without training (zero-shot)

| Source and model | Data | WER before → after |
|---|---|---|
| [Apple](https://arxiv.org/html/2405.15216), Llama 8B | Clean English | 2.2 → 16.7 ✓ |
| Same, Mistral 7B / Llama 70B | Same | 2.2 → 32.0 / 8.8 |
| [Child speech](https://arxiv.org/html/2505.16212), Llama 1B | Whisper small, two sets | 46.67 → 47.19; 22.33 → 22.20 |
| [ASR-EC](https://arxiv.org/html/2412.03075), three 6–7B models | Chinese (CER) | 12.42 → 24.13–33.05 |
| [Kazakh](https://www.mdpi.com/2078-2489/17/7/690), 9B / 7B | Fine-tuned Whisper | 12.17 → 17.72 / 19.40 |
| [West Frisian](https://arxiv.org/html/2605.19711), Qwen3 8B | Five variants | 13.5 → 14.4 |
| Same, GPT-5.1 (cloud) | Same | 13.5 → 10.1 |
| [GPT-4o-mini](https://arxiv.org/html/2507.16456) (cloud) | FLEURS, weakest Whisper | 14.81 → 12.25 |

### Trained for the task

| Source and model | Data | WER before → after |
|---|---|---|
| [Apple](https://arxiv.org/html/2405.15216), 0.5B | Clean / noisy English | 2.2/5.3 → 2.0/4.1; rescored 1.6/3.6 |
| Same model, unseen recognizer | Whisper base | 4.5/10.9 → 3.1/7.9 |
| Same method, 0.5B | Parakeet, 8 sets | 10.9 → 9.5; TED 3.9 → 3.9 |
| [mT5 580M](https://aclanthology.org/2025.mrl-main.11.pdf) | 10 low-resource languages | 45.02 → 40.45; Punjabi 32.68 → 43.08 |
| [HyPoradise](https://arxiv.org/html/2309.15701), T5 0.75B | English | ATIS 8.3 → 2.7; CORAAL 21.4 → 23.1 |
| [GenSEC](https://arxiv.org/html/2409.09785), T5 750M | English | 11.82 → 9.05; 7B: 8.33 |
| [Child speech](https://arxiv.org/html/2505.16212), Llama 1B | After a fine-tuned Whisper | 32.11 → 33.25 |
| [CoVoGER](https://aclanthology.org/2025.emnlp-main.320.pdf), Qwen 3B | 14 languages (TER) | 28.7 → 29.7; English 15.7 → 13.5 |
| Same, Qwen 7B | Same | 28.7 → 26.8 |
| [Hindi](https://aclanthology.org/2026.eacl-short.45.pdf), mT5 580M, about 1M pairs | Real recognizer output | 18.02 → 16.17 |
| [RobustGER](https://arxiv.org/html/2401.10446), Llama 7B | Noisy English | 12.8 → 5.9 |

- In the Hindi study, a tuned 10B model (21.49 at best) and GPT-4o-mini (20.89) were worse than doing nothing on the better recognizer.
- Training on 63.5k Hindi pairs gave 18.02 → 17.50 on one recognizer and 28.60 → 32.92 on another.
- Data sizes: [Apple](https://arxiv.org/html/2405.15216v2) used 40M synthesized sentences plus real errors. [FastCorrect](https://ar5iv.labs.arxiv.org/html/2105.03842) with artificial noise only made Chinese worse: 4.83 → 5.19.

### Harm to correct text

| What happened | Figure or example |
|---|---|
| [Gemini 2.5 Flash](https://arxiv.org/html/2610.30385), text only, Russian | Broke 18.1% ✓ of correct synthetic phrases, 4.0% ✓ of audiobook ones |
| Same, English medical; with audio | 13.8%; with audio 2.6–6.9% |
| [Apple](https://arxiv.org/html/2405.15216): meaning reversed | "they are all criminals" came out as "there are no criminals" ✓ |
| Same: words invented | Zero-shot 3.1–11.5% of words, trained model 0% |
| [Gemini](https://arxiv.org/html/2610.30385): medicine swapped | "oxyconosol" became "oxycontin" |
| [Kazakh](https://www.mdpi.com/2078-2489/17/7/690) | "is this true?" became "is this black?" |
| [Hindi mT5](https://aclanthology.org/2026.eacl-short.45.pdf), English numbers | 7 fixed, 17 broken |
| Same, English words | 637 fixed, 283 broken |

The Russian results still improved on average, by 0.69 and 0.48 points, so an average hides broken phrases. The opposite happens too: GPT-4 [raised learner English WER from 24.6 to 33.1](https://arxiv.org/html/2307.09744) while semantic similarity rose from 92.9 to 94.5.

### When it starts to hurt

| Source | Still helps | Hurts |
|---|---|---|
| [GPT-4o-mini](https://arxiv.org/html/2507.16456), LibriSpeech | 8.72 → 8.40 | 2.76 → 4.33 |
| [GPT-3.5](https://arxiv.org/html/2407.21414), tuned prompt | 4.12 → 3.50 | 3.11 → 3.34 |
| [MiniMax-M3](https://arxiv.org/html/2607.26410), 428B | 7.9 → 6.3 | 4.9 → 5.8 |
| [GPT-4](https://arxiv.org/html/2409.09554) | 7.37 → 6.67 | 3.89 → 4.60 |

Zero-shot 6–9B open models hurt even at 8–13% WER. Task-trained ones sometimes helped at 2–4%.

### Free rewriting or choosing from the list

A [T5 model](https://arxiv.org/abs/2409.09554) with ten variants:

| Test | None | Free | From the list |
|---|---|---|---|
| Training domain, LibriSpeech noisy | 7.37 ✓ | 6.39 ✓ | 6.69 ✓ |
| TED talks | 3.89 ✓ | 4.56 ✓ | 3.64 ✓ |
| Artie set | 9.03 ✓ | 9.16 ✓ | 8.14 ✓ |
| Unseen recognizer, clean | 2.79 ✓ | 3.86 ✓ | 2.62 ✓ |
| Unseen recognizer, noisy | 6.90 ✓ | 7.72 ✓ | 6.65 ✓ |

Strong models can do better when free: GPT-4 on weak TED output went 13.53 → 9.09 free and 11.91 limited.

### Russian, Spanish, Greek

| Language and source | Setup | Before → after |
|---|---|---|
| Russian, [Interspeech 2024](https://www.isca-archive.org/interspeech_2024/li24h_interspeech.pdf) | Qwen 7B, weak MMS recognizer (CER) | 11.86 → 8.10 |
| Same | Whisper large-v3 | 3.38 → 3.58 |
| Spanish, same | MMS / Whisper large-v3 | 7.51 → 4.08; 3.23 → 2.48 |
| Russian, [Gemini](https://arxiv.org/html/2610.30385) | Synthetic / audiobooks, our subtraction | 3.95 → 3.26; 7.29 → 6.81 |
| Russian, same paper, Voxtral 24B | Same two | 5.17 → 6.72; 8.02 → 8.46 |
| Russian phone calls, [Alpha Cephei](https://alphacephei.com/nsh/2025/03/15/generative-error-correction.html) | Gemma 9B / Gemma 4B, five variants | 15.9 → 16.0 ✓ / 16.7 ✓ |
| Spanish, [G-SPIN](https://aclanthology.org/2026.acl-industry.151/) | Very noisy, LLM chooses | 47 → 34 |
| Greek medical, [GPT-2 reranker](https://arxiv.org/html/2509.23550) | Whisper small / medium | 30.31 → 27.38 ✓; 19.45 → 18.23 ✓ |
| Same | Whisper large-v2 | 14.90 → 14.69 ✓; CER 8.45 → 8.66 |
| Greek/English, [Sophea](https://arxiv.org/html/2609.13498) (preprint or vendor) | Character corrector, with and without audio | Worse at every checkpoint; no figures |

The Interspeech test has 300 sentences per language, and its gains may include punctuation.

### How well small models know Greek

[GreekMMLU](https://arxiv.org/pdf/2602.05150) is a multiple-choice knowledge test, not a test of fixing speech. Guessing gives 30.4%.

| Model | No examples, % | Five examples, % |
|---|---|---|
| Qwen3-0.6B | 35.7 | 41.0 |
| Qwen3-1.7B | 48.9 | 58.0 |
| Gemma-3-1B-it | 45.0 | 45.7 |
| Gemma-3-4B-it | 62.2 | 64.8 |
| EuroLLM-1.7B-Instruct | 29.7 | 32.4 |
| GPT-5.2 (cloud) | 87.8 | 89.2 |

## Repair without rewriting

### Second pass over the same audio

| Source | Before → after |
|---|---|
| [Two-Pass](https://arxiv.org/abs/1908.10992), short / long speech | 6.9 → 5.7; 4.5 → 3.5; adds 171.6 ms |
| [Cascaded encoders](https://arxiv.org/abs/2010.14606), 2.9 s of later audio | Voice search 5.9 → 4.7 |
| [On-device follow-up](https://arxiv.org/abs/2011.10798) | 6.0 → 5.4 |

TinyASR already [re-decodes with full context](https://github.com/dkaraush/tinyasr/blob/main/src/session.rs). The size of its gain isn't published.

### Word hints

TinyASR's hint only [boosts rare words](https://github.com/dkaraush/tinyasr/blob/main/src/context.rs). Results from the unmerged [pull request 83](https://github.com/dkaraush/tinyasr/pull/83):

| Set | Listed words found: none / now / fix | WER: now / fix |
|---|---|---|
| Spanish | 63.0 / 63.1 / 82.8 ✓ | 5.52 / 4.61 ✓ |
| Russian | 80.8 / 93.6 / 94.7 ✓ | 4.70 / 4.51 ✓ |
| English noisy | 67.6 / 82.2 / 84.1 ✓ | 7.30 / 7.08 ✓ |
| English clean | 78.7 / 89.1 / 90.7 ✓ | 3.92 / 3.71 ✓ |

- Lists always held the right words. At most 5 ✓ false insertions per set at the default score; a higher score gave 20 ✓ in Italian instead of 0 ✓. Greek wasn't tested.
- On synthetic Turkish audio, an [unspoken surname was inserted](https://github.com/dkaraush/tinyasr/issues/63) in 36 of 60 clips, 24 with a fix.
- In [one benchmark](https://arxiv.org/abs/2612.12661), a boost during search was the only method that improved both all words and listed words everywhere. Putting keywords in Whisper's prompt took a long-call set from 15.19 to 21.67 WER.
- Passing previous text to Whisper large-v3 on long audio [added over 190 points of WER](https://arxiv.org/abs/2603.06193).

### Voting and choosing among variants

| Method | Result |
|---|---|
| [Voting, no AI](https://alphacephei.com/nsh/2025/03/15/generative-error-correction.html), Russian calls | 15.9 → 14.8 ✓; cloud Gemini 14.6 ✓ |
| [Small BERT rescorer](https://arxiv.org/abs/2202.01094), 5M / 17M | 3.1% / 3.5% better than a small LSTM rescorer; 7.6–11 / 17.5–26.3 ms on a CPU |
| [BERT off the shelf](https://arxiv.org/abs/1910.14659), 100 variants | 7.26 → 5.41; best possible 2.81 |
| [Most typical of several decodes](https://arxiv.org/abs/2510.19471) | Whisper small 6.7 → 5.4; AMI meetings 38.0 → 56.8 |
| [Two Irish recognizers](https://aclanthology.org/2024.lrec-main.547/) | Best single 25.81, combined 22.94–25.60; harder set 35.69, combined 31.01–38.95 |

TinyASR [returns only its best hypothesis](https://github.com/dkaraush/tinyasr/blob/main/src/model.rs), so the library needs a change first.

### Word confidence

[Pull request 24](https://github.com/dkaraush/tinyasr/pull/24), unmerged, 600 English phrases:

| Measure | Clean | Noisy |
|---|---|---|
| WER | 5.06 ✓ | 19.69 ✓ |
| AUROC (0.5 is chance, 1 is perfect) | 0.84 ✓ | 0.84 ✓ |
| Words flagged / errors caught | 14 / 54% ✓ | 31 / 76% ✓ |

Our calculation, not a measurement: at most about 20% of flags are real errors on clean speech and 48% in noise. If words are independent, about 78% of clean 10-word clauses get a flag.

A [study of nine recognizers](https://arxiv.org/abs/2503.15124) found precision 0.41–0.55 and recall 0.36–0.64. For 36 people correcting text, highlighting doubtful words made no significant difference. Confidence [can't flag a dropped word](https://arxiv.org/abs/2605.25404); a separate detector caught 44.67% of them.

### Error detectors

Precision is the share of flags that are right; recall is the share of errors caught. From [RED-ACE](https://arxiv.org/abs/2203.07172), precision / recall:

| Detector | Clean | Noisy |
|---|---|---|
| BERT, untrained | 26.5 / 58.0 ✓ | 35.9 / 72.7 ✓ |
| Recognizer confidence | 42.5 / 52.1 ✓ | 45.6 / 63.5 ✓ |
| BERT trained on real errors | 77.6 / 58.5 ✓ | 77.1 / 58.0 ✓ |
| Trained BERT plus confidence | 81.9 / 61.1 ✓ | 79.9 / 64.1 ✓ |

## Repair in the translation chain

Recognition errors cost translation: at 11% WER an older English→Italian system [lost 26% of its BLEU](https://arxiv.org/pdf/1910.10238v1.pdf). In an [English→Spanish chain](https://ar5iv.labs.arxiv.org/html/2109.07439), 40.6% of person names and 80.0% of numbers came out right.

| Where | Result |
|---|---|
| Before: [trained 7B](https://arxiv.org/html/2406.16777v1) | COMET 77.87 → 78.32 and 75.67 → 77.59; skipped on very noisy audio |
| Before: [untrained 7B](https://aclanthology.org/2026.amta-research.3.pdf), simulated errors, Spanish | WER 4.27 → 7.74, yet BLEU 47.43 → 48.07 |
| Same, real impaired speech (WER 113%) | XCOMET 0.7677 → 0.7645 |
| During: translator [trained on recognizer output](https://arxiv.org/pdf/1910.10238v1.pdf) | Noisy BLEU 25.9 → 28.2; clean 34.9 → 35.0 |
| During: [simulated recognition noise](https://arxiv.org/pdf/2103.13610) | +1.8 to +6.3 BLEU; clean loses at most 0.9 |
| During: [several variants](https://arxiv.org/pdf/2502.00377) into the translator | BLEU 36.8 → 37.8 |
| After: [trained 13B editor](https://arxiv.org/html/2505.13036v1) | COMET 83.07 → 83.31 |
| After: [trained 0.5B editor](https://aclanthology.org/2026.amta-research.5.pdf), written text | Better in 5 of 8 language pairs, worse in 3 |
| After: [untrained GPT-3.5](https://arxiv.org/html/2501.15090v1) | BLEU 29.40 → 27.00 |

- **Through English:** no study of repair in the middle step was found. On noisy Bhojpuri→Hindi, direct translation [beat the English route](https://aclanthology.org/2026.iwslt-1.6.pdf), 25.59 against 21.62 BLEU; these languages are close relatives.
- **Context helps a little:** three neighboring sentences [added 0.29–0.64 BLEU](https://arxiv.org/html/2501.15090v1), possibly including later ones.
- **Context helps big models:** short background notes [added 2.8–5.6 BLEU](https://arxiv.org/html/2406.13476v1) to a 70B model; 8B showed no consistent gain.
- **Context can derail:** with it, Llama 8B [rewrote or drifted off in about half of cases](https://arxiv.org/pdf/2601.19410), against 1–3% without.

## What developers report

| Report | Finding |
|---|---|
| [Dictus](https://github.com/getdictus/dictus-ios/blob/0dc82ba073153be15a1afa5ec4080ab15f0ad8ba/docs/research/141-polish-study.md), iPhone app (small test: 20 recordings, run on a Mac) | Neither Apple's model nor Qwen3.5 2B restored misheard words ✓ |
| Same, without one bad clip: words added / dropped | Apple 24 / 36 ✓, Qwen 3 / 10 ✓, rules 0 / 3 ✓ |
| Same, real phone use | Apple's model took 12 s for 391 characters ✓ |
| [Hex](https://github.com/anomalyco/hex/blob/b4d167802098db1c8cd91184900fb88ff6d7e1a0/ios/HEXShared/Formatting/SpokenCleanupRules.swift), Spanish | "Te digo que no puedo ir" became "Te puedo ir" ✓ |
| [OpenWhispr](https://github.com/OpenWhispr/openwhispr/issues/833) | A 4B model answered a dictated question |
| [HyperWhisper](https://github.com/ray-amjad/hyperwhisper-app/issues/3177), one user | A 120B model silently dropped sentences in 4 of 668 dictations |
| [Myna](https://github.com/dhruvsaxena1998/myna/issues/518), one recording | Cutting audio at pauses: WER 5.6 → 1.9 |

Happy Hacker News users mostly dictate in English, often with large or cloud models. Reddit couldn't be read. No open-source interpreter with correction before translation was found.

## Ready-made correctors

Figures are the makers' claims.

| Model | Size, license | Language and job | Claim |
|---|---|---|---|
| [Polish medical](https://huggingface.co/medalion-tech/pl-med-asr-postprocessor) | 535 MB, Apache-2.0 | Polish, misheard words | cWER 12.33 → 9.40; general speech no gain |
| [SAGE dictation](https://huggingface.co/davnozdubv/sage-ru-dictation-onnx) | ~196 MB, MIT; dictionary CC BY-SA | Russian, light repair | Small test: 4 words damaged in 200 dictations |
| [SAGE 95M](https://huggingface.co/ai-forever/sage-fredt5-distilled-95m) | 95.6M parameters, MIT ([122 MB build](https://huggingface.co/krut42/voice-sage95m-int8)) | Russian, typos | No test on speech |
| [ruT5](https://huggingface.co/Den4ikAI/rut5_base_asr_error_correction) | Size not reported, MIT | Russian, recognizer errors | No results |
| [Zeg add-on](https://huggingface.co/MirilAI/Zeg-Smart-Mode-S1-mini-LoRA) | 20 MB plus 462 MiB base; add-on license not reported | 25 incl. Greek, Russian, Spanish; cleanup | 637 of 1,584 edits matched |
| [VoiceInk Refine](https://huggingface.co/beingpax/VoiceInk-Refine-Mini) | 0.42 GB, Apache-2.0 | incl. Spanish; cleanup | No scores; errors on numbers and negation |
| [ONIVO v2](https://huggingface.co/minomonchan/ONIVO-speech-correction-v2-GGUF) | 529 MB, Apache-2.0 | 8 incl. Spanish; cleanup | Small test 54/64; may delete words |
| [Google Proofread](https://developers.google.com/edge/mediapipe/solutions/text/text_proofreader) | 200M parameters, Gemma terms | Languages not stated | Not tested on speech |

No Greek model for misheard words and no small Spanish one were found. The searches were short.

Gboard's [grammar corrector](https://research.google/blog/grammar-correction-as-you-type-on-pixel-6/) is 20 MB and takes under 22 ms for 60 characters, English only; it suggests changes rather than applying them.

## Phone speed and memory

Tokens per second; vendor or publisher figures except the last row.

| Phone and model | Reading / writing | Memory |
|---|---|---|
| iPhone 17 Pro GPU, [Qwen3.5 0.8B](https://huggingface.co/litert-community/Qwen3.5-0.8B) | 387 / 41.4 ✓ | Peak 5.48 GB ✓ |
| Same phone, CPU | 170 / 14.6 ✓ | 1.21 GB ✓ |
| Pixel 9 GPU, same | 432 / 32.8 ✓ | 373 MB + 433 MB accelerator ✓ |
| Galaxy S25 Ultra GPU, same | 1,569 / 67.2 ✓ | 684 MB ✓ |
| Galaxy S24 Ultra CPU, [Gemma 1B](https://developers.google.com/edge/litert-lm/overview) | 177 / 33 | 1,005 MB file |
| iPhone 16 Pro GPU, [Qwen2.5 1.5B](https://arxiv.org/html/2603.23640v1), under load | Writing 37.6 → 22.6 | Not reported |

Our calculation for a 15-word clause with a 100-token prompt and 40 tokens out, not a measurement:

| Phone, Qwen3.5 0.8B | Read only | Read and rewrite |
|---|---|---|
| Pixel 9 GPU | ~0.2 s | ~1.5 s |
| iPhone 17 Pro GPU / CPU | ~0.3 / ~0.6 s | ~1.2 / ~3.3 s |

These are optimistic: they ignore heat and the other models running.

## What nobody has published

- A tuned 0.5–4B chat model correcting Russian, Spanish or Greek recognizer output.
- Latency, memory and heat of a correction step on a phone, beside recognition, translation and voice.
- How often correction flips a negation or changes a number or name.
- Negation errors carried through translation.
- Correction of short streaming clauses.
- Any biasing result for Greek.
- How well disagreement between two passes or two recognizers spots errors.
- A comparison of repair before, during and after translation on the same data.

## Traps when reading these numbers

- **CoVoGER's averages don't match.** One validation average leaves Tamil out while the baseline includes it. Our recalculation with Tamil: 29.0 against 26.8, worse; without: 24.0 against 25.4, better.
- **WER may count punctuation.** TER does, and some large CER gains probably do.
- **WER and translation can move apart.** [Llama 8B raised WER](https://arxiv.org/html/2504.05122) from 14.71 to 19.16 while COMET rose from 78.73 to 79.29.
- **Models may know the test.** About [two-thirds of LibriSpeech test phrases](https://arxiv.org/html/2505.22251) appear in a common training corpus.
- **Vendor and preprint claims** weren't independently repeated. Several 2026 papers aren't confirmed as peer-reviewed.
- **Some figures come from page summaries or search excerpts.** The notes say which.
