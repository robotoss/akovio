# LLM correction of speech recognition output: when it helps and when it harms

Reading conventions. Error rates are in %, "before → after". Lower is better. WER = word error rate, CER = character error rate, TER = token error rate with punctuation counted. "1-best" = the recognizer's single top transcript; "N-best" = its list of alternatives; "oracle" = the best transcript already in that list. Statements under "Cited Findings" come from the sources; "Inferences" are the researcher's own. All papers were read on 2027-01-01, in arXiv HTML or as text extracted from PDFs. Nothing here was measured on Akovio.

Transfer marks: **[T+]** likely transfers to an offline phone interpreter for Greek/Russian/English/Spanish; **[T~]** partly; **[T-]** does not (model too large, audio input needed, or a very different task). These marks are the researcher's judgement, not the papers'.

## 1. Which papers report error rates before and after correction, for which model sizes, languages and recognizers?

### Takeaway
Large gains are mostly from fine-tuned 7B-13B models on English N-best lists with weak or noisy baselines. Under 4B, positive results come from correctors *trained for the task* (0.5B, 0.58B, 0.75B encoder-decoders). Zero-shot 1B is mixed, and a fine-tuned 3B model was worse on average than doing nothing in the one multilingual benchmark that tested it.

### Cited Findings

**Small models (under about 4B)**

| Source | Corrector | Regime, input | Recognizer, data | Before → after | Transfer |
|---|---|---|---|---|---|
| [Apple, arXiv 2405.15216](https://arxiv.org/html/2405.15216) | 0.5B seq2seq, purpose-trained (ECLM) | trained on 40M synthetic sentences plus real errors, 1-best | 255M CTC, LibriSpeech clean/other | 2.2/5.3 → 2.0/4.1 greedy; → 1.6/3.6 when candidates are rescored with the recognizer's acoustic score | [T~] size fits; English only; large training cost |
| same | same model, no retraining | 1-best | Whisper-small 244M | 3.3/7.6 → 2.7/6.1 | [T~] |
| same | same model, no retraining | 1-best | Whisper-base 74M | 4.5/10.9 → 3.1/7.9 | [T~] |
| same | separate 0.5B model trained on Parakeet output | 1-best | Parakeet-TDT-v2, 8 English sets | average 10.9 → 9.5; CHiME-6 34.0 → 25.8; LibriSpeech 2.1/4.0 and TED 3.9 unchanged | [T~] |
| [MRL 2025 (Mila/DeepMind)](https://aclanthology.org/2025.mrl-main.11.pdf) | mT5-base 580M, one model per language | fine-tuned on FLEURS training data (about 6-14 h per language) | fine-tuned Whisper large-v3, 10 low-resource languages | average 45.02 → 40.45; Swahili 33.26 → 22.85; **Punjabi 32.68 → 43.08 (worse)** | [T~] cheap recipe, but baselines are very weak |
| [HyPoradise, 2309.15701](https://arxiv.org/html/2309.15701) | T5 0.75B, full fine-tuning | fine-tuned, N-best | Whisper-large, English | WSJ 4.5→4.0; ATIS 8.3→2.7; CHiME-4 11.1→7.9; **Switchboard 15.7→15.9 and CORAAL 21.4→23.1 (worse)** | [T~] |
| same | T5 0.75B, LoRA | fine-tuned, N-best | same | WSJ 4.5→2.7; TED 8.5→7.4; Switchboard 15.7→14.9; CORAAL 21.4→20.9 | [T~] |
| [GenSEC challenge, 2409.09785](https://arxiv.org/html/2409.09785) | T5 750M | fine-tuned, N-best | Whisper 1.5B, HyPoradise test | 11.82 → 9.05; the same model used only to rerank: 9.74; LLaMA2-7B: 8.33 | [T~] |
| [Child speech, 2505.16212](https://arxiv.org/html/2505.16212) | LLaMA 3.2-1B | zero-shot | Whisper-small, ADOS / MyST | **46.67 → 47.19 (worse)** / 22.33 → 22.20; the 8B model: 43.96 / 20.60 | [T+] direct small zero-shot test |
| same | LLaMA 3.2-1B | zero-shot | Whisper-large | 40.26 → 39.55 / 19.58 → 19.50 | [T+] |
| same | LLaMA 3.2-1B | correcting a *fine-tuned* Whisper large-turbo | ADOS / MyST | **32.11 → 33.25 / 14.31 → 14.55 (worse)**; the 8B model is also worse: 32.92 / 14.40 | [T+] |
| [CoVoGER, EMNLP 2025](https://aclanthology.org/2025.emnlp-main.320.pdf) | Qwen2.5-3B-Instruct | LoRA multi-task, 5-best | Whisper-large, Common Voice, 14 languages (TER) | average **28.7 → 29.7 (worse)**; English 15.7 → 13.5; German 9.5 → 8.5 | [T~] multilingual; none of ru/es/el |

- CoVoGER states that going below 7B "noticeably degrades performance" — [CoVoGER](https://aclanthology.org/2025.emnlp-main.320.pdf)
- HyPoradise reports that zero-shot correction failed with both LLaMA-13B and T5 0.75B (CHiME-4 11.5 ± 0.5 against a baseline of 11.1) — [HyPoradise](https://arxiv.org/html/2309.15701)

**Larger models (7B and up): context, not candidates for a phone**

| Source | Corrector, regime | Recognizer, data | Before → after | Transfer |
|---|---|---|---|---|
| [Apple, 2405.15216](https://arxiv.org/html/2405.15216) | Mistral-7B, zero-shot / 5-shot | CTC, LibriSpeech clean/other | 2.2/5.3 → 32.0/37.0; 20.0/25.8 | [T+] as a warning |
| same | Llama-8B, zero-shot / 5-shot | same | → 16.7/23.3; 7.1/13.4 | [T+] as a warning |
| same | Llama-70B, zero-shot / 5-shot | same | → 8.8/13.0; 19.3/19.5 | [T-] |
| same | Mistral-7B, fully fine-tuned | same | → 2.0/4.8, still behind the 0.5B specialist | [T-] |
| [HyPoradise](https://arxiv.org/html/2309.15701) | LLaMA-13B LoRA, N-best | Whisper-large, English | WSJ 4.5→2.2; ATIS 8.3→1.9; CHiME-4 11.1→6.6; Switchboard 15.7→14.1 | [T-] |
| [RobustGER, 2401.10446](https://arxiv.org/html/2401.10446) | LLaMA-2-7B fine-tuned, N-best | noisy English | CHiME-4 average 12.8 → 6.9 (plain), 5.9 (RobustGER); RATS radio 45.7 → 45.2 / 43.2 | [T-] |
| [ASR-EC, 2412.03075](https://arxiv.org/html/2412.03075) | Qwen-7B / ChatGLM3-6B / Baichuan2-7B, zero-shot | two Kaldi systems, Chinese (CER) | 12.42 → 25.84 / 24.13 / 33.05; 8.11 → 22.15 / 20.73 / 30.41 | [T+] as a warning |
| same | same, LoRA | same | 12.42 → 14.59 / 13.46 / 12.36; 8.11 → 8.48 / 8.57 / 7.88: four of six worse, best gain 0.23 pt | [T~] |
| [Kazakh, Information 17(7):690](https://www.mdpi.com/2078-2489/17/7/690) | Gemma-2-9B / Qwen2.5-7B, zero-shot | fine-tuned Whisper-turbo | 12.17 → 17.72 / 19.40; a 32B model: 23.79 | [T+] as a warning |
| [West Frisian, 2605.19711](https://arxiv.org/html/2605.19711) | Qwen3-8B, zero-shot / fine-tuned, 5-best | XLS-R 1B, Common Voice | 13.5 → 14.4 / 13.5 | [T~] |
| same | GPT-5.1, zero-shot / 3-shot | same | 13.5 → 10.1 / 8.9 (oracle 9.6) | [T-] cloud model |
| [2507.16456](https://arxiv.org/html/2507.16456) | GPT-4o-mini, zero-shot | Whisper tiny→large, FLEURS | 14.81→12.25; 7.62→7.30; 5.86→5.87; 5.64→6.01 | [T-] model; [T+] shape of the curve |

### Inferences
- The most phone-relevant positive evidence is for a small *purpose-trained encoder-decoder*, not a small general chat model with a prompt.
- Apple's zero-shot numbers are so bad that verbose or badly formatted answers may contribute. The paper's own hallucination measure (3.1-11.5% of words) covers only part of a 30-point rise. This is a guess from the numbers, not a statement in the paper.
- GPT-class results must not be used to predict what a 1-4B phone model would do: on the same Frisian data GPT-5.1 gained 3-7 points while Qwen3-8B gained at most 0.3.

### Gaps
- No paper found tests a 0.5-4B decoder-style LLM (Qwen, Gemma, Llama class), fine-tuned, on Russian, Spanish or Greek recognizer output.
- No phone measurement (latency, memory, heat) of a correction step was found. Apple's 44 ms greedy / 457 ms rescored is on an H100 server GPU; the Kazakh 3.05-5.23 s per utterance is for 7B-9B models.
- CoVoGER's validation-set averages look inconsistent: the listed "average" for the LoRA row matches only if Tamil is excluded, while the baseline average includes it. On our recalculation with Tamil included, LoRA is 29.0 against a baseline of 26.8 (worse); without Tamil, 24.0 against 25.4 (better). The test-set tables used above exclude Tamil throughout.

## 2. At what baseline error rate does correction start to hurt, and what harm is documented?

### Takeaway
For strong zero-shot models the crossover is reported somewhere between 3% and 8% WER, depending on model and prompt. For zero-shot 6-9B open models there is no safe level: they damaged transcripts at 8-13% too. Purpose-trained correctors can stay neutral or help even at 2-4%. Documented harm includes reversed meaning, replaced drug names, and many already-correct sentences broken.

### Cited Findings

**Where the sign flips**

| Source, corrector | Still helps at | Hurts at |
|---|---|---|
| [2507.16456](https://arxiv.org/html/2507.16456), GPT-4o-mini zero-shot, FLEURS | 7.62 → 7.30 | 5.86 → 5.87; 5.64 → 6.01 |
| same, LibriSpeech | 8.72 → 8.40 | 6.37 → 6.64; 4.41 → 5.20; 2.76 → 4.33 |
| [2407.21414](https://arxiv.org/html/2407.21414), GPT-3.5, tuned prompt with two examples, LibriSpeech dev-clean | 8.51 → 6.65; 4.12 → 3.50 | 3.11 → 3.34 (Whisper large-v3) |
| [Voice Memory, 2607.26410](https://arxiv.org/html/2607.26410), MiniMax-M3 (listed as 428B), zero-shot, N-best | 7.9 → 6.3; 15.4 → 13.1 | 4.9 → 5.8; 4.1 → 4.4; 3.7 → 4.1; 1.8 → 2.4 |
| [Cambridge, 2409.09554](https://arxiv.org/html/2409.09554), GPT-4 zero-shot, Whisper small.en | 7.37 → 6.67; 9.03 → 7.53 | 3.89 → 4.60 (TED) |
| [HyPoradise](https://arxiv.org/html/2309.15701), fine-tuned, LibriSpeech | 1.8 → 1.7 (LoRA) | 3.7 → 3.9 (full fine-tuning), 3.8 (LoRA) |
| [ASR-EC](https://arxiv.org/html/2412.03075) and [Kazakh](https://www.mdpi.com/2078-2489/17/7/690), 6-9B zero-shot | never in these tests | 8.11-12.42 |

Counter-examples where correction helped at a low baseline, all with task training: [Apple](https://arxiv.org/html/2405.15216) 2.2 → 1.6; [Cambridge](https://arxiv.org/html/2409.09554) T5-base 3.52 → 2.90; [RobustGER](https://arxiv.org/html/2401.10446) 3.0 → 2.5 with plain fine-tuned LLaMA-2-7B.

- Across nine domains the gain tracked the "recoverable headroom" between the 1-best and the N-best oracle (r = +0.90), not only the error rate — [Voice Memory](https://arxiv.org/html/2607.26410)
- Bigger Whisper, smaller benefit from GPT-4: 17.6% relative gain on base.en, 9.5% small.en, 7.5% medium.en, 1.4% large-v2 — [Cambridge](https://arxiv.org/html/2409.09554)
- Very bad input also fails. KIT's fine-tuned Mistral-7B could not refine the harder test sets and generated "long sequences with repetitions", so the step was switched off there (dev baselines 17.5-31.0 with long-form decoding) — [KIT IWSLT 2024, 2406.16777](https://arxiv.org/html/2406.16777)

**How often correct text is broken**
- Text-only Gemini 2.5 Flash broke 12.8-31.9% of already-correct transcripts when correcting its own draft, and 4.0-18.1% when correcting another recognizer's output. For Russian from GigaAM: 18.1% on synthetic speech, 4.0% on real audiobook speech. Giving it the audio cut this to 1.0-6.9% — [2610.30385](https://arxiv.org/html/2610.30385)
- The same paper shows that total WER hides this: on real Russian speech text-only correction improved WER by 0.48 points while still breaking 4.0% of correct utterances — [2610.30385](https://arxiv.org/html/2610.30385)
- Unconstrained correction broke correct tokens on up to 64% of its edits on financial news; a learned "leave it alone" policy cut that to 35% — [Voice Memory](https://arxiv.org/html/2607.26410)
- Korean call-centre speech, where 83.4% of utterances were already correct: Llama-3.1 fine-tuned to rewrite whole utterances produced 83.29% WER *on the clean utterances* — [2609.09889](https://arxiv.org/html/2609.09889)
- GPT-3.5 on Whisper-tiny: 26.4% of utterances improved, 4.9% worsened, 68.8% unchanged — [2407.21414](https://arxiv.org/html/2407.21414)
- GPT-5.1 on Frisian: 54.9% improved and 7.5% degraded on the private set; edit precision 80.6-83.6%, so roughly one edit in five or six was wrong — [2605.19711](https://arxiv.org/html/2605.19711)

**Meaning, names, numbers, negation**
- Reversed meaning: "the are oul criminals" became "there are no criminals"; the speaker said "they are all criminals". World knowledge injected: "john peter judas" → "john the baptist" — [Apple](https://arxiv.org/html/2405.15216)
- Medical: correct "loss of hair" became "loss of hearing"; "oxyconosol" (for oxiconazole) became "oxycontin", a different drug. The WER split does not register the second case — [2610.30385](https://arxiv.org/html/2610.30385)
- Rare domain words suffer most: text-only self-correction lowered domain-term recall from 69.0 to 66.1 — [2610.30385](https://arxiv.org/html/2610.30385)
- Kazakh: "is this true?" became "is this black?" — [Information 17(7):690](https://www.mdpi.com/2078-2489/17/7/690)
- Names out of domain: conventional correction moved named-entity F1 from 79.5 to 80.9 on VoxPopuli but from 82.5 to 82.0 on LibriSpeech-other — [DARAG, 2410.13198](https://arxiv.org/html/2410.13198)
- Numbers: a static corrector turned a spelled-out amount into "$66.6 million". Same value, but counted as an error — [Voice Memory](https://arxiv.org/html/2607.26410)
- Other failure types with GPT-4o and DeepSeek: refusals, continued writing, empty output, endless repetition, grammar "fixes". A plain prompt took DeepSeek-v2 from 5.06 to 53.10 CER; a three-stage check-and-verify pipeline brought it to 4.69 — [2505.24347](https://arxiv.org/html/2505.24347)

**WER can also overstate harm**
- GPT-4 correction of learner English raised WER from 24.6 to 33.1 yet raised semantic similarity from 92.9 to 94.5 — [2307.09744](https://arxiv.org/html/2307.09744)
- OLMo-7B raised WER from 4.27 to 7.74 on simulated speech errors, yet English→Spanish translation rose slightly (BLEU 47.43 → 48.07, XCOMET 0.9275 → 0.9420) — [AMTA 2026](https://aclanthology.org/2026.amta-research.3.pdf). The errors were text substitutions, not real audio.

### Inferences
- Error rate alone is a poor switch. Better signals are recognizer confidence and disagreement inside the N-best list.
- For an interpreter, the key figure is the share of correct clauses that get broken, plus separate checks for negation, numbers and names. A lower WER alone would not show that the step is safe.
- A wrong but fluent correction is worse for Akovio than a visible recognition error: the project rule is that nothing is invented, and fluent text gives the listener no warning.

### Gaps
- No paper found reports a *rate* of flipped negations or changed numbers caused by correction. Only examples exist.
- The crossover ranges come mainly from English read speech and cloud models. None was found for streaming, clause-length input in the project's languages.

## 3. 1-best or N-best, free rewriting or constrained choice, zero-shot or fine-tuned?

### Takeaway
N-best beats 1-best in direct tests. Constraining the output protects weaker models and unseen recognizers, while strong models do better when free. Fine-tuning is close to mandatory for open models, but it does not remove over-correction by itself; gating by confidence or error detection does most of that work.

### Cited Findings

**1-best or N-best**
- T5-base on LibriSpeech-other: 1-best input made the Transducer worse (6.90 → 7.00), 10-best improved it (→ 6.37). On Whisper: 7.37 → 7.03 against 6.39 — [Cambridge](https://arxiv.org/html/2409.09554)
- GPT-3.5 zero-shot on LibriSpeech-other (baseline 6.90): 1-best 8.25, 3-best 7.01, 5-best 6.64, 10-best 6.69 — [Cambridge](https://arxiv.org/html/2409.09554)
- Order matters: reversing the N-best list raised T5's WER from 2.90 to 3.50 on test-clean — [Cambridge](https://arxiv.org/html/2409.09554)
- Whisper's lists are less varied (3.0 unique hypotheses of 5, against 4.9 for the Transducer on LibriSpeech) and differ more by dropped or added words — [Cambridge](https://arxiv.org/html/2409.09554)
- 1-best can work with a purpose-trained model: Apple's corrector takes only the greedy transcript — [Apple](https://arxiv.org/html/2405.15216)

**Free rewriting or constrained choice**

| Source | Model, setting | Baseline | Free | Choose from list | Free, then nearest list entry |
|---|---|---|---|---|---|
| [Cambridge](https://arxiv.org/html/2409.09554) | GPT-3.5, Whisper, LibriSpeech-other | 7.37 | 7.71 | 7.24 | 7.15 |
| same | GPT-3.5, Whisper, TED | 3.89 | 5.84 | 4.19 | 4.56 |
| same | GPT-4, Whisper, LibriSpeech-other | 7.37 | 6.67 | 7.17 | 6.76 |
| same | T5, trained on Whisper, applied to Whisper TED | 3.89 | 4.56 | 3.64 | n/r |
| same | T5, trained on Whisper, applied to a Transducer, LS-other | 6.90 | 7.72 | 6.65 | n/r |
| [Frisian](https://arxiv.org/html/2605.19711) | GPT-5.1 zero-shot | 13.5 | 10.1 | 12.1 | n/r |
| same | Qwen3-8B zero-shot | 13.5 | 14.4 | 14.7 | n/r |

- Limiting choice to fill-in-the-blank spots where hypotheses disagree (ClozeGER, LLaMA-2-7B) was weaker than free rewriting on WSJ (4.2 → 3.3 against 2.8) but better on LibriSpeech (2.7 → 2.4 against 2.7) — [2405.10025](https://arxiv.org/html/2405.10025)
- Scoring only, no rewriting, in Greek: see section 4.

**Zero-shot or fine-tuned**
- Open 6-7B models on Chinese: zero-shot raised the error about 2-4 times, LoRA brought it back near the baseline — [ASR-EC](https://arxiv.org/html/2412.03075)
- Qwen2.5-7B zero-shot was worse than no correction on CoVoGER's validation set; LoRA improved the test average from 28.7 to 26.8 (TER) — [CoVoGER](https://aclanthology.org/2025.emnlp-main.320.pdf)
- Fine-tuned but over-conservative: Qwen3-8B left 97.3% of Frisian sentences unchanged and gained 0-0.1 points — [2605.19711](https://arxiv.org/html/2605.19711)

**Gating and confidence**
- Fine-tuned LLaMA-3.1-8B on impaired speech, TORGO set unseen in training: naive correction 10.83 → 20.01; correcting only low-confidence words 10.73; confidence scores inside the prompt 10.58. So gating mostly prevented damage rather than adding gain — [2509.25048](https://arxiv.org/html/2509.25048)
- Passing only low-confidence sentences to GPT did not rescue a strong recognizer: Whisper large-v3 2.78 → 2.83 (GPT-3.5), 3.13 (GPT-4) — [2407.21414](https://arxiv.org/html/2407.21414)
- Korean: a small error detector plus span-only edits cut WER on clean utterances from 83.29 to 0.25 (Llama-3.1) and lowered WER on faulty ones from 29.35 to 26.56. A smaller Korean T5 did slightly better (26.27) — [2609.09889](https://arxiv.org/html/2609.09889)
- More context did not help in child dialogue: LLaMA-3.1-8B on Whisper large-turbo gave 37.09 alone, 38.06 with one previous utterance, 37.79 with three — [2505.16212](https://arxiv.org/html/2505.16212)

### Inferences
- If Akovio ever tests this, the order of risk from low to high is: rescoring the recognizer's own alternatives; replacing only low-confidence spans from a closed list; span edits by a trained corrector; free rewriting. Free zero-shot rewriting should not be a candidate.
- Constrained choice cannot invent words but can still pick the wrong alternative, including one without a negation.
- Adding the previous clause as context is not free: it costs latency, and the one direct test showed a loss.

### Gaps
- Whether the project's streaming recognizers expose N-best lists or usable word confidence was not checked here.
- No direct comparison of constrained and free correction was found for a model under 4B other than T5-base.

## 4. What is known for Greek, Russian, Spanish and other non-English languages?

### Takeaway
Evidence is thin and mixed. Spanish improved with a fine-tuned 7B model. Russian improved with weak recognizers but got slightly worse with Whisper large-v3. For Greek, one paper reports small gains from *reranking*, and a commercial team reports that generative correction failed at every checkpoint.

### Cited Findings

| Language | Source | Setup | Before → after | Transfer |
|---|---|---|---|---|
| Russian | [Interspeech 2024, Li et al.](https://www.isca-archive.org/interspeech_2024/li24h_interspeech.pdf) | Qwen1.5-7B LoRA, 1-best, trained only on MMS output (CER) | MMS 11.86→8.10; OWSM 10.85→5.81; Whisper v1 3.77→3.66; v2 3.75→3.59; **v3 3.38→3.58 (worse)** | [T~] |
| Spanish | same | same | MMS 7.51→4.08; OWSM 9.33→6.85; Whisper v1 3.50→2.73; v2 3.18→2.48; v3 3.23→2.48 | [T~] |
| English | same | same | Whisper v3 2.58→1.44 | [T~] |
| Ukrainian | same | same | Whisper v3 **5.06→5.72 (worse)** | [T~] |
| Russian | [2610.30385](https://arxiv.org/html/2610.30385) | Gemini 2.5 Flash, text only, on GigaAM | synthetic 3.95→3.26; real audiobooks 7.29→6.81 | [T-] model; [T+] method |
| Russian | same | Voxtral-Small-24B, text only, on GigaAM | **5.17→6.72; 8.02→8.46 (worse)** | [T+] as a warning: open 24B model |
| Greek | [2509.23550](https://arxiv.org/html/2509.23550) | Greek GPT-2 (12 layers), *reranking* 5-best, medical dictation | Whisper small 30.31→27.38; medium 19.45→18.23; large-v2 14.90→14.69 (its CER rose 8.45→8.66) | [T+] tiny model, Greek, cannot invent words |
| Greek/English | [Sophea, 2609.13498](https://arxiv.org/html/2609.13498) | character-level corrector, "low hundreds of millions" of parameters | "corrected some errors and invented others; net quality regressed at every checkpoint"; numbers not reported | [T+] closest published case |
| Greek/English | same | corrector that also hears the audio, with an over-correction guard | also regressed at every checkpoint | [T+] |
| Spanish | [G-SPIN, 2606.24889](https://arxiv.org/html/2606.24889) | phonetic candidates, then an LLM chooses | 47→34 | [T-] baseline far too weak to compare |

(The text-only GigaAM results are computed from the paper's baseline WER and its reported change in points.)

- Both Russian text-only Voxtral results are net losses, and its English medical result is too (17.03 → 17.89) — [2610.30385](https://arxiv.org/html/2610.30385)
- CoVoGER's main tables cover 14 languages for recognition; Russian, Spanish and Greek are not among them — [CoVoGER](https://aclanthology.org/2025.emnlp-main.320.pdf)
- Its fine-tuned Qwen2.5-7B still hallucinated whole sentences: 0.2-1.2% for most Latin-script languages, 3.6% Japanese, 4.6% Arabic, 6.7% Persian, 11.3% Tamil — [CoVoGER](https://aclanthology.org/2025.emnlp-main.320.pdf)
- Chinese, Qwen3-235B with a direct prompt: gains on Chinese, but English got worse with Whisper large-v3 (1.75/4.23 → 2.30/4.94) — [2509.15095](https://arxiv.org/html/2509.15095)

**Effect on translation**
- KIT, fine-tuned Mistral-7B on N-best before NLLB 3.3B, English source: WER 3.1 → 2.8, COMET 77.87 → 78.32 on TED talks; WER 11.3 → 10.6, COMET 75.67 → 77.59 on accented scientific talks — [2406.16777](https://arxiv.org/html/2406.16777) [T~]
- Dysarthric speech at about 113% WER: 70B-class models improved downstream translation with almost no WER gain; OLMo-7B did not do so reliably — [AMTA 2026](https://aclanthology.org/2026.amta-research.3.pdf) [T-]

### Inferences
- The Russian result repeats the English pattern: help for weak recognizers, slight harm for a strong one.
- The large CER drops in the Interspeech 2024 paper probably include punctuation and formatting, because the authors list those among the corrections. They should not be read as pure word-recognition gains.
- Greek GPT-2 reranking is the most transferable positive result in the project's languages, and its gain shrinks to 0.21 points on the strongest recognizer.

### Gaps
- No paper with before/after figures was found for generative correction of Greek. Sophea gives a verdict without numbers.
- No Spanish result was found for a model under 4B, and no Russian one.
- The Interspeech 2024 test set is 300 sentences per language; significance is not reported.

## 5. Do gains survive an unseen recognizer or domain, and is contamination discussed?

### Takeaway
Often they do not. A corrector trained on one recognizer or domain can make another worse unless its output is constrained. Contamination of LibriSpeech and Common Voice is well documented, but its measured effect on error rates is small; the real gap between large and small models is not explained by it.

### Cited Findings

**Unseen recognizer**
- T5-base trained on Whisper output, applied to a Transducer: free 2.79/6.90 → 3.86/7.72 (worse), constrained → 2.62/6.65 — [Cambridge](https://arxiv.org/html/2409.09554)
- Apple's model carried over from its CTC training source to Whisper-base, Whisper-small, Conformer and QuartzNet without retraining, with gains each time. Its training mixed several synthetic voices and real errors — [Apple](https://arxiv.org/html/2405.15216)
- Qwen1.5-7B trained only on MMS output helped Spanish on all five recognizers but hurt Russian on Whisper v3, and did badly for several low-resource languages — [Interspeech 2024](https://www.isca-archive.org/interspeech_2024/li24h_interspeech.pdf)

**Unseen domain**
- Conventional fine-tuned correction gave at most about 10% relative gain out of domain and was sometimes negative (on TED: trained on VoxPopuli 9.9 → 10.2, trained on SPGI 10.4 → 10.8). Synthetic target-domain data plus a name list (DARAG) gave about 9-33% — [DARAG](https://arxiv.org/html/2410.13198)
- T5-base trained on LibriSpeech/Whisper, free output: TED 3.89 → 4.56, Artie 9.03 → 9.16; constrained: 3.64 and 8.14 — [Cambridge](https://arxiv.org/html/2409.09554)
- Prompts do not transfer either: a prompt evolved on CHiME-4 gave 14.75 on WSJ, where the plain prompt gave 3.67 — [2407.16370](https://arxiv.org/html/2407.16370)

**Contamination**
- About two-thirds of LibriSpeech dev/test utterances (6,873 of 11,126) and about one-third of Common Voice English dev/test utterances (10,388 of 32,796) appear in the Pile. LLM-based recognizers built with and without the leak differed only subtly in error rate but gave leaked sentences much higher probability — [Samsung, 2505.22251](https://arxiv.org/html/2505.22251). This tested LLM-based recognition, not correction.
- In a "which sentence is from the test set" quiz GPT-4 scored 0.33 on LibriSpeech and 0.22 on TED, against 0.02 and 0.09 on two restricted sets; higher means more contamination (the table does not state the unit) — [Cambridge](https://arxiv.org/html/2409.09554)
- On a Frisian set with unpublished text GPT-5.1 still improved 21.1 → 13.8, so memorisation does not explain its gain; Qwen3-8B barely moved there too (21.1 → 20.8 at best) — [2605.19711](https://arxiv.org/html/2605.19711)
- The GenSEC organisers prepared non-public test sets for this reason — [GenSEC](https://arxiv.org/html/2409.09785)

### Inferences
- A corrector for Akovio would have to be trained on the errors of the exact recognizer shipped, per language, and retested whenever that recognizer changes. With four languages this is a recurring cost.
- Any in-house test needs private, freshly recorded speech. LibriSpeech, Common Voice and FLEURS text may be known to the models.
- Overall reading for the project: published evidence does **not** support adding a small general LLM that freely rewrites recognized text. It supports, at most, an experiment with reranking or confidence-gated span edits, judged against "no correction" by broken-clause rate and final translation quality. A better recognizer is the safer first investment, since the benefit of correction shrinks as the recognizer improves.

### Gaps
- No study was found that trains on one streaming recognizer and tests on another with partial, clause-length output.
- Contamination of the small open models (Qwen, Gemma, Llama) with Russian, Spanish or Greek test texts was not found in the literature.
- Vendor or preprint status: Sophea and several 2026 arXiv papers are not confirmed as peer-reviewed, and their results were not independently reproduced.
