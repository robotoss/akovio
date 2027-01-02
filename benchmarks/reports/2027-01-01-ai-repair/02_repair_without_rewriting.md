# Reducing recognition errors without free rewriting, and detecting doubtful words

Checked 2027-01-01. Nothing was run by us. Every number is the cited author's claim. "Not reported" means we looked in the source and did not find it. WER = word error rate; B-WER = WER on the listed (biased) words; U-WER = WER on all other words; pp = percentage points. GitHub pull requests and issues are individual contributors' own tests, not peer-reviewed. Most papers were read as extracted PDF text; items known only from a search summary are marked.

## 1. Contextual biasing and prompting: gains, and how often are unsaid words inserted?

### Takeaway
Word-list biasing in beam search is the best-supported low-risk method: in a 2026 benchmark it was the only family that improved both overall and listed-word WER everywhere. It fixes only words on the list. Free "previous text" prompting is unreliable and can spread earlier errors. TinyASR's "context hint" is the first kind (a rare-word boost), not an understanding of previous phrases.

### Cited Findings

**What the first recognizer (TinyASR) actually does with context** (source code, main branch at commit 82df8aaa)
- The context is word biasing inside beam search (shallow fusion): raw text is split into words, common words (a single vocabulary token) are dropped, and at most 32 rare phrases get a bonus per token in beam search. Partial matches are refunded. Default bonus 1.3 — [context.rs](https://github.com/dkaraush/tinyasr/blob/main/src/context.rs)
- Words shorter than 3 characters are also dropped (same file) — [context.rs](https://github.com/dkaraush/tinyasr/blob/main/src/context.rs)
- It affects only the full-context re-decodes, not the fast streaming text — [session.rs](https://github.com/dkaraush/tinyasr/blob/main/src/session.rs). Streaming text is always greedy; re-decodes default to beam 4 — [tinyasr.h](https://github.com/dkaraush/tinyasr/blob/main/include/tinyasr.h)
- The C header says the default score is 1.5, the code says 1.3 (documentation conflict) — [tinyasr.h](https://github.com/dkaraush/tinyasr/blob/main/include/tinyasr.h), [context.rs](https://github.com/dkaraush/tinyasr/blob/main/src/context.rs)
- Open PR #83 (not merged) says biasing does almost nothing in Spanish, Italian and Portuguese because the bonus lands on tokens the model never writes. Author's results, beam 4, 50 listed words per utterance — [PR #83](https://github.com/dkaraush/tinyasr/pull/83):

| Set | Listed words found: no context / main / PR | WER: main / PR |
|---|---|---|
| Spanish, 908 utterances | 63.0 / 63.1 / 82.8% | 5.52 / 4.61 |
| Russian, 562 | 80.8 / 93.6 / 94.7% | 4.70 / 4.51 |
| English test-other, 700 | 67.6 / 82.2 / 84.1% | 7.30 / 7.08 |
| English test-clean, 2620 | 78.7 / 89.1 / 90.7% | 3.92 / 3.71 |

- Same PR: false insertions of listed words are at most 5 per set at the default score. At score 2.4 Italian has 20 instead of 0 and Portuguese 16 instead of 0. Greek is not in the table. Lists always contained the right words plus distractors — [PR #83](https://github.com/dkaraush/tinyasr/pull/83)
- Same PR, context given as ten sentences of raw text, 300 Spanish utterances: found words rise from 63.6% to 79.8% with the fix — [PR #83](https://github.com/dkaraush/tinyasr/pull/83)
- Open issue #63: when a short phrase is also part of a longer one, the beam may complete the longer one. On synthetic Turkish clips where the surname was not spoken, a surname was invented in 36 of 60 clips (24 with a fix) and 6 of 60 (0 with a fix). The author calls this a direction only — [issue #63](https://github.com/dkaraush/tinyasr/issues/63)

**Shallow fusion and other biasing families elsewhere**
- cbias (Sony, December 2026) tests seven methods with the same lists. Shallow fusion was the only method that improved both WER and B-WER in every setting on both recognizers — [cbias](https://arxiv.org/abs/2612.12661). Selected results:

| Model, set | Method | WER | U-WER | B-WER |
|---|---|---|---|---|
| Whisper-large-v3, LibriSpeech clean, 1000 distractors | none | 2.00 | 1.23 | 8.02 |
| | shallow fusion | 1.76 | 1.28 | 5.53 |
| | keywords in prompt (Rank and selection) | 1.47 | 1.16 | 3.86 |
| | SpellMapper (text-only BERT post-correction) | 2.29 | 1.95 | 4.95 |
| Whisper-large-v3, Earnings-22, whole-call list | none | 15.19 | 13.56 | 38.41 |
| | shallow fusion | 14.53 | 13.27 | 32.52 |
| | keywords in prompt | 21.67 | 21.63 | 22.24 |
| | SpellMapper | 14.57 | 13.80 | 25.63 |
| Parakeet-CTC-0.6B, Earnings-22, whole-call list | none | 18.58 | 15.59 | 61.35 |
| | shallow fusion | 17.23 | 15.63 | 40.11 |
| | CTC word spotter (acoustic, no training) | 16.02 | 15.18 | 27.96 |

- cbias on prompting: U-WER rose mostly because of deletions; the authors suspect the prompt makes Whisper skip speech — [cbias](https://arxiv.org/abs/2612.12661)
- cbias on the limit of shallow fusion: it cannot recover a hypothesis already dropped from the beam — [cbias](https://arxiv.org/abs/2612.12661). It reports U-WER, not a separate count of inserted listed words; latency is not reported in the tables we read
- A 65.7M-parameter streaming transducer on a microcontroller, 140 synthetic clips: listed words right 0/60 → 46/60, WER 19.5% → 3.4%, 3 false alarms in total and none in clips without listed phrases. On LibriSpeech test-clean with the irrelevant list on, WER moves 4.34% → 4.37% — [ESP32-P4 paper](https://arxiv.org/abs/2610.38739)
- sherpa-onnx: hotwords work only with transducer models and only with `modified_beam_search`, not with greedy search — [documentation](https://csukuangfj.github.io/sherpa/onnx/hotwords/index.html)
- sherpa-onnx open PR #4193: high hotword scores can drop real speech after a partial match in offline transducers — [PR #4193](https://github.com/k2-fsa/sherpa-onnx/pull/4193)
- Biasing distorts confidence: a user reports that the probability of a correctly recognized "hello" falls from 87.12% to 44.91% when its boost goes from 1.0 to 2.0 — [sherpa-onnx issue #2937](https://github.com/k2-fsa/sherpa-onnx/issues/2937)
- Where the list comes from matters: with a list proposed by a large language model WER fell 18.9 → 16.9% on TED-LIUM (oracle list: 15.4%), at 4.66 times the no-context time; with embedding retrieval it fell to 16.4–17.6% at 1.02–1.36 times — [RAG context discovery](https://arxiv.org/abs/2509.19567)

**Previous text as a prompt**
- Whisper large-v3, long audio: passing previous text raises WER by over 190 pp on CORAAL and over 500 pp on Earnings22, mainly through repetition loops and carried-over errors. The paper says the official documentation recommends turning this off when results are poor — [Whisper-CD](https://arxiv.org/abs/2603.06193)
- Speech LLM on TED-LIUM 3: no context 7.89%. Two previous utterances, trained on noisy history with context dropout: 5.47%; after further preference training: 5.17%. With random irrelevant context the same two models give 7.93% and 5.63% — [From Oracle to Noisy Context](https://arxiv.org/abs/2603.24034)
- Same paper: without context dropout, two noisy utterances gave 8.15%, worse than no context. The authors stress that context alone does not guarantee a gain; training decides — [same](https://arxiv.org/abs/2603.24034)

### Inferences
- "Recognize again with the last phrases as a hint" in TinyASR means "boost rare words already seen". It can help with a repeated name or term. It cannot use meaning, and it will rarely touch short common words, numbers or negations.
- If the previous phrase itself was misrecognized, its rare wrong word is exactly what the extractor is likely to select. Feed only confirmed or user-provided words (names, place, topic list), not raw recognizer output.
- In Spanish, a test of the hint on current main would probably show no effect because of the PR #83 defect, not because hints are useless. Greek must be checked separately.
- Cost on a phone is small: no extra model, and the author of PR #83 reports about 1 ms to build a 50-phrase graph. The re-decode is the main cost.
- Measure inserted listed words on audio where none of them was said. U-WER alone hides this.

### Gaps
- No Greek result for any biasing method was found.
- No measurement of TinyASR biased with its own previous, partly wrong output.
- False-insertion counts are rarely published; most papers give only U-WER.

## 2. N-best rescoring, LM fusion, minimum Bayes risk and system combination

### Takeaway
Choosing among the recognizer's own variants gives solid gains when the recognizer is weak and the list is rich, and small language models can do it in about 10 ms on a CPU. Gains shrink as the recognizer improves. TinyASR keeps several hypotheses internally but returns only the best one, so this needs a library change.

### Cited Findings

**Masked and causal LM rescoring**
- LibriSpeech, 100-best list, weak baseline — [Masked Language Model Scoring](https://arxiv.org/abs/1910.14659):

| Rescorer | test-clean | test-other |
|---|---|---|
| none | 7.26 | 20.37 |
| GPT-2 117M | 5.64 | 17.60 |
| BERT base, cased, off the shelf | 5.41 | 17.41 |
| RoBERTa large, off the shelf | 5.05 | 16.79 |
| BERT base adapted to the domain | 4.58 | 15.96 |
| best possible choice from the list | 2.81 | 12.85 |

- Full scoring masks each word in turn. A one-pass version lost 0.2–0.4 pp WER after fine-tuning — [same](https://arxiv.org/abs/1910.14659)
- RescoreBERT (Amazon) — [paper](https://arxiv.org/abs/2202.01094):

| Model | Gain over a 4M LSTM rescorer: English / Japanese info / Japanese navigation | CPU, 2 threads, 5 hypotheses, length 16 / 32 |
|---|---|---|
| 5M | 3.1 / 7.8 / 7.8% | 7.6 / 11.0 ms |
| 17M | 3.5 / 9.1 / 9.4% | 17.5 / 26.3 ms |
| 170M | 6.6 / 12.0 / 12.7% | 180 / 270 ms |

  The gain is relative WER for English and character error rate for Japanese. The CPU is not a phone.

**LM fusion in decoding**
- icefall, streaming transducer, beam 4, WER test-clean/test-other: no LM 3.11/7.93; shallow fusion 2.77/7.08; fusion with internal-LM correction (LODR) 2.61/6.74; n-best rescoring 2.93/7.60; rescoring with LODR 2.90/7.57. Time on one V100 GPU: 132, 262, 400, 156 and 160 s. The LM in the example command has 3 layers of 2048 units — [icefall docs](https://k2-fsa.github.io/icefall/decoding-with-langugage-models/rescoring.html)
- Same page: a wider beam without an LM gives nothing (7.93 → 7.96 from beam 4 to 12), but helps rescoring with LODR (7.57 → 6.73) — [icefall docs](https://k2-fsa.github.io/icefall/decoding-with-langugage-models/rescoring.html)

**Minimum Bayes risk (MBR)**
- Choosing the sample most similar to the others, LibriSpeech clean: whisper-small 6.7% (greedy) → 5.4% with 4 samples → 4.9% with 64; large-v3 3.6 → 3.1 → 2.9% — [Re-evaluating MBR](https://arxiv.org/abs/2510.19471)
- It hurts on short speech: AMI meetings 38.0% → 56.8%, and WER is significantly higher on references shorter than six words — [same](https://arxiv.org/abs/2510.19471)
- The authors call MBR less suitable for real-time use. It did not work for a CTC model, whose distributions are too peaked — [same](https://arxiv.org/abs/2510.19471)

**Combining recognizers**
- Irish, Kaldi 26.71% + wav2vec2 25.81%: ROVER with plain maximum probability 25.60%; with tuned entropy confidence 22.94%. On the harder set (38.98 and 35.69%): 38.95% with plain probability, worse than the better single system, and 31.01% with entropy confidence — [LREC 2024](https://aclanthology.org/2024.lrec-main.547/)
- LibriSpeech test-other, models trained on the same data: attention model 5.4% + transducer 6.3% → 5.1%. The more diverse pairs did better than similar pairs — [RWTH comparison](https://arxiv.org/abs/2508.09880)
- Spanish TV, two similar conformers with an LM (16.7 and 17.1%): plain ROVER 17.2%, ROVER with confidence derived from n-best lists 16.5% — [Hystoc](https://arxiv.org/abs/2305.12579)

**What is available today**
- TinyASR beam search ends by returning only the most probable hypothesis — [model.rs](https://github.com/dkaraush/tinyasr/blob/main/src/model.rs)
- sherpa-onnx: n-best output for offline transducers is an open, unmerged PR — [PR #3859](https://github.com/k2-fsa/sherpa-onnx/pull/3859)

### Inferences
- "Choose, don't write" is well supported, but the published gains come from 100-best lists and weak recognizers. With beam 4 the room is much smaller. Measure first how often the correct text is in TinyASR's four hypotheses; if rarely, stop there.
- A 5–17M rescorer fits the latency and size budget; mmBERT-sized models may fit a 2–3 s lag but need a phone measurement. No ready small rescorer for Greek and Russian was found in this search.
- MBR is a poor match for clause-by-clause work because short clauses are where it failed.
- Two recognizers without reliable confidence can make the better one worse. Combination is useful after confidence exists, not instead of it.

### Gaps
- No rescoring result for Greek or Russian with a model of TinyASR's size (about 35 MB).
- No phone latency for any method in this section.
- No published hypothesis diversity (oracle WER) for TinyASR.

## 3. Constrained correction: does it reduce over-correction?

### Takeaway
Yes. Limiting output to the recognizer's n-best list turned harmful correction into helpful correction when the domain or recognizer differed from training. Edit-tagging models are faster but not clearly more accurate. No method reliably restores deleted words.

### Cited Findings
- T5 correction with a 10-best list, free against limited to the list, WER — [ASR Error Correction using LLMs](https://arxiv.org/abs/2409.09554):

| Test | No correction | Free | Limited to list |
|---|---|---|---|
| Whisper small.en, LibriSpeech other (training domain) | 7.37 | 6.39 | 6.69 |
| Whisper small.en, TED (new domain) | 3.89 | 4.56 | 3.64 |
| Whisper small.en, Artie (new domain) | 9.03 | 9.16 | 8.14 |
| Trained on Whisper, applied to a transducer, clean | 2.79 | 3.86 | 2.62 |
| Same, other | 6.90 | 7.72 | 6.65 |

- Same paper: a T5 given only the single best transducer hypothesis made it worse (6.90 → 7.00) — [same](https://arxiv.org/abs/2409.09554)
- Same paper: large models gained more when free on weak transducer output (GPT-4, TED: 13.53 → 9.09 free, 11.91 limited). On already good Whisper TED output every GPT variant was worse than no correction (3.89 → 4.19–5.84) — [same](https://arxiv.org/abs/2409.09554)
- Training on cleaner pairs reduces over-correction. Japanese 7B model, 21 out-of-domain sets, average character error rate: original 11.84; correction without filtering 12.51 (43.0% of sentences changed); with filtering 11.69 (13.9% changed). It improved 15 of 21 sets — [Conservative Data Filtering](https://aclanthology.org/2024.emnlp-industry.20/)
- Same paper: discarding training pairs by edit distance did not help (12.65–12.85). This is a limit on training data, not on the output — [same](https://aclanthology.org/2024.emnlp-industry.20/)
- Detect-then-edit decoder (Huawei), average WER of three sets: 29.94 → 20.23; full rewriting with BART 19.70. Time 23.56 against 80.22 ms on a V100 GPU — [Constrained Decoding on Operation Prediction](https://arxiv.org/abs/2208.04641)
- Same paper, share of errors fixed in a sample: grammatical 73.77%, similar-sounding 32.08%, inserted words 16.67%, names 10.20%, deleted words 3.17% — [same](https://arxiv.org/abs/2208.04641)
- PMF-CEC (audio + phonemes + rare-word list of 100, edits only detected spans), LibriSpeech clean: WER 3.51 → 2.52, but U-WER 1.07 → 1.12, so some correct ordinary words were damaged. Time 34.48 ms on a machine with a V100 GPU — [PMF-CEC](https://arxiv.org/abs/2506.11064)
- G-SPIN (phonetic graph proposes candidates, a language model chooses), very noisy English: WER 0.60 → 0.32 with an LLM choosing, 0.39 with a masked LM choosing. Spanish 0.47 → 0.34. Deleted words almost unchanged (0.73 → 0.71) — [G-SPIN](https://aclanthology.org/2026.acl-industry.151/)
- SoftCorrect (detect, then correct only flagged tokens), Mandarin: character errors fall 26.1% on AISHELL-1 and 9.4% on Aidatatang. Earlier edit models gave 0% and −2.7% on Aidatatang, that is, no gain or harm — [SoftCorrect](https://arxiv.org/abs/2212.01039)
- Correction only of listed entity spans, Whisper-small + GPT-4o: entity WER on earnings calls 23.81 → 14.69, overall WER 13.59 → 13.63. With GPT-4o-mini overall WER rose to 14.13. The authors say the entity list, not the LLM, carries most of the gain — [RECOVER](https://arxiv.org/abs/2603.16411)

### Inferences
- If a correction step is ever added, the output should be one of the recognizer's hypotheses. A free phonetic candidate that the recognizer never produced is still a guess, and it conflicts with the project rule that nothing is invented.
- Deleted words, including a lost negation, cannot be repaired this way. They can only be caught by detection or re-recognition.
- The best results use large or task-trained models, mostly in English, Mandarin and Japanese. They do not show that a small off-the-shelf model works for Greek or Russian.

### Gaps
- No study was found that counts "fixed" and "damaged" sentences for a phone-sized constrained model.
- No constrained-correction result for Greek or Russian was found.

## 4. Detecting doubtful words

### Takeaway
Word scores from the recognizer are usable but rough: in practice about half of errors are caught and about half of flags are false, or worse on clean speech. TinyASR can provide such a score through an open pull request. Masked-LM surprise alone is weak. We found no precision or recall for disagreement between passes or models.

### Cited Findings

**TinyASR**
- Open PR #24 (not merged) adds word confidence: the geometric mean of token probabilities that the decoder already computes. Test: 600 English LibriSpeech utterances, beam 4 — [PR #24](https://github.com/dkaraush/tinyasr/pull/24):

| | Clean (WER 5.06%) | Noisy (19.69%) |
|---|---|---|
| AUROC, right against wrong words | 0.84 | 0.84 |
| Calibration error (ECE) | 0.020 | 0.062 |
| Threshold 0.9: words flagged / wrong words caught | 14% / 54% | 31% / 76% |

- It also fixes a beam-merge fault; before it, correct words sometimes scored 0.01–0.08. The author calls the score a ranking, not a probability, and says it tells nothing about missed words. Other languages are untested. The lowest word score is a weak predictor of a wrong utterance (AUROC 0.64 clean) — [PR #24](https://github.com/dkaraush/tinyasr/pull/24)

**Recognizer scores in general**
- Nine services and models, best threshold chosen per transcript: precision 0.41–0.55, recall 0.36–0.64, F1 0.33–0.55, AUC 0.68–0.87. Whisper: 0.48 / 0.54 / 0.47 / 0.83 — [CHI 2025 study](https://arxiv.org/abs/2503.15124)
- Same study, 36 people correcting transcripts: highlighting doubtful words did not significantly change accuracy; 16 preferred none, 18 a balanced threshold, 4 a high threshold — [same](https://arxiv.org/abs/2503.15124)
- Entropy instead of maximum probability, no training: on LibriSpeech test-other the area under the precision–recall curve for wrong words rises from 32.41 to 47.01 (CTC) and from 21.28 to 47.17 (transducer). AUROC 84.66 → 88.04 and 75.48 → 85.85. The cost is similar — [Laptev and Ginsburg](https://arxiv.org/abs/2212.08703)
- The same paper can filter up to 40% of hallucinated words on pure noise at the cost of 5% of correct words — [same](https://arxiv.org/abs/2212.08703)
- Entropy fails when the recognizer is sure but wrong: on clean accented and financial speech its recall was 13.26% and 23.66%, against 39.38% and 57.96% for trained detectors at the same false-alarm rate (1.13% and about 4%) — [Cause-Aware Error Diagnosis](https://arxiv.org/abs/2605.25404)
- The same work has a separate detector for deleted words: average word-level recall 44.67% at a 4.70% false-alarm rate. Word confidence cannot flag deletions by design — [same](https://arxiv.org/abs/2605.25404)

**When the recognizer gives no score**
- Separate listener model: Whisper-tiny (39M) fine-tuned to score another recognizer's text. On an unnamed commercial system: AUROC 0.821 and error precision–recall area 0.429, against 0.862 and 0.510 for that system's own score. Whisper-large: 0.938 and 0.747. French, Italian and Portuguese were tested, not Greek or Russian — [Adopting Whisper for Confidence](https://arxiv.org/abs/2502.13446)
- Text only, two LibriSpeech pools, precision / recall — [RED-ACE](https://arxiv.org/abs/2203.07172):

| Detector | Clean | Other |
|---|---|---|
| Masked BERT: word not in top k suggestions | 26.5 / 58.0 | 35.9 / 72.7 |
| Recognizer confidence only | 42.5 / 52.1 | 45.6 / 63.5 |
| BERT trained on real recognition errors | 77.6 / 58.5 | 77.1 / 58.0 |
| The same BERT + confidence (RED-ACE) | 81.9 / 61.1 | 79.9 / 64.1 |

- The authors conclude that supervised training on real recognition errors is crucial — [RED-ACE](https://arxiv.org/abs/2203.07172)
- Trained text-only detection inside SoftCorrect, Mandarin: precision 84.06 and recall 49.71 on AISHELL-1; 80.52 and 25.29 on Aidatatang — [SoftCorrect](https://arxiv.org/abs/2212.01039)
- N-best agreement: Hystoc turns n-best hypotheses into word confidence with no training. The paper reports good correlation with accuracy as a plot; precision and recall are not reported — [Hystoc](https://arxiv.org/abs/2305.12579)
- Disagreement of two recognizers as a sign of error is an old idea: a search summary attributes it to Tam et al., 2014, as cited in the e-WER paper. We did not open the original and have no numbers — [e-WER](https://aclanthology.org/P18-2004/)

**Availability in sherpa-onnx**
- Token log-probabilities for offline transducers exist in the C API and Python; exposing them to Java/Kotlin is an open PR — [PR #4149](https://github.com/k2-fsa/sherpa-onnx/pull/4149)

### Inferences
- In PR #24 on clean speech at most about 20% of flagged words are really wrong (0.54 × 5.06 / 14); in noise at most about 48%. This is our upper estimate, because WER also counts deletions, which cannot be flagged.
- At that threshold a 10-word clause has roughly a 78% chance of at least one flag on clean speech (1 − 0.86^10, assuming independent words). Hedging every flagged word would hedge most clauses. A lower threshold, or hedging only numbers, names and negations, is needed.
- Order of work for doubt detection: word score from PR #24, then entropy instead of probability if the decoder allows it, then disagreement as an extra signal. Off-the-shelf mmBERT alone should not trigger a hedge: about two thirds to three quarters of its flags were false in the closest published test.
- TinyASR's fast pass and full pass use the same model, so they will often share the same mistake. The fast pass also sees less context and is greedy, so many differences will be fast-pass errors already fixed. Expect disagreement to flag many words that are now correct. Needs measurement.
- A fixed defect made live text much less accurate ([issue #162](https://github.com/dkaraush/tinyasr/issues/162), closed 2027-01-01). Any disagreement test must use a build after the fix.
- Compute confidence from a pass without biasing, or calibrate for it, because biasing changes token probabilities.
- Silence from the detector must mean "unknown", especially for deletions.

### Gaps
- Precision and recall for streaming-against-full disagreement: no source found.
- Precision and recall for disagreement between two recognizers, or after re-decoding with a hint: no source found.
- Calibration of any of these scores for Greek, Russian or Spanish on TinyASR: not reported.

## 5. Second-pass recognition

### Takeaway
A more accurate second pass over the same audio is the strongest option here: 10–27% fewer errors in the literature, with no invented text from a language model. TinyASR already has such a pass. We found no evidence for re-decoding only a short doubtful span.

### Cited Findings
- Google, streaming transducer + attention rescoring: WER 6.9 → 5.7 on short utterances and 4.5 → 3.5 on long ones (17% and 22% relative). Added latency 171.6 ms, under a 200 ms budget; that figure was measured before the final training step — [Two-Pass E2E](https://arxiv.org/abs/1908.10992)
- Same paper: the attention decoder searching on its own was worse on long utterances (4.8%) than the first pass (4.5%); choosing among first-pass hypotheses was better (4.1%) — [same](https://arxiv.org/abs/1908.10992)
- Cascaded encoders (one model, second encoder with future audio): voice search 5.9 → 4.7% with 2.9 s of right context and 4.4% with 15.8 s; long-form 4.5 → 3.6 and 3.3% — [Cascaded encoders](https://arxiv.org/abs/2010.14606)
- On-device-oriented follow-up: causal pass 6.0%, two-pass 5.4%, with the same endpointer latency (290 / 660 ms at the 50th / 90th percentile) — [A Better and Faster E2E Model](https://arxiv.org/abs/2011.10798)
- TinyASR re-decodes the open sentence with full context at every short pause and at least every 0.32 s of new audio, less often on slow devices — [session.rs](https://github.com/dkaraush/tinyasr/blob/main/src/session.rs)
- It claims about 48 times real time on a Galaxy Z Fold7 for the full-context pass, beam 4, and says the recording mode is more accurate than live text. The size of the difference is not reported — [README](https://github.com/dkaraush/tinyasr), [INTEGRATION.md](https://github.com/dkaraush/tinyasr/blob/main/INTEGRATION.md)
- PR #24 documents one case where cutting the audio at an unlucky point made beam search return nothing for about 5 s of speech — [PR #24](https://github.com/dkaraush/tinyasr/pull/24)

### Inferences
- The 2–3 s lag already matches the 2.9 s right context that gave most of the gain in the cascaded-encoder paper.
- At the claimed speed, a second decode of a 4 s clause would take about 0.1 s on that phone (4 / 48). Older phones and heat are unknown.
- Re-decode the whole clause with its left context, not an isolated word. Short isolated pieces lose context, and the cut itself can cause errors.
- Running the same model again on the same audio adds little. A second pass helps if it has more context, a word list, or is a different and stronger recognizer. The last option costs hundreds of megabytes for the models in the project's list.

### Gaps
- No study of re-decoding only doubtful spans with a stronger local recognizer (WER and latency) was found in one targeted search.
- TinyASR's live and full-pass WER on the same audio are not published.

## 6. Comparison and suggested order (our inference from sections 1–5)

### Takeaway
Start with the full second pass and real word confidence, then word lists, then choosing among hypotheses. None of these writes new text. Free rewriting stays out.

### Cited Findings
- The evidence for each row is in sections 1–5. Main sources: [cbias](https://arxiv.org/abs/2612.12661), [Two-Pass E2E](https://arxiv.org/abs/1908.10992), [RescoreBERT](https://arxiv.org/abs/2202.01094), [ASR Error Correction using LLMs](https://arxiv.org/abs/2409.09554), [TinyASR PR #24](https://github.com/dkaraush/tinyasr/pull/24)

### Inferences

| Option | Published gain | Main harm | Cost on a phone | Fit |
|---|---|---|---|---|
| Full-context second pass | 10–27% fewer errors | Cut points can lose speech | Already in TinyASR | Yes, first |
| Word confidence from the decoder | AUROC about 0.84; catches 54–76% of wrong words | Many false flags; blind to deletions | Almost free; library patch | Yes, first |
| Trusted word list | TinyASR Russian: listed words found 81 → 94% | Unsaid listed words at high scores | No model | Yes, with a low score |
| Previous recognized text as the list | Not measured with real errors | May reinforce an earlier error | No model | Test only |
| Choosing among hypotheses with a small LM | 3–8% over a small LSTM rescorer (5M) | Can pick a smooth wrong variant | About 10 ms on a CPU; library patch | Second stage |
| Trained text-only error detector | Precision about 77%, recall 58% (English) | Needs real errors in each language | One BERT-sized model | Later, if data exist |
| Off-the-shelf masked LM as detector | Precision 27–36% | Mostly false flags | One BERT-sized model | Not alone |
| MBR | whisper-small 6.7 → 5.4% | Worse on short speech | At least 4 decodes | No |
| Two small recognizers | About 1–13% over the better of the two | Can be worse without confidence | Double memory and compute | Only for comparison |
| Edit or phonetic correction | Large on noisy English and Mandarin | May write words nobody said | Trained model per language | No for release 1 |

Suggested experiments, cheapest first:
1. Same clips: live text, full pass, full pass with a correct list, with an irrelevant list, and with the previous recognized phrases. Count fixed words, damaged words and inserted listed words.
2. Apply PR #24 on a test branch. Draw precision and recall per language, separately for numbers, names and negations.
3. Record where live and full passes differ, and how often the final word there is wrong.
4. Return all four beam hypotheses. Count how often the right text is among them. Only if it often is, test a rescorer.

### Gaps
- Every fit verdict needs our own Greek, Russian, English and Spanish measurements. All are NOT_RUN.
