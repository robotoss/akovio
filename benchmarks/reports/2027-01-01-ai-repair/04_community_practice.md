# Community practice: local language models after speech recognition

Collected 2027-01-01. Nothing was downloaded or run by us; every number below was produced by the person or project cited.

**Two different tasks, kept apart throughout**

- **CLEAN** = tidying dictation: fillers, stutters, self-corrections, punctuation, number format. The words were recognised correctly.
- **REPAIR** = restoring words the recogniser misheard. This is the task relevant to Akovio's "fix recognition errors before translation".

**Trust labels**

- **[M]** measured by the author with a described test set (still self-reported, not independently repeated)
- **[P]** primary project evidence: source code, merged change, maintainer statement, issue with logs
- **[V]** vendor or author claim on a model card or blog, method thin or self-serving
- **[A]** anecdote from one user; not a measurement

## 1. What do Hacker News and Reddit users report?

### Takeaway
People who like the step mostly dictate in English, often use 9B-120B or cloud models, and have time to reread. First-hand failures with small models are the model answering, inventing or looping. No Reddit thread could be read, so Reddit is a gap, not a "no complaints" result.

### Cited Findings

Positive
- [A] CLEAN/REPAIR: a user of a Whisper script says accuracy rose noticeably after adding a local 12-14B post-processor on old noisy memos; no numbers — [HN 45338093](https://news.ycombinator.com/item?id=45338093)
- [A] REPAIR: "whisper + LLM refinement" called effectively solved even for technical, poor audio; model not named — [HN 50842692](https://news.ycombinator.com/item?id=50842692)
- [A] CLEAN: Cohere Transcribe 2 + Apple Intelligence, all local, one day of emails with nothing to fix — [HN 50843618](https://news.ycombinator.com/item?id=50843618)
- [A] REPAIR of technical terms ("no JS" → "Node.js") works with Parakeet plus gpt-oss-120b on Cerebras, a cloud 120B model — [HN 46256792](https://news.ycombinator.com/item?id=46256792)
- [A] Developer of a dictation app ships Qwen3.5 9B as the local default and says 4B "can do the job" on older machines — [HN 50012525](https://news.ycombinator.com/item?id=50012525), [HN 50017085](https://news.ycombinator.com/item?id=50017085)

Negative
- [A] CLEAN: a local Hermes Mistral told to change nothing invented an interview with Sun Tzu instead of cleaning a dream journal — [HN 45169464](https://news.ycombinator.com/item?id=45169464)
- [A] Latency: FreeFlow's author wanted all-local models, but post-processing took the pipeline to 5-10 s versus under 1 s with Groq; they later said the image-context call was the main cause — [HN 47041361](https://news.ycombinator.com/item?id=47041361), [HN 47043260](https://news.ycombinator.com/item?id=47043260)
- [A] One user struggles to find a refinement model with a round trip under 4 s — [HN 50842851](https://news.ycombinator.com/item?id=50842851)
- [A] Streaming conflicts with later clean-up: once text is shown live, the chance to clean it is lost — [HN 46969306](https://news.ycombinator.com/item?id=46969306)
- [A] One developer fine-tuned Parakeet on their own voice so as to skip post-processing — [HN 47668105](https://news.ycombinator.com/item?id=47668105)
- [A] REPAIR of domain terms needs a large context prompt and strong hardware ("OpenBao" heard as "open bowel") — [HN 48971073](https://news.ycombinator.com/item?id=48971073)

Useful idea
- [A] Prompt the model to keep the original in parentheses when unsure, rather than silently replace it — [HN 50012245](https://news.ycombinator.com/item?id=50012245)

Fine-tuning
- [M, weak] Llama 3.2 3B fine-tuned for transcript clean-up/analysis: overall 5.35 → 8.55 and factual 5.24 → 8.57 out of 10 on 100 samples, scored by another LLM (GLM 4.5) — [HN 45095353](https://news.ycombinator.com/item?id=45095353)

### Inferences
- The success stories rarely match our case: bigger models, English, a reader who can correct the result. In voiced interpretation the listener cannot see or fix an invented phrase.

### Gaps
- **Reddit: not read.** reddit.com returned HTTP 403 to one request; we did not work around it. Several web searches for r/LocalLLaMA, r/macapps and others returned no Reddit threads or excerpts.
- No Hacker News report found on Greek or Russian correction, or on correction before translation.

## 2. What do open-source apps do, and which issues describe harm?

### Takeaway
"The model answered me" is a recurring, cross-project failure that prompts reduce but do not remove. Mature projects converge on: delimited transcript, short fixed prompt, temperature 0, output checks, raw text as fallback. Of the live-translation apps checked, none was found to have a separate correction step.

### Cited Findings

#### Most relevant: two iPhone projects that chose rules over a model
- **Dictus (iOS, French/English), study of 2026-12-09** [M, small: 20 transcripts, 1,683 words, one human speaker, run on a Mac] — [report](https://github.com/getdictus/dictus-ios/blob/0dc82ba073153be15a1afa5ec4080ab15f0ad8ba/docs/research/141-polish-study.md)
  - Parakeet v3 and Cohere Nano already gave punctuation and capitals on 17 of 20 transcripts.
  - **REPAIR failed:** when Parakeet drifted into pseudo-English, both Apple's model and Qwen3.5-2B translated the wrong words literally. The other recogniser got the clip right. Conclusion in the report: repair belongs to the speech engine.
  - Excluding that one clip: Apple's model added 24 / dropped 36 words, Qwen3.5-2B 3 / 10, rules 0 / 3.
  - Apple's model changed register, translated words, swapped a greeting, and gave different output on 5 of 20 repeat runs.
  - Gemma 3 1B was disqualified: copied the prompt's example sentence, deleted text; the guard rejected 14 of 20.
  - Rules ran in under 1 ms and added no words.
  - Qwen won one case: punctuating a 135-word run-on.
  - Phone figures: Apple model p50 1.65 s, but 12 s for 391 characters and 21 s for 1,015 in real use, slow enough that the owner turned it off. Qwen3-1.7B on the Neural Engine took 14 s. Qwen3.5-2B on a backgrounded A17 Pro CPU is *estimated*, not measured, at ~3-8 s cached and ~20 s uncached. iOS gives a backgrounded app no GPU.
  - **Decision:** rules by default, model off by default — [issue 1205](https://github.com/getdictus/dictus-ios/issues/1205) [P]
- **Hex (iOS)**: rules plus a 30 MB English tagger that can only remove words; Apple Intelligence is an off-by-default experiment with a 2 s budget and raw fallback (as read by the Dictus report above) [P, second-hand].
  - **Negation lost in Spanish:** run on Spanish, the English tagger turned "Te digo que no puedo ir" into "Te puedo ir". Hex therefore uses word rules for Spanish, German and Norwegian — [SpokenCleanupRules.swift](https://github.com/anomalyco/hex/blob/b4d167802098db1c8cd91184900fb88ff6d7e1a0/ios/HEXShared/Formatting/SpokenCleanupRules.swift) [P, read directly]

#### OpenWhispr (desktop, iOS, Android; MIT)
- **Harm:** bundled Qwen3.5-4B answered a dictated question with a 762-character reply despite an explicit prompt; Gemma 3 4B, Gemma 4 E4B and Gemma 3 12B handled the same input — [issue 833](https://github.com/OpenWhispr/openwhispr/issues/833) [P]
- A guard was proposed: reject output over 3x the input and 200+ extra characters — [PR 1387](https://github.com/OpenWhispr/openwhispr/pull/1387) (closed unmerged) [P]
- In 1,160 dictations (725 modified), 6 contained the transcript twice, 1 had a leaked label, 2 leaked bold. The commenter's diagnosis: output was trusted without validation — [issue 2225](https://github.com/OpenWhispr/openwhispr/issues/2225) [M, one user's history]
- Current mobile guard: falls back to raw text if output is empty, duplicated, or over 1.5x the input words (when longer than 8 words) — [cleanupOutput.ts](https://github.com/OpenWhispr/openwhispr/blob/main/openwhispr-mobile/src/lib/cleanupOutput.ts) [P]. It does **not** check numbers, names or negation, or detect dropped sentences.
- **Mobile status:** own GGUF clean-up models are enabled on Android but switched off on iOS "temporarily", reason not stated; iOS uses Apple Intelligence — [localCleanupCatalog.ts](https://github.com/OpenWhispr/openwhispr/blob/main/openwhispr-mobile/src/lib/localCleanupCatalog.ts) [P]
- **Removed feature:** wake-word detection was called the main source of "it answered instead of typing" reports (7 issues listed) — [PR 2182](https://github.com/OpenWhispr/openwhispr/pull/2182); a maintainer says the behaviour shipped in #3615 [P]
- **Prompt examples trade one error for another:** more examples raised Qwen3.5 2B from 60% to 77% on 52 clean-up cases but cut its harm checks from 14/15 to 9/15, e.g. pounds became dollars and a time was invented. Gemma 4 E2B went 63% → 72% with harm checks unchanged at 15/15 — [PR 3314](https://github.com/OpenWhispr/openwhispr/pull/3314) [M, contributor's test, closed unmerged]

#### FluidVoice (macOS; GPL-3.0)
- **Removed:** Apple Intelligence clean-up was taken out in July 2026 — [PR 604](https://github.com/altic-dev/FluidVoice/pull/604) [P]. The trigger issue describes silent routing to Apple's model, which then answered or explained instead of cleaning — [issue 561](https://github.com/altic-dev/FluidVoice/issues/561)
- **Users who turned it off:** one disabled it because quality was very low and Parakeet V2 plus filler removal sufficed — [issue 105](https://github.com/altic-dev/FluidVoice/issues/105) [A]; another abandoned clean-up entirely, and that was with Claude Opus 4.7, so size alone is no cure — [issue 388](https://github.com/altic-dev/FluidVoice/issues/388) [A]; a third asked for a toggle because it slowed their laptop — [issue 490](https://github.com/altic-dev/FluidVoice/issues/490) [A]
- Even a refusal is harm: the model replaced the dictation with "I don't answer questions" — [issue 277](https://github.com/altic-dev/FluidVoice/issues/277) [P]
- Instructions go in the system role and the transcript in a JSON envelope — [DictationPromptRequest.swift](https://github.com/altic-dev/FluidVoice/blob/main/Sources/Fluid/Services/DictationPromptRequest.swift) [P]
- Its own tuned model can still loop; an open PR falls back to raw after 10 repeats — [PR 1575](https://github.com/altic-dev/FluidVoice/pull/1575) [P]

#### VoiceInk (macOS)
- Chat-style answers pasted instead of the transcript — [issue 838](https://github.com/Beingpax/VoiceInk/issues/838) [P]
- Same with Claude Haiku 4.5; the reporter's workaround was disabling the feature. Another user traced theirs to on-screen context being sent along. The maintainer says Haiku answers whatever the guard — [issue 349](https://github.com/Beingpax/VoiceInk/issues/349) [P]
- The output filter only strips "thinking" tags; no content check in that file — [AIEnhancementOutputFilter.swift](https://github.com/Beingpax/VoiceInk/blob/main/VoiceInk/Core/Enhancement/AIEnhancementOutputFilter.swift) [P]

#### Handy (desktop; MIT)
- Instructions named `<transcript>` tags that were left empty. Reported runs gave empty results 3/8 and 1/8 on two Gemma variants, and 0/8 once the text was wrapped — [PR 2374](https://github.com/cjpais/Handy/pull/2374) (open) [M, tiny]
- A looping model can run until the 60 s timeout because no output limit is sent — [issue 2631](https://github.com/cjpais/Handy/issues/2631) [P, title and excerpt only]

#### Others
- **HyperWhisper, silent omission:** 4 of 668 stored dictations lost whole sentences, all long and all on gpt-oss-120b. The model reported a normal finish, so every check passed — [issue 3177](https://github.com/ray-amjad/hyperwhisper-app/issues/3177) [M, one user's history]
- **Whispering (Epicenter)**: proposed splitting an always-on "meaning-preserving" pass from on-demand rewriting, with a fixed guard and a one-tap "ship raw" — [PR 2137](https://github.com/EpicenterHQ/epicenter/pull/2137) (closed unmerged) [P]
- **ThumbFree (iOS/Android)**: open proposal for on-device clean-up with raw text on unsupported phones and no cloud — [issue 1](https://github.com/kabrapratik28/ThumbFree/issues/1) [P]

#### Live translation apps
- **LiveCaptions-Translator**: the LLM translates directly and is told to handle incomplete sentences without altering or omitting; no separate correction prompt seen — [Setting.cs](https://github.com/SakiRinn/LiveCaptions-Translator/blob/master/src/models/Setting.cs) [P]
- **RTranslator (Android)**: README describes Whisper-Small then NLLB, with no correction step mentioned — [README](https://github.com/niedev/RTranslator/blob/v2.00/README.md) [P]
- **WhisperLive, whisper_streaming**: issue search of WhisperLive for LLM correction returned nothing; whisper_streaming was not examined beyond repository metadata.

### Inferences
- Length-ratio guards catch answers and loops, not the errors worst for interpretation: a flipped negation, a changed number or name, a plausible wrong word.
- Our lag budget is 2-3 s in total. The measured phone figures above (1.65 s median up to 21 s) leave little or no room, even before translation and voice.
- Hex's Spanish failure is a direct warning against applying an English-trained cleaner to Greek, Russian or Spanish.

### Gaps
- No open-source interpreter app with a local correction step before translation was found.
- Why OpenWhispr disables its models on iOS: not found.
- GitHub's anonymous API limit was reached, so comments were not read for issues 833, 1387, 2137, 1575, 2374, 3177, ThumbFree 1. Issue search is not exhaustive.

## 3. Which Hugging Face models and datasets exist for this?

### Takeaway
Many sub-1 GB models appeared in 2026, but nearly all do CLEAN in English. For REPAIR, one well-documented model exists (Polish medical) and one small Russian model. Nothing was found for Greek; Spanish exists only as CLEAN.

### Cited Findings

#### REPAIR (fixes misheard words)
| Model | Size, license | Languages | Claimed result | Trust |
|---|---|---|---|---|
| [pl-med-asr-postprocessor](https://huggingface.co/medalion-tech/pl-med-asr-postprocessor) (Qwen3.5-0.8B + rule guard) | 535 MB Q4, Apache-2.0 | Polish, medical | cWER 12.33 → 9.40% on Whisper turbo; **general speech +0.03 pp, i.e. no gain** | [M] |
| [sage-ru-dictation-onnx](https://huggingface.co/davnozdubv/sage-ru-dictation-onnx) (95M T5) | ~196 MB, MIT; guard dictionary CC BY-SA | Russian | with guard: 69% of broken endings restored, 89% of clean phrases untouched, 4 words damaged in 200 real dictations; ~96 ms on M2 Pro | [M, small, partly synthetic] |
| [rut5_base_asr_error_correction](https://huggingface.co/Den4ikAI/rut5_base_asr_error_correction) | MIT | Russian | trained on Vosk small output; no results given | [V] |

- The Polish card also reports 349 medical terms fixed vs 13 broken, and 448 ms median / 1,642 ms p95 on 8 CPU threads.
- The Polish guard blocks changes to negation, numbers, units and look-alike drug names, and holds back low-confidence edits. Its card says a text-only model cannot recover omitted words or separate plausible substitutions without the audio.
- The Russian author advises accepting only punctuation, case and same-stem ending fixes, because the model swapped real words ("арбитр" → "арбитраж").
- The Russian base model is a spelling corrector trained on artificial errors, including Russian video transcripts — [sage-fredt5-distilled-95m](https://huggingface.co/ai-forever/sage-fredt5-distilled-95m) [V]

#### CLEAN (tidies dictation)
| Model | Size, license | Languages | Claimed result | Trust |
|---|---|---|---|---|
| [S1-mini](https://huggingface.co/superwhisper/s1-mini) (Qwen3-0.6B) | 462 MiB, Apache-2.0 + naming clause | English | 94.8% token accuracy, 7,519 cases | [V] |
| [Zeg LoRA for S1-mini](https://huggingface.co/MirilAI/Zeg-Smart-Mode-S1-mini-LoRA) | 20 MB + base | 25 incl. **Greek, Russian, Spanish** | 637 of 1,584 unseen edits matched; rejected option kept without warning 11 of 576 | [M] |
| [VoiceInk Refine Mini](https://huggingface.co/beingpax/VoiceInk-Refine-Mini) (Qwen3.5-0.8B) | 0.42 GB MLX, Apache-2.0 | en fr de **es** pl | no scores; admits errors on large Spanish numbers and negation | [V] |
| [ONIVO v2](https://huggingface.co/minomonchan/ONIVO-speech-correction-v2-GGUF) (Qwen3.5-0.8B) | 529 MB, Apache-2.0 | 8 incl. **Spanish** | 54/64; warns it can delete words or numbers | [M, small] |
| [OpenWhispr Text Edit 0.8B](https://huggingface.co/OpenWhispr/openwhispr-text-edit-0.8b-GGUF) | 529-812 MB, **AGPL-3.0** | English | 70.9% on its frozen test | [V] |
| [Quill 0.8B](https://huggingface.co/Quobi/Quill) | 505 MB, Apache-2.0 | English | no scores; recommended by its author for phones | [V] |
| [Emberon 1.2B](https://huggingface.co/PromethicLabs/Emberon-1.2B) | 697 MB, LFM license (revenue limit) | English | answered 0 of 493 traps; stock model with same prompt answered 29% | [V] |
| [BitVoice](https://huggingface.co/dhanr4j/bitvoice-dictation) (360M-2B) | 234 MB and up, mixed | not stated | see below | [M, small] |

- BitVoice: on benign sentences faithfulness rose from ~30% to 80-95% after fine-tuning. Q2 compression broke the 0.6B model; a 135M model looked fine on easy tests but resisted only ~49% of real injections.
- Emberon: adding examples to the prompt *lowered* answer suppression from 100% to ~67%. Peak memory was ~1.6 GB for a 697 MB file.
- [dictify-cleanup-multilingual](https://huggingface.co/JulianMess/dictify-cleanup-0.5b-multilingual-gguf) exists in 0.5B and 1.5B, but no readable card was found.

#### Datasets
- [red_ace](https://huggingface.co/datasets/google/red_ace_asr_error_detection_and_correction): English, CC-BY-4.0.
- [GenSEC Task 1](https://huggingface.co/datasets/GenSEC-LLM/SLT-Task1-Post-ASR-Text-Correction): post-ASR correction, Apache-2.0.
- Russian: about 25 small sets, mostly from autumn 2026. Several are named as homework, and most state no license in the metadata, e.g. [ru-asr-entity-corrections](https://huggingface.co/datasets/dgramus/ru-asr-entity-corrections), [russian-asr-corrections](https://huggingface.co/datasets/annmakarova/russian-asr-corrections) (CC-BY-4.0). Quality unknown.

### Inferences
- The two credible REPAIR models share a pattern: one language, trained on that recogniser's real errors, and a strict rule guard. A generic prompted model is not the same thing.
- The Polish result suggests gains come from specialist vocabulary; on ordinary speech there was nothing to gain.
- Even the one cleaner listing Greek matched the intended edit in about 40% of its unseen cases overall, and it does not target misheard words.

### Gaps
- **Greek REPAIR or clean-up model: not found** apart from Zeg. Searches by name ("greek asr", "greek correction", "greek spell", "greek gec") returned no model. Name search can miss items.
- **Spanish REPAIR model: not found.**
- Zeg's per-language scores for Greek, Russian and Spanish were not read.
- No card reports results on an actual phone with a stated model except ONIVO's qualitative iPhone check.

## 4. Who measured with and without the step, or removed it?

### Takeaway
Evidence for small general models is mostly negative on REPAIR; evidence for narrow, tuned, guarded models is positive only in their niche. Only one source found measured the effect on translation, and its smallest model (7B) made recognition worse.

### Cited Findings
| Who | Task | With vs without | Outcome |
|---|---|---|---|
| [BYU, AMTA 2026](https://aclanthology.org/2026.amta-research.3.pdf) [M, peer-reviewed] | REPAIR before NLLB-600M translation from English | 7B raised WER in all four sets (+0.97 to +3.47); 70B and 235B mostly lowered it | translation gains consistent only at 70B+ |
| [Dictus](https://github.com/getdictus/dictus-ios/blob/0dc82ba073153be15a1afa5ec4080ab15f0ad8ba/docs/research/141-polish-study.md) [M, small] | CLEAN, one REPAIR clip | rules safer than any model | model off by default |
| [pl-med-asr-postprocessor](https://huggingface.co/medalion-tech/pl-med-asr-postprocessor) [M] | REPAIR, Polish medical | 12.33 → 9.40% cWER | kept; neutral on general speech |
| [sage-ru-dictation](https://huggingface.co/davnozdubv/sage-ru-dictation-onnx) [M, small] | light REPAIR, Russian | 4 damaged words in 200 dictations | kept with guard |
| [FluidVoice PR 604](https://github.com/altic-dev/FluidVoice/pull/604) [P] | CLEAN | no measurement | Apple model removed |
| [AssemblyAI](https://www.assemblyai.com/blog/best-llms-dictation-cleanup) [V, 20 synthetic samples per length] | CLEAN, cloud | no raw baseline | Qwen3.5 4B 81/100 at 0.28 s; best model 100 at 2.0 s |

- Detail on the BYU paper: the 7B model's translation scores were mixed on real impaired speech and slightly better on simulated errors, despite the higher WER. The data is atypical or simulated English speech with very high or artificial error rates, so it does not transfer directly to us.
- Improving the recogniser's input can beat later correction: Myna reports that cutting audio at pauses took word error from 5.6% to 1.9% and recovered a lost 26-word sentence, on one 5 min 40 s reading — [issue 518](https://github.com/dhruvsaxena1998/myna/issues/518) [M, single recording]

### Why people turned it off
1. It answered, refused or explained instead of cleaning (FluidVoice 105, 388, 561; VoiceInk 349).
2. Too slow on the device (Dictus owner; FluidVoice 490).
3. The recogniser plus simple filler rules was already good enough (FluidVoice 105; Dictus).

### Inferences
- **For Akovio's first release, practice does not support a general LLM correcting words between recognition and translation.** It is likely to cost most of the lag budget and can turn a visible error into a fluent false one.
- Better-supported order: (1) choose or tune the recogniser and segmentation, (2) rules that only remove hesitation sounds and immediate repeats, per language, (3) pass uncertainty on to the hedge instead of guessing.
- If tested later, the design practice supports is: one narrow model per language, trained on our recogniser's real errors; edits only to low-confidence words; no change to numbers, names or negation; deadline with raw fallback; same test with the step on and off, scored on the *translation*, counting broken as well as fixed words.

### Gaps
- No with/without measurement found for Greek, Russian or Spanish as source in live interpretation, or on a phone.
- No independent replication of any model-card number.
