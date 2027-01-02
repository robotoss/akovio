# Small trained correctors for a phone, and training one for Greek, Russian and Spanish

Sources opened 2027-01-01. Nothing was run or downloaded. All numbers belong to the cited authors. "Not reported" means I looked in the source and it was absent. WER = word error rate, CER = character error rate, lower is better. A "vendor" number comes from the maker or publisher of the model or runtime.

## 1. Compact correctors: size, latency, gain, and how they avoid damage

### Takeaway
Small purpose-trained correctors do work, and they beat prompted general LLMs. The evidence is in English, Chinese and Hindi. Gains are large when the recognizer is weak and often close to zero when it is already good. Without explicit restraint, correctors damage correct text.

### Cited Findings

**Apple: compact seq2seq correctors (ECLM), English only**
- Sizes 69M, 155M and 484M parameters. LibriSpeech test-clean/other WER goes from 2.2/5.3 to 2.0/4.1 with plain decoding, and to 1.6/3.6 with "correction-first" decoding, which generates correction candidates and rescores them with the recognizer's own score — [Apple, arXiv 2405.15216v2](https://arxiv.org/html/2405.15216v2)
- On Parakeet-TDT-v2 the average over 8 sets goes from 10.9 to 9.5. Nearly all of that is hard conversational speech: CHiME-6 34.0→25.8, CallHome 15.5→13.5. There is almost no change where the recognizer is good: Common Voice 10.1→10.0, VoxPopuli 6.5→6.4, TED 3.9→3.9 — [same](https://arxiv.org/html/2405.15216v2)
- Off-the-shelf LLMs made LibriSpeech worse: the best, Llama-70B, gave 8.8/13.0 against a 2.2/5.3 baseline. Invented-word rate was 4.6-11.5% for zero-shot LLMs and 0% for the ECLM. A fully fine-tuned Mistral-7B reached 2.0/4.8 — [same](https://arxiv.org/html/2405.15216v2)
- Latency was 44 ms plain and 457 ms correction-first, **on an H100 server GPU**. Phone latency is not reported, and the paper mentions no release of weights — [same](https://arxiv.org/html/2405.15216v2)

**FastCorrect and SoftCorrect: non-autoregressive, Chinese only**
- FastCorrect has 6 encoder and 6 decoder layers, hidden size 512; total parameters not reported. AISHELL-1 error 4.83→4.16 (an autoregressive corrector reached 4.08). Internal set 11.17→10.27. It takes 21 ms on GPU, 41 ms on 4 CPU cores and 82 ms on one Xeon core, against 531 ms on one core for the autoregressive model — [FastCorrect](https://ar5iv.labs.arxiv.org/html/2105.03842)
- SoftCorrect finds suspect tokens first and edits only those. AISHELL-1 CER 4.83→3.57, Aidatatang 4.47→4.05. On Aidatatang, FastCorrect gave no gain (4.47→4.47) and FastCorrect 2 made it worse (4.59) — [SoftCorrect](https://arxiv.org/html/2212.01039)
- SoftCorrect's detector has precision 84% and recall 50% on AISHELL-1, and 81% and 25% on Aidatatang. It takes 17 ms on GPU and 97 ms on CPU — [same](https://arxiv.org/html/2212.01039)

**T5, mT5 and ByT5 correctors**
- Hindi, trained on real recognizer output: mT5-base (580M) took a good recognizer from 18.02 to 16.17 WER with about 1M pairs, and ByT5-small (300M) to 17.46. On that recognizer a fine-tuned 10B LLM was worse than doing nothing (21.49 at best), and so was GPT-4o-mini with 5 examples (20.89). On the weaker recognizer (28.60) both helped a little (26.03 and 27.14), still less than mT5 (22.97) — [EACL 2026 short 45](https://aclanthology.org/2026.eacl-short.45.pdf)
- **Damage counts for the best mT5 in that paper:** English words, 637 fixed and 283 broken. Hindi numbers, 36 fixed and 24 broken. English numbers, 7 fixed and **17 broken**. ByT5: English numbers, 19 fixed and 22 broken — [same, Tables 5-6](https://aclanthology.org/2026.eacl-short.45.pdf)
- Latency there was 0.97 s for mT5-small, 1.84 s for mT5-base and 2.29 s for ByT5-small. The hardware for that table is not stated (training used A100 GPUs) — [same, Table 7](https://aclanthology.org/2026.eacl-short.45.pdf)
- Same method, other languages: Marathi 25.55→25.12 and Telugu 23.28→22.05 with mT5-base. ByT5-small made both **worse** (26.32 and 24.51) — [same, Table 8](https://aclanthology.org/2026.eacl-short.45.pdf)

**Fine-tuned LLMs**
- Across 14 languages (none of them Greek, Russian or Spanish), LoRA-tuned 7B-class models averaged 26.3-29.7 token error against 28.7 for the baseline. The authors state that going below 7B "noticeably degrades performance": Qwen2.5-3B averaged 29.7, worse than no correction. Several languages got worse even at 7B, for example Japanese 33.0→39.7 — [CoVoGER, EMNLP 2025](https://aclanthology.org/2025.emnlp-main.320.pdf)
- West Frisian, Qwen3-8B fine-tuned with LoRA: 13.5→13.4 and 21.1→20.9, so practically nothing — [arXiv 2605.19711](https://arxiv.org/html/2605.19711)

**Damage to correct text**
- Russian and English repair/damage study, October 2026. Given only text, Gemini 2.5 Flash broke 18.1% of already-correct synthetic Russian transcripts from GigaAM, 4.0% of Russian audiobook transcripts and 13.8% of English medical ones, although the prompt said to fix only recognition errors. Net WER still improved on both Russian sets (by 0.69 and 0.48 points) — [arXiv 2610.30385](https://arxiv.org/pdf/2610.30385)
- When the corrector also received the audio, those break rates fell to 2.6%, 3.0% and 6.9%. The effect did not replicate with the open model Voxtral 24B, whose text-only correction of recognizer output made all three sets worse — [same](https://arxiv.org/pdf/2610.30385)

**Ways of restraining a corrector that appear in the sources**
- Detect first, edit only flagged tokens, and train with about 5% of correct tokens marked as false errors — [SoftCorrect](https://arxiv.org/html/2212.01039)
- Rescore each correction with the recognizer's own score — [Apple ECLM](https://arxiv.org/html/2405.15216v2)
- Restrict output to the recognizer's own variants. On mismatched data, free output worsened one set from 13.10 to 22.88 WER, while restricted output improved it to 12.71 — [Ma et al., arXiv 2306.01208, Table 3](https://arxiv.org/pdf/2306.01208)
- Attach a small detector to the recognizer's internal features: about 10M parameters each, English only. At the same false-alarm rate, recall was 52% against 42% for a confidence threshold on distorted audio, and 58% against 24% on comprehension errors — [arXiv 2605.25404](https://arxiv.org/html/2605.25404)

### Inferences
- The gain depends on recognizer quality. A Greek recognizer with a high error rate leaves room; Russian GigaAM at a claimed ~6% leaves little.
- Numbers are where trained correctors are weakest (17 broken against 7 fixed). This supports the project rule of keeping numbers and negations away from any corrector.
- "Detect, then choose among the recognizer's variants" has the best safety evidence. It needs several variants or token scores from the recognizer.

### Gaps
- I found no GECToR-style tagging model evaluated on recognizer errors on a phone.
- I found no published phone latency for any recognition corrector.
- Parameter counts for FastCorrect and SoftCorrect are not reported.

## 2. Training data: how it is made, how much, and does it transfer

### Takeaway
The standard recipe is text → synthetic speech → the recognizer → (wrong, right) pairs, mixed with real recordings passed through the same recognizer. Published work uses from about 60 thousand pairs (weak or negative results) to 1 million (modest gains) to 40 million (Apple). Transfer to another recognizer is possible. Mismatched topic or speech style is the larger danger.

### Cited Findings

| Work | Data | Result |
|---|---|---|
| [Apple ECLM](https://arxiv.org/html/2405.15216v2) | 40M sentences (800M words) synthesized to ~137k hours, plus 10% real recognizer output from 960 h | Large gains, English |
| [FastCorrect](https://ar5iv.labs.arxiv.org/html/2105.03842) | 400M sentences with artificial noise, then real pairs from 178 h or 75k h | 4.83→4.16 and 11.17→10.27 |
| [Hindi mT5-base](https://aclanthology.org/2026.eacl-short.45.pdf) | 63.5k real pairs (65 h) | 18.02→17.50 on one recognizer, 28.60→**32.92** (worse) on the other |
| [Hindi mT5-base](https://aclanthology.org/2026.eacl-short.45.pdf) | 1.02M+ real pairs, several domains and two recognizers | 18.02→16.17 and 28.60→22.97 (best runs) |
| [DARAG, ACL Findings 2025](https://ar5iv.labs.arxiv.org/html/2410.13198) | As many synthetic utterances as real ones | In-domain 7.5-30.7% relative, out-of-domain 25.6-32.9% |

- Artificial noise alone is not enough. FastCorrect trained without real pairs made error **worse** (4.83→5.19 and 11.17→11.74). Trained without the 400M noisy sentences, it gave no gain on the small set (4.83→4.83) — [FastCorrect](https://ar5iv.labs.arxiv.org/html/2105.03842)
- Realistic variety of errors matters more than natural-sounding speech. The cleanest single-speaker synthesizer gave the worst corrector — [Apple ECLM](https://arxiv.org/html/2405.15216v2)
- Recognizers make too few errors on their own training data to teach a corrector — [DARAG](https://ar5iv.labs.arxiv.org/html/2410.13198)
- **Transfer that worked:** Apple's corrector, trained on one recognizer's errors, improved four others without retraining (QuartzNet 6.5/16.9→2.8/8.3; Whisper-small 3.3/7.6→2.7/6.1) — [Apple ECLM](https://arxiv.org/html/2405.15216v2). In Hindi, training on the other recognizer's output did as well or better (18.02→16.81) — [EACL 2026](https://aclanthology.org/2026.eacl-short.45.pdf)
- **Transfer that failed:** a T5 trained on Whisper output gave nothing on a different recognizer with free output (2.79→2.78 from one hypothesis; 3.86, worse, from ten). Restricted to the recognizer's variants it helped slightly (2.62) — [arXiv 2306.01208, Table 4](https://arxiv.org/pdf/2306.01208)
- **Domain mismatch:** the same T5 worsened TED talks from 3.89 to 4.78 and broadcast speech from 13.10 to 17.29 — [same, Table 3](https://arxiv.org/pdf/2306.01208)
- Training hardware: Hindi models, two A100 80GB GPUs for 4-48 hours per run — [EACL 2026](https://aclanthology.org/2026.eacl-short.45.pdf). Apple, eight A100s for 3-5 days per model, plus 12,800 GPU hours to synthesize the speech — [Apple ECLM](https://arxiv.org/html/2405.15216v2)
- Greek open speech is scarce. Common Voice 25.0 has 29,232 Greek clips, 33.71 h, of which 19.95 h are validated, CC0 — [Mozilla Data Collective](https://prod.datacollective.mozillafoundation.org/datasets/cmn2cx91x01dno10754vxfu3b) (read from the search excerpt)

### Inferences
- Validated Greek Common Voice is roughly 17 thousand clips (my proportion from the figures above). That is about a quarter of the Hindi set that already proved too small, so Greek would depend on synthetic speech plus recognition.
- A plausible first experiment, as my estimate and not a published recipe: one language, one recognizer, 0.5-1M synthetic pairs with several voices and added noise, 20-60k real pairs, and a 60-300M model. Model training would be GPU-days; synthesizing and recognizing the speech is likely the larger cost.
- Plan on retraining or at least retesting after every recognizer change. Transfer is possible but not dependable.
- The corrector must see unchanged, correct sentences in training at their natural share, or it will learn to always edit.
- Synthetic speech from a voice whose license forbids derived models would contaminate the training set. This needs a check per voice.

### Gaps
- No study gives a minimum pair count for Greek, Russian or Spanish.
- Streaming recognizers cut clauses early and make different errors. I found no training study on such partial clauses.
- Current Spanish and Russian Common Voice hours were not confirmed.

## 3. Spelling and grammar models for Greek, Russian and Spanish

### Takeaway
Russian has one good small, MIT-licensed option. Greek has only research prototypes. For Spanish I found no suitable small model. None has published results on recognition errors.

### Cited Findings
- **Russian:** SAGE FRED-T5 distilled, 95.6M parameters, MIT. Trained on Wikipedia and video transcripts with **artificial typos**. Spelling precision/recall: 83.5/74.8 on RUSpellRU, 77.2/69.9 on mixed domains, 65.1/64.8 on medical text, 57.8/48.5 on GitHub typos — [model card](https://huggingface.co/ai-forever/sage-fredt5-distilled-95m)
- Someone already packaged it for a phone voice-recorder app: int8 ONNX, about 122 MB, MIT. No speed, no WER before/after, and no damage figures are given — [krut42/voice-sage95m-int8](https://huggingface.co/krut42/voice-sage95m-int8)
- **Russian, recognition errors:** the Clarispeech paper reports 12%→10% WER from a tuned external language model with less than 50% more compute. The language, model and size were not confirmed from the excerpts I could read — [POMI journal](https://m.mathnet.ru/eng/znsl7639)
- **Russian telephone speech:** giving five recognizer variants to local 4-9B models did not help (15.9 baseline; gemma-2-9b 16.0, gemma-3-4b 16.7; four others unstable, 40-100+ where a number was given). Simple voting between variants, with **no language model**, gave 14.8, against 14.6 for cloud Gemini — [Alpha Cephei (Vosk), 2025](https://alphacephei.com/nsh/2025/03/15/generative-error-correction.html)
- **Greek:** an mT5 grammar model reached at most 22.76% F0.5 on a learner corpus — [LREC 2022](https://aclanthology.org/2022.lrec-1.532/) (read from the search excerpt). A 2025 study tuned mT5-base (580M) on only **50** Greek sentences and reached GLEU 0.42; the authors call this very low — [PETRA 2025](https://www.ceid.upatras.gr/webpages/koutsomi/pdf/petra2025.pdf)
- **Multilingual grammar data:** MultiGEC-2025 and OmniGEC cover Greek but not Russian or Spanish. Their published models are 8B and 12B — [OmniGEC](https://arxiv.org/html/2509.14504v1) (read from the search excerpt)
- **Google Proofread 200M** (MediaPipe) is a ready small proofreader for Android and iOS. Languages are **not stated**, and the license is the Gemma terms — [Google](https://developers.google.com/edge/mediapipe/solutions/text/text_proofreader)

### Inferences
- These models fix typing and grammar mistakes. A recognizer usually outputs correctly spelled but **wrong** words, which a spell checker sees as fine. Expect help with endings, word splits and punctuation, and little help with misheard words.
- They may also "fix" what the person really said, such as dialect or broken grammar, which conflicts with the project rule against retelling.
- SAGE 95M is the cheapest ready test for Russian: about 122 MB and no training.

### Gaps
- No small, openly licensed Spanish corrector was found. My Spanish search was short, so absence is not proven.
- Nobody reports SAGE or Google Proofread on recognizer output.

## 4. Small multilingual models: can they be trusted to edit Greek, Russian and Spanish?

### Takeaway
No published evidence says so, and for Greek the evidence points the other way: models under about 2B score close to guessing on a native Greek test. Spanish and Russian look better on understanding tests, but editing reliability is unmeasured.

### Cited Findings

**GreekMMLU** (multiple choice, native Greek; random guessing = 30.4%)

| Model | Zero-shot | Five-shot |
|---|---|---|
| Qwen3-0.6B | 35.7 | 41.0 |
| Gemma-3-1B-it | 45.0 | 45.7 |
| EuroLLM-1.7B-Instruct | 29.7 | 32.4 |
| Qwen3-1.7B | 48.9 | 58.0 |
| Gemma-3-4B-it | 62.2 | 64.8 |
| GPT-5.2 | 87.8 | 89.2 |

- Source: [GreekMMLU, ACL Findings 2026](https://arxiv.org/pdf/2602.05150), Tables 7-10. The authors state that models below about 2B "generally cannot solve these tasks".
- **Qwen3.5-0.8B** (Apache-2.0), vendor scores in thinking mode: MMMLU 44.3, INCLUDE 40.6, MMLU-ProX 34.6 over 29 languages, WMT24++ 27.2 over 55 languages. No per-language scores. The card says the intended uses are prototyping and task-specific fine-tuning, and that the 0.8B is more prone to endless thinking loops than its larger siblings — [model card](https://huggingface.co/Qwen/Qwen3.5-0.8B)
- **mmBERT-small** (140M, MIT — [model card](https://huggingface.co/jhu-clsp/mmBERT-small)): sentence-pair understanding (XNLI) is English 85.8, Spanish 79.9, Russian 75.6, **Greek not reported** in the table I read — [mmBERT paper](https://arxiv.org/html/2509.06888v1)
- **MiniLingua 1B** covers Greek and Spanish but not Russian. Only averages across languages are published; its MMLU is 0.245 against 0.311 for Gemma-3-1B-it — [arXiv 2512.13298](https://arxiv.org/html/2512.13298v1)
- **Gemma 3 270M:** the card lists quality scores with no Greek, Russian or Spanish breakdown, and its terms must be accepted before download — [LiteRT card](https://huggingface.co/litert-community/gemma-3-270m-it)

### Inferences
- Knowledge tests are not editing tests. A model could score low here and still fix endings. But near-guessing in Greek is a reason not to let such a model rewrite Greek without fine-tuning and a guard.
- A model that only chooses or flags (mmBERT) carries less risk than one that writes, because it cannot introduce new words.
- English is the strongest language for these models, so editing English text is the safer place for a general LLM. It cannot recover a sound already misheard in the source language.

### Gaps
- No published test measures sub-1B models repairing recognition errors in any of the three languages.
- I found no confirmed sub-1B 2026 release with published Greek scores.

## 5. Measured phone speed, memory and heat

### Takeaway
Reading a clause is fast, a few tenths of a second. Writing it out again costs about 1-3 seconds on a 0.8B model, which uses up most of the 2-3 second lag. Checking, choosing and short edits fit; full rewriting mostly does not.

### Cited Findings

Reading (prefill) and writing (decode) speeds in tokens per second. All but the last two rows are vendor or model-publisher figures.

| Phone | Model | Reading | Writing | Memory and notes |
|---|---|---|---|---|
| iPhone 17 Pro, GPU | [Qwen3.5-0.8B](https://huggingface.co/litert-community/Qwen3.5-0.8B) | 387 | 41.4 | Peak **5.48 GB**; first token 0.47 s; cold, 138-token prompt |
| iPhone 17 Pro, CPU | [same](https://huggingface.co/litert-community/Qwen3.5-0.8B) | 170 | 14.6 | 1.21 GB; first token 0.93 s |
| Pixel 9, GPU | [same, 487 MB file](https://huggingface.co/litert-community/Qwen3.5-0.8B) | 432 | 32.8 | 373 MB + 433 MB accelerator; start-up 5.4 s |
| Galaxy S25 Ultra, GPU | [same](https://huggingface.co/litert-community/Qwen3.5-0.8B) | 1,569 | 67.2 | 684 MB |
| Galaxy S24 Ultra, CPU | [Qwen2.5-0.5B](https://developers.google.com/edge/litert-lm/overview) | 251 | 30 | Not reported |
| Galaxy S24 Ultra, CPU | [Gemma3-1B](https://developers.google.com/edge/litert-lm/overview) | 177 | 33 | 1,005 MB file |
| Galaxy S25 Ultra, CPU | [FunctionGemma, 289 MB](https://developers.google.com/edge/litert-lm/overview) | 2,238 | 154 | Not reported |
| Pixel 10 Pro, CPU | [Google Proofread 200M](https://developers.google.com/edge/mediapipe/solutions/text/text_proofreader) | 1,280 | 170 | 200-350 MB; 100 words in 0.98 s |
| iPhone 14 Pro (A16) | [TinyLlama 1.1B Q4](https://hardware-corner.net/large-language-model-on-iphone) | 506 | 54 | **Weak source:** no conditions or origin given |
| iPhone 16 Pro, GPU | [Qwen2.5-1.5B](https://arxiv.org/html/2603.23640v1) | Not reported | 37.6 → 22.6 | Independent paper; falls 44% from peak when hot |

- **Reading once, no writing:** EmbeddingGemma 2 processes a text in 11.6 ms on GPU and 41.8 ms on CPU on iPhone 18 Pro, 27 ms on Galaxy S26 Ultra CPU (vendor; text length not stated) — [LiteRT-LM](https://developers.google.com/edge/litert-lm/overview)
- **Heat:** under continuous load an iPhone 16 Pro lost nearly half its speed after two rounds. On Galaxy S24 Ultra the system cut the GPU clock to 231 MHz and the run ended at round 6 — [arXiv 2603.23640](https://arxiv.org/html/2603.23640v1)
- Ten minutes of continuous generation on iPhone 17 Pro with Gemma 4 E2B: 57→35 tokens/s with LiteRT-LM, 46→25 with MLX — [apple-silicon-llm-bench](https://github.com/john-rocky/apple-silicon-llm-bench)
- **Battery:** Gemma 3 270M in int4 used 0.75% of a Pixel 9 Pro battery for 25 conversations (vendor) — [Google](https://developers.googleblog.com/en/introducing-gemma-3-270m/) (read from the search excerpt)

### Inferences

Estimate for one 15-word clause, **calculated, not measured**. Assumes a 100-token prompt (instruction, context and clause) and 40 tokens to write the clause again. Real Greek and Russian token counts must be measured with each tokenizer.

| Phone and model | Read only | Read and rewrite |
|---|---|---|
| Pixel 9, Qwen3.5-0.8B GPU | ~0.2 s | ~1.5 s |
| iPhone 17 Pro, same, GPU | ~0.3 s | ~1.2 s |
| iPhone 17 Pro, same, CPU | ~0.6 s | ~3.3 s |
| iPhone 14 Pro, 1.1B (weak source) | ~0.2 s | ~0.9 s |

- These are optimistic: short prompts rarely reach the listed reading speed, and recognition, translation and voice compete for the same chip. With a 44% heat loss, the rewrite column grows by roughly 1.8 times.
- Asking the model only for an edit or "no change" needs a few tokens, which keeps the time close to the "read only" column.
- On iPhone 17 Pro the GPU run peaked at 5.48 GB, which is unsafe beside other models. The slower CPU path used 1.21 GB.
- A 60-150M encoder or edit model would probably take tens of milliseconds per clause. This is inferred from FastCorrect's 82 ms on one server core and the embedding figures above.

### Gaps
- Nothing found for Galaxy Fold5 or its chip.
- Nothing reliable for iPhone 14 Pro, and no phone token speed for Gemma 3 270M. An independent iPhone test of Qwen3-0.6B is listed as pending — [results-iphone.md](https://raw.githubusercontent.com/john-rocky/apple-silicon-llm-bench/main/docs/results-iphone.md)
- No test runs a corrector beside recognition, translation and voice. Only the project's own measurement can answer this.

## 6. Products that ship on-device correction

### Takeaway
Google has published a 20 MB corrector trained for one job, and that is the closest public precedent for a phone. Newer products use large private models on top-end phones. No vendor publishes how often its correction damages correct text.

### Cited Findings
- **Gboard grammar correction, Pixel 6 (2021):** 20 MB, under 22 ms for 60 characters on the phone's CPU, English only. Transformer encoder with an LSTM decoder, shared weights, 8-bit. A large cloud model corrected hundreds of millions of web sentences, and the small model learned from those. Changes are shown as **suggestions**, not applied silently — [Google Research](https://research.google/blog/grammar-correction-as-you-type-on-pixel-6/)
- **Gboard Proofread (2024)** ran on a **server** — [ACL 2024 demo](https://arxiv.org/html/2406.04523)
- **Gboard Rambler**, voice input with clean-up, Pixel 10 and 11: Russian and Spanish are listed, **Greek is not**. Full features need the internet; offline keeps basic clean-up, punctuation and capitals — [Google Help](https://support.google.com/gboard/answer/17468539?hl=en)
- **Apple voice search:** the recognizer's phonetic output is searched for similar-sounding phrases, then a rescorer picks the best. Movie-title queries 4.79→4.58 and 5.80→5.37 WER, general queries unchanged at 5.92. It adds no significant asset size; latency is not reported; English only — [Apple, Interspeech 2025](https://arxiv.org/html/2506.06117v1)
- **Apple iOS 27 dictation:** Apple credits "higher-accuracy dictation" to AFM 3 Core Advanced, a sparse 20-billion-parameter on-device model — [Apple ML Research](https://machinelearning.apple.com/research/introducing-third-generation-of-apple-foundation-models) (read from the search excerpt). Press reports say it covers English on selected iPhones and was off by default in the beta; they disagree on the device list — [Mac Observer](https://www.macobserver.com/tips/round-ups/ios-27-dictation-spelling-punctuation-english-select-iphones/), [MacRumors](https://macrumors.com/2026/06/22/advanced-ai-dictation-not-enabled-by-default) (search excerpts)
- Apple Intelligence languages include Spanish but **neither Greek nor Russian** — [Apple Newsroom, June 2026](https://apple.com/newsroom/2026/06/apple-unveils-next-generation-of-apple-intelligence-siri-ai-and-more/)
- **Samsung Transcript Assist:** support pages describe transcription, summaries and translation. I found no description of error correction or of the model behind it — [Samsung](https://www.samsung.com/uk/support/mobile-devices/how-to-use-galaxy-ai-transcript-assist/) (search excerpt)

### Inferences
- Apple's voice search method is the best conceptual fit for "nothing is invented": it compares similar-sounding alternatives and does not retell. It needs phonetic output from the recognizer.
- Google's 20 MB model shows that size and speed are not the barrier. The barrier is training data and a test for damage.
- No platform feature covers Greek, so the project cannot borrow one.

### Gaps
- Nothing public found on how Pixel Recorder corrects transcripts.
- No vendor publishes error rates before and after correction for dictation.

## 7. Overall feasibility

### Takeaway
Training a small corrector is technically feasible and would fit in 100-300 MB. It is a real research project per language and per recognizer, with an uncertain and probably modest gain. It should not come before the cheaper steps.

### Cited Findings
- Voting between recognizer variants gave about the same gain as a cloud LLM on Russian telephone speech, with no model at all — [Alpha Cephei](https://alphacephei.com/nsh/2025/03/15/generative-error-correction.html)
- Models trained for the task beat larger general ones in both direct comparisons found — [Apple ECLM](https://arxiv.org/html/2405.15216v2), [EACL 2026 Hindi](https://aclanthology.org/2026.eacl-short.45.pdf)

### Inferences

| Option | Size | Fits the lag | Training | Main risk |
|---|---|---|---|---|
| Vote or rescore recognizer variants | ~0 MB | Likely | None | The recognizer must give variants |
| mmBERT flags or chooses | ~143 MB (project listing) | Likely | Light tuning | Greek quality unknown; finds only some errors |
| SAGE 95M, Russian only | ~122 MB | Unknown | None to try | Made for typos, not misheard words |
| Own 60-300M corrector | ~60-300 MB at 8 bits | Likely if it edits, tight if it rewrites | ~0.5-1M pairs per language | Breaks correct text; tied to recognizer and topic |
| General 0.6-0.8B LLM, no tuning | 400-490 MB | Tight | None | Near-guessing in Greek; over-corrects |

- **Order I would recommend:** variants and voting, then mmBERT as a flagger, then SAGE on Russian as a cheap probe. Train a corrector only if those leave a measurable and repairable error.
- **Measure before training:** how often the right word is already among the recognizer's variants. If it often is, choosing is enough and no writing model is needed.
- **Pass rule for any corrector:** report fixed words, broken words, and the share of correct clauses that became wrong, with numbers, names and negations counted separately. Average WER hides damage.
- **One training pilot, if it comes to that:** choose the language with the worst recognizer and enough text. Greek has the most room but the least speech data. Russian has the best starting model but the least room if GigaAM is used.

### Gaps
- Whether the chosen recognizers provide variants or token scores decides the first two options. That is for the recognizer research, not this note.
- None of the sizes, times or pair counts in the table above has been tested on the project's phones or languages.
