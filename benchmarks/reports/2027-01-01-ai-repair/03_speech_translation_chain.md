# Recognition errors in speech translation pipelines: where in the chain repair works best

Accessed 2027-01-01. Numbers come from the papers' tables unless marked as inference. "PDF read" = text extracted from the PDF and checked directly; other papers were read through an automated page summary of the HTML version, so re-check a number before publishing it. None of the work found tests Greek, a phone, or our exact chain.

## How much do recognition errors damage translation, and which errors matter most?

### Takeaway
At 11% word error rate (WER), an older translator lost about a quarter of its BLEU. Names are the clearest recognition-caused failure (about 40% correct). Standard metrics barely notice wrong names and numbers, and no study was found that measures negation errors through translation.

### Cited Findings
- English→Italian TED, ASR WER 11.0%: translating ASR output instead of clean text gives a 26% relative BLEU drop (22% ignoring punctuation). PDF read — [Di Gangi et al. 2019](https://arxiv.org/pdf/1910.10238v1.pdf)
- Each WER point adds about 0.61 points of translation edit rate for a neural translator; overall loss 5.4 BLEU. Substitutions hurt it most (0.680), then insertions (0.559), then deletions (0.428). One test set, 2017-era models — [Ruiz et al.](https://ar5iv.arxiv.org/html/1904.10997)
- English→French, old phrase-based translator: substituted function words had the largest coefficient (0.718), above substituted content words (0.610). For deletions the order reverses: content words 0.632, function words 0.551. WER alone is called a poor indicator of translation quality. The measure counts edits, not severity of meaning change. PDF read — [Ruiz & Federico 2014](https://aclanthology.org/2014.amta-researchers.20.pdf)
- Names and numbers, English→Spanish cascade: person names 40.6% correct (recognition 40.2%; translation from a correct transcript 93.8%), numbers 80.0% (recognition 92.3%; translation from a correct transcript 88.2%), dates 73.7% (90.6%; 79.0%). So names fail in recognition, while numbers and dates fail in both stages — [Gaido et al. 2021](https://ar5iv.labs.arxiv.org/html/2109.07439)
- BLEU, TER and COMET are described as relatively insensitive to errors in names and numbers (seen in search extract, full text not read) — [Gaido et al. 2022](https://arxiv.org/pdf/2205.06755)
- Modern cascades: recognizers often hallucinate under noise, and the LLM translator, which cannot hear the audio, propagates or amplifies the error. Babble noise is extreme for every system tested (at least 38 points on the paper's noise-gap metric). PDF read — [Hearing to Translate, TACL 2026](https://aclanthology.org/2026.tacl-1.89.pdf)
- Same paper, human error labels: overtranslation (added content) is 8.9% of cascade errors versus 4.2% for non-LLM speech translation models. PDF read — [Hearing to Translate](https://aclanthology.org/2026.tacl-1.89.pdf)
- IWSLT 2026, English→German, 4B LLM translator, streaming recognizer with WER about 6.5%: COMET 95.11 from true text, 92.14 from streaming ASR with offline translation, 91.36 with streaming translation too. PDF read — [NVIDIA NeMo, IWSLT 2026](https://aclanthology.org/2026.iwslt-1.23.pdf)
- Human ratings of 112 Japanese transcripts with one error each: inside the most severe tier, negation is rated above dates, proper nouns and conditions. Character error rate and BERTScore did not follow human severity. Transcripts only, not translation; abstract-level reading — [Yamaoka & Choi, Dec 2026](https://alphaxiv.org/abs/2612.44355v1)

### Inferences
- With a good recognizer and a modern translator the average loss is a few COMET points. The danger is concentrated in rare words and low-quality audio.
- Judge any repair layer on names, numbers and negation counted separately. An average COMET gain can hide a changed number.

### Gaps
- Negation through recognition and translation: no measurement found.
- Greek or Russian source speech: not found.

## Does correcting the transcript before translation help, for which model sizes, and when does it hurt?

### Takeaway
Large models (70B+) help without training. A 7–8B model needs task training, and even then the result is mixed; untrained it adds word errors. Correction fails exactly where the audio is bad. Nothing below 3B was found tested for this step.

### Cited Findings
**AMTA 2026 paper, now read in full (PDF text extracted)** — [Pasion et al.](https://aclanthology.org/2026.amta-research.3.pdf)
- Setup: zero-shot correction, one fixed prompt, one sentence at a time. Correctors OLMo-3-7B, LLaMA-3.3-70B, Qwen3-235B. Translator NLLB-200 600M. English→Spanish, Ukrainian, Khmer.
- Word errors, simulated "r" impediment, Spanish set (baseline WER 4.27): 7B raises it to 7.74; 70B lowers it to 3.08; 235B to 1.80. The 7B model raised WER on all four datasets.
- Translation of that set into Spanish (BLEU / XCOMET): uncorrected 47.43 / 0.9275; 7B 48.07 / 0.9420; 70B 50.78 / 0.9565; 235B 51.22 / 0.9632; clean text 52.73 / 0.9690.
- Real dysarthric speech (WER 113%), Spanish XCOMET: uncorrected 0.7677; 7B 0.7645; 70B 0.7716; 235B 0.7739; clean 0.9388. Correction recovers almost none of the gap.
- Limits: the clearer result uses simulated text substitutions, not real recognizer output; the authors cannot exclude that the models saw the test sentences in training.
- Note for the writer: the abstract says small models cannot do this reliably, but the 7B model still raised XCOMET on all three simulated sets while adding word errors. It did not uniformly make translation worse.

**Other evidence**
- Mistral-7B trained to rewrite the 5-best list: WER 3.1→2.8 (TED) and 11.3→10.6 (ACL talks). Translation COMET 77.87→78.32 and 75.67→77.59. On noisy sets (baseline WER 26–38% on two of them) it could not repair the list and produced long repetitions, so the team skipped LLM refinement there — [KIT, IWSLT 2024](https://arxiv.org/html/2406.16777v1)
- Llama-3-8B trained to fuse four recognizers' outputs: WER got worse than the best single system (16.62→17.03; 9.71→10.77), yet translation improved (COMET 82.05→83.07 on ACL 60/60). The transcript with the lowest WER gave worse translation, attributed to punctuation and casing — [KIT, IWSLT 2025](https://arxiv.org/html/2505.13036v1)
- LLaMA-3.1-8B with context: WER rose 14.71→19.16 after refinement, while average COMET over five directions rose 78.73→79.29 — [DoCIA 2025](https://arxiv.org/html/2504.05122)
- Without training, GPT-3.5 raised WER from 10.65 to 12.67 and Mistral-12B from 11.25 to 16.03 — [Joint refinement, 2025](https://arxiv.org/html/2501.15090v1)
- 14-language benchmark, Qwen2.5-7B trained for correction on Whisper-large output: average transcript error 28.7→26.8, but worse for Arabic, Welsh, Estonian, Persian, Japanese and Latvian. Zero-shot 7B is poor at transcript correction because it over-corrects. Going from 7B to 3B noticeably degrades results (28.2→29.7 in the multi-task setting). Some trained models fell below the uncorrected baseline; hallucination is named as a possible cause. PDF read — [CoVoGER, EMNLP 2025](https://aclanthology.org/anthology-files/pdf/emnlp/2025.emnlp-main.320.pdf)
- Giving an 8B corrector word confidence limits the harm. TORGO WER: recognizer 10.83%, plain LLM 20.01%, LLM with confidence 10.58%. On another set plain correction was slightly better (4.69% vs 4.95%). Disordered English speech, no translation — [Confidence-guided correction, 2025](https://arxiv.org/html/2509.25048)
- Different task, a useful analogy: a small ByT5 model fixing typos before translation helped on synthetic noise, cost about 0.5 COMET on clean text, and lowered scores on real social-media text for all models reported — [Peters & Martins](https://arxiv.org/html/2403.03923v2)

### Inferences
- WER and translation quality can move in opposite directions. Test correction by the final translation and by critical facts, never by WER alone.
- Part of the gain from "correction" is probably punctuation and casing, which a much smaller and safer component could supply.
- A phone-sized (about 0.5–3B) free-form corrector is unsupported by this evidence, and the trend with size is unfavourable.

### Gaps
- No results below 3B for correction before translation, and none for Greek, Russian or Spanish transcripts.
- No paper reported how often correction changes a correct name, number or negation.

## Do translators trained on noisy recognizer output, or given N-best lists or confidence, do better?

### Takeaway
Yes, this is the best-supported option for a small translator: 2–6 BLEU on noisy input with little or no loss on clean text if clean data stays in the mix. It mostly repairs small words and punctuation, not wrong content words. N-best input also helps, but the large gains come from 7–13B models.

### Cited Findings
- Fine-tuning a standard Transformer on real ASR output plus clean text: noisy BLEU 25.9→28.2, clean 34.9→35.0. Noisy data alone lowered clean BLEU to 34.0. In blind comparison the robust model won 21.7% and the baseline 10.5%, with about 68% ties. Errors on content words that change meaning were generally not recovered. PDF read — [Di Gangi et al. 2019](https://arxiv.org/pdf/1910.10238v1.pdf)
- Generating realistic ASR-like noise for training: +2.6 and +1.8 BLEU (CoVoST-2 English→German / Chinese), +6.3 and +3.8 (MSLT German / Chinese), and +4.5 on output of a different recognizer. Random word noise did not help. Clean text lost at most 0.9 BLEU. Too much noise hurts. The running text swaps the two MSLT figures; these follow its Table 6. PDF read — [2021 study](https://arxiv.org/pdf/2103.13610)
- Typos, not ASR errors: conventional models of 74–235M parameters became far more robust after noise fine-tuning (COMET slope on swapped letters −72.97→−2.14), but about half of clean sentences got slightly worse — [Peters & Martins](https://arxiv.org/html/2403.03923v2)
- Several recognizer candidates fed to an mBART translator: BLEU 36.8→37.8, no added parameters. Without word alignment between candidates the gain was only 0.1. The best translation came from the top candidate only 45% of the time. PDF read — [Min et al. 2025](https://arxiv.org/pdf/2502.00377)
- GenTranslate (LLaMA-2 13B rewriting 5-best *translations*): cascade average 31.9→34.0 BLEU on FLEURS into English. Feeding *ASR* N-best straight to an LLM for German→English gave 36.8 (LLaMA-2-7B) to 40.6 (ALMA-7B), against 39.7 for the plain cascade. The authors speculate that long lists add miscorrection and hallucination — [GenTranslate, ACL 2024](https://arxiv.org/html/2402.06894v1)
- Two independent noisy sources (original plus human interpreter) beat either one at similar noise levels: 26.50 BLEU vs 23.58 and 23.23. It needs a second audio stream — [Macháček et al. 2023](https://ar5iv.labs.arxiv.org/html/2305.16894)

### Inferences
- Noise training adds no model, memory or delay at run time, which fits a phone. It should use real errors from our own recognizer.
- It is not a cure for wrong names or nouns. Those need an uncertainty signal.

### Gaps
- No controlled test of noise training on a current small translator (for example NLLB-600M or OPUS-MT) with Whisper-class output.
- No paper found that passes word confidence to the *translator*; only to a transcript corrector.

## Does repairing the translation afterwards help, and is it safe with a small model?

### Takeaway
It helps when the editor is a trained 7–13B model and the original translation is mediocre. It harms good translations, and small untrained models over-edit. Seeing both source and translation is better than translation alone, but without audio the editor still cannot know what was said.

### Cited Findings
- Mistral-7B document-level post-editing: COMET 78.98→79.63 (TED), 77.25→78.64 (ACL). Skipped on the very noisy sets — [KIT, IWSLT 2024](https://arxiv.org/html/2406.16777v1)
- Tower-13B trained on source+translation, sentence by sentence: COMET 83.07→83.31, chrF2 68.0→69.6 — [KIT, IWSLT 2025](https://arxiv.org/html/2505.13036v1)
- Repairing transcript and translation together beats repairing the translation only by 0.98–2.50 BLEU (trained Mistral-12B); COMET is similar. Untrained GPT-3.5 editing translation only lowered BLEU 29.40→27.00 — [Joint refinement, 2025](https://arxiv.org/html/2501.15090v1)
- Smallest model found: Qwen2.5-0.5B trained on up to 1.84M human-annotated segments to score and fix. On segments it chose to edit, COMET rose for 5 of 8 language pairs and fell for 3, including English→Spanish (−15.64 BLEU, −0.18 COMET), where the original was already strong. It still edited about 22% of translations that needed nothing. Untrained GPT-5.4 and Gemini 3.1 Pro lost BLEU on 6 of 8 pairs. Written translation, not speech. PDF read — [Predict and Fix, AMTA 2026](https://aclanthology.org/2026.amta-research.5.pdf)
- LLaMA-3-8B editing one sentence at a time scored below the unedited translation against human post-edits (COMET 0.82 vs 0.85); with the whole document as context it fell to 0.61. PDF read — [Kim & Kim 2026](https://arxiv.org/pdf/2601.19410)
- WMT 2025: asking a 9B model to replace only marked error spans changed COMET by −0.0108; choosing the best among several models' translations gave +0.0201 — [WMT25 submission](https://arxiv.org/html/2511.13884v1)

### Inferences
- A post-editor works on fluent text, so it tends to hide the traces of a recognition error. For this product that is the worst place for a free-form small model.
- The useful small-model role is scoring or flagging, not rewriting.

### Gaps
- No small-model post-editing result on speech input.

## Has anyone repaired in English on a pivot route, and what is lost?

### Takeaway
No study was found that corrects recognition errors inside the English middle step. Pivoting itself can be competitive on clean text, but the one noisy-speech comparison found favours direct translation once recognition is decent.

### Cited Findings
- Bhojpuri speech→Hindi: direct 25.59 BLEU, through English 21.62 with Whisper-large-v3. With the weaker recognizer both routes were unusable (BLEU 0.00), although the pivot had slightly higher chrF and COMET. WER was not measured. Hindi and Bhojpuri are close relatives, which favours direct. PDF read — [IWSLT 2026 low-resource](https://aclanthology.org/2026.iwslt-1.6.pdf)
- Clean text: linguists consistently preferred English-pivot translations over multilingual models of similar size; COMET ranking depended on domain and language family (abstract only) — [EAMT 2022](https://aclanthology.org/2022.eamt-1.26)

### Inferences
- Repair in English is attractive because small models know English best, but by then the sound-alike evidence of the source language is gone. A Greek word misheard as another Greek word becomes a valid, unrelated English word.
- English also drops distinctions needed in Russian, Greek and Spanish (formal/informal "you", grammatical gender). An English-side editor cannot restore them without the source.
- If English is used as the middle step, limit it to checks (does the number, name or negation match the source transcript?) rather than rewriting.

### Gaps
- No Greek→Russian, Greek→Spanish or Russian→Spanish comparison with recognizer output.
- The size of the gender and formality loss was not researched here.

## Do previous sentences help repair recognition errors, and what goes wrong?

### Takeaway
A short window (about 3 sentences) helps large or trained models a little. Small models benefit least and are easily derailed by long or wrong context.

### Cited Findings
- Three neighbouring sentences add 0.29–0.64 BLEU for a trained 12B model; more than three adds nothing; shuffled context lowers BLEU from 32.43 to about 31.3–31.7. "Neighbouring" may include later sentences, which a live system does not have — [Joint refinement, 2025](https://arxiv.org/html/2501.15090v1)
- DoCIA uses three recent plus three retrieved segments. Dropping its edit-size guard (keep the draft when the rewrite differs too much, similarity below 0.7) cost about 1 COMET point, more than dropping either kind of context — [DoCIA 2025](https://arxiv.org/html/2504.05122)
- Short background notes given to Llama-3-70B added 2.8–5.6 BLEU (+2.76 English→Russian, +3.77 English→Spanish). The 8B model showed no consistent benefit. The 70B model fixed some misheard names that NLLB copied through, shown only as hand-picked examples — [Koshkin et al. 2024](https://arxiv.org/html/2406.13476v1)
- With document context, LLaMA-3-8B rewrote completely or produced unrelated text in about half of cases, versus 1–3% without it. PDF read — [Kim & Kim 2026](https://arxiv.org/pdf/2601.19410)

### Inferences
- A wrong earlier sentence can push later ones toward the same mistake. Pass only confident earlier text, and keep it short.
- A user-supplied topic or name list is a safer form of context than the model's own past output.

### Gaps
- No study found that measures contamination from an earlier misrecognized sentence.

## Do simultaneous interpretation systems use a correction step, and what does it cost in latency?

### Takeaway
None of the simultaneous systems checked describes a separate LLM correction step. They spend the time budget on a better streaming recognizer, a little more look-ahead and stable output. Correction and post-editing were found in offline entries, and their delay on a phone is not reported.

### Cited Findings
- NVIDIA's IWSLT 2026 entry has no correction step: streaming recognizer (0.6B) plus LLM translator. Unstable partial text is held back until successive updates agree, and the prompt tells the translator not to infer missing content and to preserve numbers and names. PDF read — [NeMo, IWSLT 2026](https://aclanthology.org/2026.iwslt-1.23.pdf)
- In that system, going from about 1.85 s to 3.19 s latency (English→German) raised COMET 91.36→91.82 and lowered WER 6.51→6.35. Feeding the recognizer a phrase list from the talk's paper cut WER 7.90→7.67 with little change in latency. PDF read — [NeMo, IWSLT 2026](https://aclanthology.org/2026.iwslt-1.23.pdf)
- BeaverTalk and CUNI (IWSLT 2025) are recognizer+LLM cascades; the search extracts show no correction step (full papers not read). BeaverTalk reports latency of 1.8 s and 3.3 s — [BeaverTalk](https://arxiv.org/pdf/2505.24016), [CUNI](https://arxiv.org/html/2506.17077v1)
- Cost of a 7B corrector on the authors' hardware: real-time factor 0.12 on top of 0.34 for Whisper-large, so about 0.12 s per second of speech. PDF read — [CoVoGER](https://aclanthology.org/anthology-files/pdf/emnlp/2025.emnlp-main.320.pdf)
- Post-editing one segment took 1.77 s with GPT-4o-mini and 42.94 s with a local Qwen2.5-32B; not a like-for-like comparison. PDF read — [Kim & Kim 2026](https://arxiv.org/pdf/2601.19410)
- DoCIA gives no latency figures and notes that several LLM calls per segment increase delay — [DoCIA 2025](https://arxiv.org/html/2504.05122)

### Inferences
- With a 2–3 s lag, a second generative pass competes with look-ahead audio, which has measured (small) benefits.

### Gaps
- Phone latency for any correction step: not reported anywhere found. Must be measured.
- This is a sample of IWSLT entries, not a full census.

## Where in the chain does repair work best? (synthesis)

### Takeaway
For an offline phone app the evidence favours, in order: a better recognizer with name biasing, a translator trained on recognizer errors, uncertainty passed forward so the voice can hedge, and only then guarded, selective correction. A free-form small LLM rewriting every clause is the weakest-supported option.

### Cited Findings

| Place of repair | Measured gain | Smallest model with a gain | Main failure | Source |
|---|---|---|---|---|
| Before translation, LLM rewrite | +0.45 to +1.9 COMET (trained 7B) | 7B; 3B weaker than 7B | More word errors; repetition on noisy audio | [KIT 2024](https://arxiv.org/html/2406.16777v1), [AMTA 2026](https://aclanthology.org/2026.amta-research.3.pdf) |
| During: translator trained on ASR noise | +1.8 to +6.3 BLEU on noisy input | Ordinary Transformer translator | Wrong content words stay wrong | [2019](https://arxiv.org/pdf/1910.10238v1.pdf), [2021](https://arxiv.org/pdf/2103.13610) |
| During: several ASR candidates | +1.0 BLEU | mBART | Needs word alignment | [Min 2025](https://arxiv.org/pdf/2502.00377) |
| After: post-editing | +0.24 to +1.4 COMET (trained 7–13B) | 0.5B, mixed by language, written text only | Over-editing of good output | [KIT 2025](https://arxiv.org/html/2505.13036v1), [AMTA 2026](https://aclanthology.org/2026.amta-research.5.pdf) |
| In English on a pivot route | Not reported | Not reported | Source evidence already lost (inference) | none found |

- Confidence estimation for speech translation was proposed partly so an interactive system can tell when a turn is uncertain and ask for a repeat (search extract) — [Besacier et al. 2014](https://aclanthology.org/www.mt-archive.info/10/IWSLT-2014-Besacier.pdf)
- It is imperfect: word-level good/bad labelling of translated words reached an F-measure of about 60%. Translation features mattered most; recognizer features added complementary information — [Le et al. 2016](https://ar5iv.labs.arxiv.org/html/1609.06049)

### Inferences
- Gains in the table come from different languages, metrics and baselines. They cannot be ranked by size.
- The owner's worry that an AI layer may make things worse is supported: several papers show 7–8B models adding word errors or damaging good translations.
- Guards worth testing: touch only low-confidence words; choose among the recognizer's own candidates instead of writing freely; reject large rewrites; never change numbers, negation or names without support in the candidates; on very poor audio skip repair and say "not sure".
- Suggested experiment, same audio through four variants: no repair; noise-trained translator; candidate selection; small LLM rewrite. Score final translation, changed numbers/negation/names, sentences made worse, and delay on the phone.

### Gaps
- No study compares all these places of repair on the same data.
- No study measures "fluent but wrong" against "honest not sure" for listeners.
