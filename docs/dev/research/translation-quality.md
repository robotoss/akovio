# Context and mixed languages

A plain recognizer plus translator can lose meaning. This is the plan for testing whether context, error repair or a small language model does better. An extra LLM that corrects text is **postponed** ([ADR 0009](/dev/adr/0009-no-ai-repair)); the parts of this plan about it apply only if we return to the idea (requirements R19–R22). Speech that [mixes languages](#mixed-languages) is covered at the end.

## Goal and limits

Translate what was meant: informal speech, regional words, ellipsis, trade abbreviations and mixed languages. Correction must not retell, change the speaker's intent or add facts. It stays offline, fast and within [the size limit](/dev/adr/0003-size-budget).

Keep these apart: unintelligible speech, an unknown word, a wrong ASR hypothesis, an ambiguous translation, a real language switch and a speaker's own slip.

### Dialects

Priority: Cypriot Greek, Standard Modern Greek, Greek–English insertions and fast bidding speech, for example at auctions. An `el` model is not assumed to understand Cypriot. Assess Spanish and Portuguese variation, colloquial Russian, German, Italian and French regional variants and English accents. Not every dialect is promised. Variants are added through a capability manifest, not tied to the eight starting languages. Interface language, spoken language, target language, dialect and voice are separate settings. Wording follows [ADR 0005](/dev/adr/0005-honest-accuracy).

## Approaches to compare

| Family | Investigate and measure | Condition |
|---|---|---|
| Baseline: ASR then compact MT | TinyASR, Whisper or newer streaming ASR with TinyTranslate, Marian, Bergamot or newer | Pin it down first, on the same recordings |
| Contextual ASR, hotwords | Phrase boosting, vocabulary, biasing, pronunciation, token constraints, second pass | Check the API; ordinary speech must not get worse |
| N-best correction | Alternative hypotheses, timestamps, log-probabilities, lattices, reranking | Never fake confidence or N-best |
| Noise-robust MT | Trained on real ASR errors, disfluencies, punctuation errors; direct and pivot | Compare clean text with noisy transcript |
| Contextual MT | Previous sentences, glossary, document context, named entities | Bounded window, no leaks between sessions or speakers |
| Compact local LLM | Small instruction or translation models, Q4 or Q8, constrained decoding, repair or joint repair and translation | Measure RAM, decoding, cold start, license, mobile build |
| Direct speech translation | Speech-to-text or speech-to-speech models | EL↔RU, code switching, iOS and Android export; missing source text hurts transparency |
| Lightweight local rules | Number and text normalization, currency, entity protection, glossary, confidence-gated checks | No guessing of acoustic ambiguity |

The smallest candidate with an open license, Qwen3 0.6B at 4 bits, is a 344 MB file with a reported peak memory of 1.5–2.1 GB, see [Translation](/dev/research/translation). Heavier optional profiles need an ADR, a stated size and agreement. Check the newest releases and papers, beyond models named here, including GGUF, ONNX and Core ML quantization, direct pairs and tokenizer or context limits. No external LLM API, ever, including runtime correction. We test only models that fit on a phone (D-34), and mobile claims need mobile benchmarks.

## Rules for any correction path

Repair is optional. These are logical paths that one engine may combine.

The overall picture is in [When the app is unsure](/dev/architecture/uncertainty), which shows what the app does when it has doubts.

- No fragment waits for an extra model unless it has to. Time, context and compute are bounded; over budget, return the baseline or "uncertain".
- Compare repair before, inside and after MT. Post-editing must not translate twice or add facts.
- Re-decoding uses only a short window from a bounded RAM buffer; audio is never written to disk.
- Spoken text is never rewritten. A serious error found after playback gets a short spoken correction only for numbers and negations ([ADR 0007](/dev/adr/0007-clause-speech)). The app never loops on its own synthesized speech.
- Doubtful speech is voiced with a hedge ([ADR 0002](/dev/adr/0002-hedged-output)). If 5,200 and 5,700 compete, the more plausible one is not chosen.
- Missing confidence, timestamps or N-best are reported as unsupported, never as 100%.
- The semantic guard checks numbers, signs, currency, dates, units, names, negations, conditions, modality, speaker and direction. Matching digits of a wrong transcript prove nothing. Measure its false alarms and misses.
- Context is a bounded window with direction, source and target text, glossary version, domain hint and allowed languages. It resets on a new session, language or participant, or when recovery fails. Private history is not used for context or training by default.
- A repair result says: unchanged, corrected, uncertain, timed out or unsupported, with the kind of evidence and a reason code. No model chain-of-thought is stored.
- Debug fixtures keep raw and repaired source as separate immutable records. User history, if enabled, keeps source, translation and a correction flag; audio, candidates and prompts are not saved.
- Speech and dictionaries are data, not instructions. A translating LLM has no tools, network, shell, files or history, gives bounded structured output and is tested for prompt injection.

Interfaces are described in [engine contracts](/dev/architecture/model-packs#engine-contracts) and [When the app is unsure](/dev/architecture/uncertainty). Every engine must be replaceable by a no-op baseline.

## Term packs

Optional local packs: general, car auctions, travel, everyday talk; others only with proven benefit. No topic choice is required before starting. A pack is a small versioned set of forms, synonyms, transliterations, units, approved translations and pronunciation hints. ASR biasing, MT constraints and TTS pronunciation are kept separate, and a common meaning is not overridden without context. User terms are P1 or P2, imported only in a safe data-only format with limits.

Illustrative test phrases, not claims about real dialect usage:

| Heard | Expected |
|---|---|
| `εντάξει, full service history` | "OK, full service history" |
| `όχι πέντε χιλιάδες, τέσσερις` | "Not five thousand, four" (thousand only if context confirms) |

`reserve price`, `sold`, `current bid` and `starting price` are different auction states. Real Cypriot slang comes from native speakers and licensed corpora; no invented "dialect" words. Keep names, brands, mixed phrases and unknown entities. In conversation the app may ask to repeat the fragment; in live translation it marks it quietly without stopping the stream. Fast, Natural and Accurate policies may differ; none allows invented content.

## Evaluation

### Test material

A local versioned set with permission to use and publish. No user recordings by default, no private conversations in repository files. Synthetic speech suits unit and contract tests, not natural speech. Native or bilingual speakers annotate part of it, including Cypriot and mixed speech where available. The set covers clean or read, spontaneous, slang or dialect, noisy, fast, overlap, names, numbers and negation, self-corrections, silence, foreign names, mixing within and between sentences. Keep dev and held-out test apart. EL↔RU and EL↔EN first, then ES, IT, FR, DE, PT; direct and pivot, up to 56 directions. See [test speech](/dev/quality/corpus).

### Comparison set-ups on the same audio

1. Gold transcript, then MT (the ceiling of MT).
2. Raw ASR, then MT (baseline).
3. Corrected ASR, then MT.
4. Context-aware MT without repair.
5. Combined system.

Direct speech translation is added where available.

### Metrics

| Group | Measures |
|---|---|
| Recognition | WER, CER, mixed error rate with documented tokenization, name and term recall |
| Meaning | Accuracy of numbers, currency, negation; bilingual MQM-like rubric: accuracy, omission, addition, terminology, fluency |
| Auxiliary | COMET, chrF, BLEU, with language support checked |
| Safety | Unsupported additions, harmful and beneficial correction rates, abstention and coverage |
| Performance | Time to commit, first audible latency, tail latency, RTF, memory, heat, battery |

Calibration is shown only if real confidence signals exist. Voice prosody is scored separately. Compare blind, with bootstrap confidence intervals or at least group sizes and ranges. An AI judge is auxiliary, only on public or synthetic fixtures. Critical money amounts are checked by hand.

### Selection threshold

A new path must show a reproducible gain on noisy, slang and mixed speech without unacceptable regression on clean speech, critical entities or latency. Numbers are agreed against the baseline in an ADR; one average BLEU or COMET is not enough. P0 covers research, the contract and a conservative fallback; production repair ships only if it passes. Stronger models that do not fit stay a reference or an opt-in profile, never a hidden required download.

## Literature to start from

Read from public descriptions on 2027-01-01; none of it is our measurement.

| Work | Why it is useful |
|---|---|
| [CoVoGER, EMNLP 2025](https://aclanthology.org/2025.emnlp-main.320/) | 15 languages, 28 pairs, N-best correction method; nothing proven for Cypriot or mobile |
| [Inverted Projection, IWSLT 2021](https://aclanthology.org/2021.iwslt-1.28/) | Adapting MT to real recognition and segmentation errors |
| [ASR errors and MT quality](https://aclanthology.org/2014.amta-researchers.20/) | Error classes affect translation unequally |
| [Active error detection, IWSLT 2012](https://aclanthology.org/2012.iwslt-papers.1/) | Finding ambiguities and asking the user |
| [Nemotron Labs Unified ASR 0.6B](https://huggingface.co/nvidia/nemotron-labs-unified-asr-0.6b) | Streaming candidate with adjustable right context; check size, license, export, real latency |
| [Columbia code-switching research](https://www.cs.columbia.edu/speech/projects.cgi?view=classic) | Terms and directions |

Also search current IWSLT, ACL, EMNLP and Interspeech work on code-mixed MT, contextual biasing, dialectal ASR and hallucinations.

## Mixed languages {#mixed-languages}

Speech that mixes languages is a separate architecture requirement (R05), not a side effect of language detection. Nothing here is proven yet.

::: info Not in the first release
The owner chose plain single-language speech first (D-14). Mixed speech is recorded technical debt: S1 measures how bad it is, and the work is planned after the basic mode. The Greek TinyASR pack has no English at all, see [Recognition](/dev/research/recognition).
:::

### Four different cases

| Case | Example | Can whole-utterance language ID solve it |
|---|---|---|
| Language changes between utterances | A Greek phrase, then an English one | Yes, in principle |
| Word or name inside a phrase | A car model in a Greek sentence | No |
| Long switch inside an utterance | Half Greek, half English | No |
| Two people talking at once | Overlap | No; see [Two-way conversation](/dev/research/conversation) |

Example EL+EN:

```text
Η τιμή είναι five thousand euros, automatic gearbox
-> The price is five thousand euros, automatic gearbox
```

Keep Toyota, VIN, names and numbers. Do not translate text that is already in the target language.

### Approach

| Order | Approach |
|---|---|
| Preferred | A truly multilingual, code-switching ASR |
| Fallback | Main ASR that tolerates insertions, or segment-level language ID that accumulates confidence and switches at a stable boundary with audio pre-roll and de-duplication |

- Check that MT accepts mixed text. The alternative is translating marked spans with shared context, without losing meaning to mechanical splitting.
- Do not switch the recognizer on every doubtful token.
- Do not label the language of each word if the model does not give it; use Unknown or Mixed.
- If an insertion is not supported, show the original or the uncertainty and offer a manual choice. Never invent.
- The user can pin a language or allow code switching.
- Diarization, language ID, ASR and MT have independent confidence and capabilities.
- Confirm which combinations specific weights support, not a model family. The TinyASR model catalogue groups languages, and English insertion support depends on the package (**upstream claim**): a reason to measure.
- Greek and English working separately is not evidence of mixed support.

### Data fields

Session events carry these optional fields:

| Field | Note |
|---|---|
| `languageSpans` | Marked spans, if the engine gives them |
| `detectedLanguage` | May be unknown |
| `languageConfidence` | Absent if unsupported |
| `mixedLanguage` | Mixed speech flag |
| `speakerTrackId` | Ephemeral |

With history on, a mixed-speech label may be stored; voice embeddings may not.

### Required tests

- P1, after the basic mode: EL+EN and RU+EN, short and long insertions. Then ES, IT and others on demand.
- Matrix of language pairs, with switching inside and between sentences.
- Mixed WER and CER; accuracy of names and numbers.
- Language switch precision and recall, false switches, recovery latency.
- Resource use when two models are loaded.
