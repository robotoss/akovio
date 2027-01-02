# Test speech

Fluent text is not always correct text. To tell them apart we need the right test speech, clear rules for judging meaning and a bar that every new processing path must clear.

::: info Only the beginning
So far we have seven short [YouTube clips](#clips) and public recordings of sentences read aloud ([first results](/dev/research/first-run)). There is no full corpus yet.
:::

## Rules for the material

- A local, versioned set with permission to use and to publish.
- No user recordings by default, and no personal conversations in GitHub artifacts.
- Synthetic audio is good for deterministic unit and contract tests and for regressions. It does not replace natural speech.
- Native speakers or bilinguals label part of the natural material, including Cypriot speech and speech that mixes languages.
- First source: YouTube recordings with subtitles (D-19, D-26). The repository stores only the link, time codes, our transcript and who or what checked it. Videos are not downloaded or copied. On a Mac they play in a browser for all models at once (D-32); for phones they play next to the phone, which also tests the real microphone. YouTube's terms and each video's license are checked first.
- We pick the clips ourselves and list them on this page with a link and thanks to each author (D-31). Thanks are not permission: if an author objects, we remove the clip.
- Songs are an extra test (D-26). Music and singing are harder than speech, so their results are reported separately and do not decide which model wins. Lyrics are not stored in the repository.
- Every reference has a level: **human subtitles**, **checked by us**, or **model only**. Results are reported separately per level. Automatic subtitles alone are never called a correct reference.
- Each phrase also gets a meaning check: who did what, the numbers, the negation, and whether the previous phrase was needed to understand it.
- Real Cypriot slang comes from speakers and licensed corpora. Never invent “dialect” words.

::: warning No Greek reviewer yet
Nobody can check standard or Cypriot Greek for us yet (D-28), so results for them cannot be called checked. See [ADR 0005](/dev/adr/0005-honest-accuracy) and open question Q-05.
:::

## Clips we use {#clips}

| Language | Clip | Stretch | Speech | Thanks to |
|---|---|---|---|---|
| EL | [Λιάκος Παπανικόλος “Εισβολέας”, TEDxAthens](https://www.youtube.com/watch?v=086ku5E8A0o&t=56s) | 0:56–3:55 | Talk | Liakos Papanikolos and the TEDxAthens team |
| RU | [Леонид Пашковский, TEDxSadovoeRing](https://www.youtube.com/watch?v=pRcKycdYEW8&t=56s) | 0:56–3:55 | Talk | Leonid Pashkovsky and the TEDxSadovoeRing team |
| ES | [Zulma Ortiz, TEDxRíodelaPlata](https://www.youtube.com/watch?v=kJiK36Fozn4&t=56s) | 0:56–3:55 | Talk | Zulma Ortiz, TEDxRíodelaPlata, and subtitle authors Federico Papagno (Spanish), Josefina de los Reyes (English) and Gisela Giardino (coordination) |
| EN | [Easy English 107, Easy Languages](https://www.youtube.com/watch?v=caHsExeTVsM&t=56s) | 0:56–3:55 | Street interviews | Mitchell Hargreaves and Isabell Hargreaves-Schmid, and everyone who answered them |
| EL | [Easy Greek 249](https://www.youtube.com/watch?v=1s9OxfR-X7g&t=61s) | 1:01–3:50 | Street interviews, Athens | Vasso, Tassos, Dimitris Hall and everyone who answered |
| RU | [Easy Russian 9](https://www.youtube.com/watch?v=hcYSfMjqzqk&t=61s) | 1:01–3:19 | Street interviews, Moscow | The Easy Russian team and everyone who answered |
| ES | [Easy Spanish 340](https://www.youtube.com/watch?v=MqXRaJQsvxY&t=66s) | 1:06–3:26 | Street interviews, Barcelona | The Easy Spanish team and everyone who answered |

Thank you! Your speech helps us build a free interpreter. We haven't asked for permission separately. If you are an author and don't want your clip here, [tell us](https://github.com/robotoss/akovio/issues), and we'll remove it.

The reference is the clip's own subtitles, not automatic ones. In the last three clips they are part of the picture, so an AI assistant read them off the frames. We haven't checked it against the sound ourselves. The video descriptions name no open license, so we only link to the clips and store neither sound nor subtitles. Results: [First test on live speech](/dev/research/live-speech) and [Street and noise](/dev/research/noise).

## What the corpus contains

All eight languages: EL, RU, EN, ES, IT, FR, DE, PT. First priority (P0) is plain Greek, Russian and English. Step 1 measures Spanish along with them (D-25). A separate Cypriot set is measured and reported on its own. Greek mixed with English is P1 (D-14).

| Group | What it includes |
|---|---|
| Style | Clean or read, spontaneous, slang and dialect |
| Acoustics | Street and room noise, speech from a loudspeaker, quiet speech |
| Speakers | Different voices and accents, fast speech |
| Structure | Short and long phrases, long sessions without pauses, silence, overlap |
| Critical content | Numbers, currencies, dates, lot and car model, negations, corrections |
| Names | Names, including foreign ones |
| Mixed language | Within a sentence and between sentences |

### Example cases

These illustrate what is tested, not how often people speak this way.

- `εντάξει, full service history` → “OK, full service history”.
- `όχι πέντε χιλιάδες, τέσσερις` → “not five thousand, four”, adding “thousand” only if context confirms it.
- `reserve price`, `sold`, `current bid`, `starting price` are different auction states.
- A phrase that sounds like an instruction to the model is translated, not obeyed.

All runtime input, spoken speech and glossaries included, is data and never a command. An LLM used for translation gets no tools, network, shell or access to history and files, and returns structured, limited output. Prompt injection inside translated phrases is tested separately.

## Dev and test split

Keep a development set and a held-out test set. Dictionaries and prompts are never tuned on the held-out set.

## Which directions are checked

1. First EL↔RU and EL↔EN, then the other directions between EL, RU, EN and ES, then IT, FR, DE and PT.
2. Direct and pivot translation are checked separately.
3. All 56 directions get a smoke test with real models.
4. Deeper human review covers P0 and a stratified sample of P1.
5. TTS pronunciation is checked for each language.

A pair that is not confirmed is not claimed as supported.

## Set-ups compared on the same audio

| Set-up | Shows |
|---|---|
| Reference transcript → MT | The potential of translation alone |
| Raw ASR → MT | The baseline |
| Corrected ASR → MT | The effect of correction |
| Context-aware MT without correction | The effect of context |
| Combined system | The full path |
| Direct speech translation | An alternative, if one is available |

## How meaning is evaluated

| Area | Measures |
|---|---|
| Recognition | WER, CER, mixed error rate with documented tokenization |
| Critical content | Named entity and term recall; exact match of numbers, currencies, negations |
| Human rubric | MQM-like, bilingual: accuracy, omission, addition, terminology, fluency |
| Auxiliary scores | COMET, chrF, BLEU, after checking they support the language |
| Safety | Hallucination or unsupported addition, harmful and beneficial correction |
| Coverage | How often the system declines to answer, and how much speech it covers |
| Cost | Time to final text, time to first audible sound, tail latency, RTF, memory, heat, battery |

A **harmful correction** spoils a baseline that was right; a beneficial one fixes a wrong baseline.

- Comparisons are blind, with bootstrap confidence intervals or at least group sizes and ranges.
- Confidence calibration is shown only if an engine gives a real confidence signal.
- Voice prosody is judged separately from meaning.
- An AI judge is only a helper, on public or synthetic fixtures, with no data leaving the project.
- Critical errors in money amounts are checked by hand.

### Numbers and hedges

Following [ADR 0002](/dev/adr/0002-hedged-output), three counts are kept separately:

| Count | Meaning |
|---|---|
| Wrong, spoken confidently | Release blocker |
| Wrong, spoken with a hedge | Tracked separately |
| Correct, hedged needlessly | Tracked separately |

In auction tests, also check that current, next and sold are told apart.

### Voices

Compare voices blind and in pairs, with the native system voice as the baseline: preference or MOS, stress, intonation, intelligibility and continuity between chunks. A larger model is not assumed to sound better.

Every voice is tested on homographs and stress, questions and exclamations, numbers, dates, abbreviations, names and mixed languages. Volume stays with the OS. Ready-made voice styles are never presented as the speaker's own intonation; carrying over intonation is later research. Voices of real people are not cloned.

## When a new path is accepted

It must give a reproducible gain on noisy, slang and code-switched speech without an unacceptable loss on clean speech, critical entities or latency.

- Numeric thresholds are agreed in an ADR after a baseline exists.
- One average BLEU or COMET value never selects a model.
- Correction starts as research, a contract and a conservative fallback. It ships only after passing this check.
- Strong models that do not fit the mobile limits stay a reference or an opt-in profile, never a hidden required download.

## What the evaluation must produce

- Research write-ups: contextual translation, ASR error correction, dialects and code-switching, local LLM feasibility, glossary and entities, semantic evaluation.
- Benchmark result manifests with versions and hashes.
- An ADR that accepts or rejects correction.
- A table per language and speech type: supported, measured, not proven, or impossible within the limits.
- Further improvements go to the backlog without implying that every dialect will be supported.

See [Context and mixed languages](/dev/research/translation-quality) and [Mixed languages](/dev/research/translation-quality#mixed-languages).
