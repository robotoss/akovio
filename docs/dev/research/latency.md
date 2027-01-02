# Reducing delay

The largest avoidable delay is waiting for a whole sentence. The best plan for Akovio is a cascade: separate models that translate while the person is still talking and speak each finished clause at once. Below are the methods, ranked by benefit, where the delay comes from, and the S1 experiments.

::: info How to read the numbers
**Reported** means measured by the authors of the cited paper, on their hardware and languages. **Estimate** is ours and unmeasured. Our own measurements are [on another page](/dev/research/phone-test), and we found no published simultaneous result for Greek → Russian. All links were opened on 2027-01-01.
:::

## What cuts the delay most

The gains are **estimates**. They overlap and must not be added up.

| # | Method | Expected gain | Strongest evidence | Cost or risk |
|---|---|---|---|---|
| 1 | Commit and speak clauses, not sentences | 1–2 s | Meta, on device: average lag 4.4 → 2.7 s | About 0.3–1.7 BLEU there |
| 2 | Let the model's attention decide when to translate, not a fixed wait | 0.3–0.8 s | Meta; AlignAtt | Needs access to attention, or training |
| 3 | Overlap stages, stream the voice, keep engines warm | 0.3–1 s | Incremental TTS | More RAM and heat; prosody |
| 4 | Prevent backlog: short output, mild speed-up | Mostly p95 | Tail is 2–3 times the mean in an IWSLT system | Fast speech is tiring |
| 5 | Smaller recognition chunk | 0.2–0.4 s | 560 → 160 ms costs 0.7 points of WER | More compute; English data only |
| 6 | Briefly hold back the last words instead of re-running the full window | 0.1–0.5 s | Errors halve 250 ms behind the edge | Depends on the recognizer |
| 7 | Train translation on source-order, clause-by-clause data | Better quality at equal delay | Simul-MuST-C; action-based data | Data and training; untested for EL and RU |

Not worth trying first: guessing the speaker's future words with an LLM, and a full speech-to-speech model. Both are explained below.

## Where the delay comes from

Lag here is the time from a spoken word to its audible translation, with warm engines and no queue. Every figure is an **estimate** built from the sources under the table.

| Stage | Low | High | Nature |
|---|---|---|---|
| Capture buffer | 10 ms | 20 ms | Engineering |
| Recognition chunk, average wait | 80 ms | 280 ms | Engineering, paid for in accuracy |
| Recognition compute | 20 ms | 100 ms | Engineering |
| Stability wait | 150 ms | 500 ms | Acoustics and policy |
| Waiting for meaning and word order | 500 ms | 2000 ms | **Linguistics** |
| Translation | 50 ms | 250 ms | Engineering |
| First sound of the voice | 150 ms | 400 ms | Engineering |
| Output buffer | 20 ms | 50 ms | Engineering |
| Bluetooth | 100 ms | 200 ms | Radio link and earbuds, outside our control |
| **Total** | **about 1.1 s** | **about 3.8 s** | |

Without the linguistic wait the total is about 0.6–1.8 s. That is the part engineering can shrink.

```mermaid Which part of the delay each method reduces
flowchart TB
  subgraph hear["Hear: 0.3–0.9 s"]
    direction LR
    Chunk["Audio chunk and ASR"]:::model --> Stable["Stability wait"]:::guard --> Small["Shorten: smaller chunk, short hold-back"]:::shared
  end
  subgraph mean["Understand: 0.55–2.25 s"]
    direction LR
    Sense["Wait for meaning"]:::guard --> Mt["Translation"]:::model --> Policy["Shorten: clauses, learned policy"]:::shared
  end
  subgraph say["Speak: 0.3–0.65 s"]
    direction LR
    Tts["First voice sound"]:::model --> Out["Buffer and Bluetooth"]:::native --> Warm["Shorten: streaming voice, warm start"]:::shared
  end
  hear --> mean --> say
```

- **Recognition.** Cache-aware streaming processes each audio frame once. On LibriSpeech test-other, one 114M-parameter English model family had WER of 6.4, 5.9 and 5.4% at 40, 240 and 520 ms average latency ([Noroozi et al., 2023](https://arxiv.org/abs/2312.17279)).
- **Bluetooth.** Classic A2DP streaming typically takes 100–200 ms, and a well-tuned LE Audio link can approach 20 ms ([Hunn, LE Audio guide, 2nd ed.](https://bluetooth.com/wp-content/uploads/2025/01/Introduction-to-LE-Audio-2.0.pdf)). One independent tap-to-sound test gave 126 ms for AirPods Pro 2 and 83 ms for the tablet's own speaker ([9to5Mac, 2022-11-15](https://9to5mac.com/2022/11/15/airpods-pro-2-latency-test/)). A developer saw real AirPods latency drift from about 220 to 155 ms while iOS reported about 161 ms ([Apple forum, 2021](https://developer.apple.com/forums/thread/679274)), so the system value is not proof.
- **Word order.** WALS lists English and Russian as subject–verb–object and Modern Greek as having no dominant order ([WALS 81A](https://wals.info/feature/81A)). We infer that Greek → Russian should allow earlier commits than Greek → English, which needs a subject up front. This is a hypothesis for S1.

::: info Where we start counting for a short phrase
The target of 0.8–1.5 s is counted **from the end** of the phrase. An earlier draft counted from the start, but saying the phrase already takes part of that time. The best medians for first audio that we found are 1.3–1.4 s, on Chinese ↔ English talks and interpreting data ([LIVoice-Simul, 2026](https://arxiv.org/abs/2612.26159)). On a device, Meta reports 3.2–3.4 s to the first translated **text**. Until S1, the target is only an ambition.
:::

## How far behind do human interpreters stay

Professionals usually trail the speaker by **2–4 seconds**. A review inside [a respeaking study](https://discovery.ucl.ac.uk/id/eprint/1555697/1/EVS_Accepted.pdf) lists 2–4 s (Paneth, Barik, Oléron and Nanpon), 3–6 s (Lederer) and averages of 2, 2.68 and 4.7 s in later work. We read these through the review, not in the originals.

Numbers are different: interpreters shorten the gap, and errors typically appear when it exceeds 3–4 s ([Desmet et al., 2018](https://langsci-press.org/catalog/view/209/1387/1342-1), citing Setton).

Listeners do not simply want the minimum. In a test with 10 people, five chose 3 s, three chose 4 s, one chose 2 s and one chose full-sentence mode. At 1 s about half of the sentences came out wrong ([Chen et al., CHI 2025](https://arxiv.org/abs/2504.18715)). The sample is small and the preference depends on that system's quality. One IWSLT team also notes that human judges clearly preferred a slower, better system to its own faster one ([MLLP-VRAIN, 2026](https://arxiv.org/abs/2606.17255)).

Machines can already be faster than people. At IWSLT 2025, Czech → English, a professional interpreter measured 4.16 s, a student 4.34 s and the CUNI system 1.51 s. Raters who read the growing text scored the system about equal to the student and below the professional ([findings, 2025](https://aclanthology.org/2025.iwslt-1.44/)).

So a median of 2–3 s with correct meaning is human-level. Below about 2 s, every gain must prove that it does not damage meaning.

### The limit we picked {#limit}

**The median is at most 3 s, and 95% of phrases start within 5 s** (D-53). We count from the end of the last word to the first sound of the translation, without the delay of the headphones.

- **3 s** is the middle of the usual lag of interpreters, and listeners in the test above chose it most often.
- **5 s**: beyond this it clearly gets harder for people. In [an experiment with prompts for interpreters](https://arxiv.org/abs/2201.02792) their speech stayed fluent with prompts up to 3 s late, got much worse at 4 s and was worst at 5 s. That was a test with interpreters, not listeners, so 5 s is our choice, not a proven border.
- Studies count the delay in different ways, so the comparison is rough. We have asked no listeners of our own except the owner.

The [phone measurements](/dev/research/phone-test#the-whole-translation-with-a-voice) show what passes and what doesn't.

## Policies: when to translate and when to wait

| Policy | Idea | Reported result | Fit for us |
|---|---|---|---|
| [wait-k](https://arxiv.org/abs/1810.08398) | Stay k words behind | Simple, controllable; loses to adaptive policies below | Baseline |
| [LocalAgreement](https://arxiv.org/abs/2307.14743) | Accept what two passes agree on | Whisper: 3.3 s average on English | Baseline; repeated compute |
| [EDAtt](https://arxiv.org/abs/2212.07850), [AlignAtt](https://arxiv.org/abs/2305.11408) | Wait if attention points at the newest audio | AlignAtt: 0.5–0.8 s less, +2 BLEU over earlier policies | Strong, if the engine exposes attention |
| [Re-translation](https://arxiv.org/abs/2004.03643) | Translate the grown prefix again, hide the unstable tail | As good as streaming models with few revisions | Ideal for captions; voice needs a strict commit |
| [AliBaStr-MT](https://arxiv.org/abs/2508.13358) | Small read/write head trained from attention | See below | Closest to our design |

### The closest match: Meta's on-device cascade

[Ahmed et al., 2025](https://arxiv.org/abs/2508.13358) ran streaming recognition plus a translation model of about 103M parameters on a device. Median results on real conversations, Spanish ↔ English:

| System | BLEU, ES→EN / EN→ES | Average lag | First output | Last output |
|---|---|---|---|---|
| Full sentence | 45.6 / 46.6 | 4.39 s | 4.81 s | 1.99 s |
| wait-4 | 42.4 / 40.8 | 3.34 s | 3.46 s | 2.18 s |
| Learned policy | 43.9 / 45.3 | 2.74 s | 3.16 s | 1.36 s |

Three of its choices are worth copying: show partial text but speak only final text, force recognition to settle after 1.5 s, and clear the context at sentence punctuation. The device is not named, output is text, and no weights were found.

### Language models as simultaneous translators

- **Conversation format.** New source words are appended as a new turn, so the KV cache is reused. Reported speed-up is up to 2 times with Llama2-7B ([Wang et al.](https://arxiv.org/abs/2402.10552)). Untuned models invented endings for partial sentences, so fine-tuning is needed.
- **Reuse of the previous translation as a draft.** 1.3–1.7 times faster with equal COMET on an Apple M2 Pro, for 2B and 4B models at Q4 ([Zeng et al., 2026 revision](https://arxiv.org/abs/2509.21740)). It needs no training. Hiding the last five tokens on screen cut flicker from 1.01 to 0.35 at no cost in speed.
- **Attention policy for LLMs.** AlignAtt now works with decoder-only models. In the same system, recognition errors were 17.1% at the live edge and 8.3% only 250 ms behind it ([AlignAtt4LLM, 2026](https://aclanthology.org/2026.iwslt-1.32/)).
- **Reinforcement learning.** At 1.5 s, one method gained 7 COMET points for a 4B model ([HPO, 2026](https://arxiv.org/abs/2604.21045)). This is a later training option, not a first step.

These models are 2–7B. Inside our 1 GB limit, a compact encoder–decoder is the realistic starting point.

### Guessing ahead

[TAF](https://arxiv.org/abs/2410.22499) predicts future source words with an LLM and gains up to 5 BLEU at a lag of three words. But a step with its small translation model grew from 72 to 1067 ms. On a phone this would erase the gain, and a wrong guess spoken aloud cannot be taken back. Guessing ahead may be used only to prepare work silently, never to speak.

### The "salami" technique

Interpreters cut a sentence into small complete pieces and keep the source order. Training data can be rewritten the same way:

- [Simul-MuST-C](https://aclanthology.org/2024.emnlp-main.1238/) helps most for distant pairs such as English → Japanese. For English → German, delay stayed nearly equal and quality rose slightly.
- On one English → German test, clause-style data raised BLEU from 30.6 to 35.6 while lag was 1.21 and 1.19 s ([Zhang et al., 2026](https://arxiv.org/abs/2601.11002)). The same paper also lets the system drop content. We must not: our rule is to keep all meaning.

## What IWSLT 2024–2026 shows

The task changed each year, so compare trends, not scores. Results below come from server GPUs.

- **2024:** compute was a large hidden cost. The winning English → German cascade had a lag of 2.17 s without compute and 4.19 s with it ([findings](https://aclanthology.org/2024.iwslt-1.1/)).
- **2025:** long unsegmented audio replaced prepared sentences. Accented and non-native speech was the hardest ([findings](https://aclanthology.org/2025.iwslt-1.44/)).
- **2026:** the organizers describe all entries but one as **cascades** ([findings](https://aclanthology.org/2026.iwslt-1.39/)).

More from 2026:

- The top-ranked system, NeMo, moved from 2.6 to 4.7 s on English → German talks and gained only 0.01 COMET (0.92 → 0.93). Weaker systems lost much more at low delay.
- Compute added about 0.3 s on average.
- The only 1B end-to-end entry was compact but slow on the test set: 4.3 s even in the low-delay regime, with lower quality.
- Unfamiliar YouTube audio added about 1 s. We expect a similar effect from noise and dialect.

## End-to-end speech-to-speech

| System | Languages | Size and licence | Reported delay | Verdict |
|---|---|---|---|---|
| [SeamlessStreaming](https://arxiv.org/abs/2312.05187) | 101 in, 36 out by voice; Greek output is text only | 8 GB repository, CC BY-NC | 2.7–2.9 s after the end, to English | Too big for a phone, not tested (D-34) |
| [Hibiki-M](https://arxiv.org/abs/2502.03382) | FR→EN | 1.7B; smallest official file 1.5 GB plus 0.4 GB codec; CC BY | 2.3–2.8 s after the end | Real time on iPhone 16 Pro, but too big |
| [Hibiki-Zero](https://arxiv.org/abs/2602.11072) | FR, ES, PT, DE→EN | 3B, CC BY-NC-SA | 1.9–2.6 s after the end | Too big, non-commercial |
| [LIVoice-Simul](https://arxiv.org/abs/2612.26159) | ZH, EN, JA, KO | 0.6B and 4B; the 4B is 15 GB, Apache-2.0 tag | 0.6B, ZH ↔ EN: first audio 1.3–3.2 s | No Greek or Russian |
| [SimulTron](https://arxiv.org/abs/2406.02133) | ES→EN | 148–259 MB; no weights found | 1.1–2.3 s (EN→ES test) | Proves that phone size is possible |

[StreamSpeech](https://arxiv.org/abs/2406.03049) is another research baseline, but it failed on long speech in Hibiki's comparison (0.1 BLEU). [Hikari](https://arxiv.org/abs/2603.11578) is notable for Russian: a 0.76B English → Russian speech-to-**text** model with 1.5 s lag on talks (1.7 s with GPU compute). Its COMET is 0.70 against 0.79–0.80 for cloud systems. Weights are promised, but we did not find them.

**Conclusion (high confidence):** no published model fits our languages, licence, 1 GB limit and voice output together. The first release should be a cascade. Google also describes Pixel's on-device Voice Translate as a cascade, while its 2 s result belongs to an end-to-end model for five languages paired with English ([Google Research, 2025-11-19](https://research.google/blog/real-time-speech-to-speech-translation/)).

## How to speed up a cascade on a phone

- **Recognition chunk.** An English 0.6B model at int4 reached 8.20% WER at 560 ms and 8.89% at 160 ms, on a 32-core server CPU ([Microsoft, 2026](https://arxiv.org/abs/2604.14493)). Smaller chunks also cost more compute. Start at 320 ms and test 160 and 560.
- **Overlap.** Translate each new partial result, and prepare the voice while checking whether the text can be committed. Discard anything not committed.
- **Incremental voice.** With one word of lookahead, naturalness was 4.18 against 4.20 for full sentences, and first sound stayed under 0.3 s instead of 1.5 s or more on long sentences ([Ma et al., 2020](https://arxiv.org/abs/1911.02750)). Another listening test found two words clearly worse than the full sentence ([Stephenson et al., 2020](https://arxiv.org/abs/2009.02035)). Therefore speak clauses, not single words.
- **Voice engine.** Pocket TTS claims about 200 ms to first audio (**upstream claim**), but lists neither Greek nor Russian ([repository](https://github.com/kyutai-labs/pocket-tts)). It is a speed reference only.
- **Gaps.** Starting early and then stalling sounds bad. Hold a clause until its audio can play without a break, and measure the silence inside phrases.
- **Tempo.** Comprehension of evenly compressed speech often breaks down above 225–270 words per minute ([Covell et al., 1998](https://www.ee.columbia.edu/~dpwe/papers/CovWS98-mach1.pdf)). Keep 1.0–1.15x normally and 1.25x as a ceiling (**estimate**).
- **Warm start.** Load and run every engine once after languages are chosen, and keep the audio route open.
- **Fast path for numbers.** Commit a number once a following word, a unit or a short pause closes it. Do not wait for the clause to end. Uncertain numbers follow [ADR 0002](/dev/adr/0002-hedged-output).

## Proposed design for S1

One translation feeds two outputs. **Captions** can change, so they appear at once. **Voice** cannot be taken back, so it has to pass a strict check.

Every 320 ms the app takes the new partial text, holds back the last 250 ms, translates the rest and updates the draft captions. Then it asks three questions in order:

| # | Question | If yes | If no |
|---|---|---|---|
| 1 | Is a number or its unit complete? | Speak it at once | Go to 2 |
| 2 | Is the translation stable and the clause complete? | Speak the clause | Go to 3 |
| 3 | Has the deadline passed? | Speak the stable part, or hedge | Wait for more speech |

- **The translation is stable** when two consecutive translations start the same way, or when attention does not touch the held-back words.
- **The clause is complete** or not, judging by the recognizer's punctuation, pauses and grammar cues. An unfinished negation, name or unit, or a missing verb, blocks the commit.
- **The deadline** starts at 2.5 s and is a parameter. If nothing is stable, the app keeps waiting and shows the lag. It never invents an ending.

### Experiments

Run all policies on the same recordings, recognizer, translator and voice. Pairs: EL→RU, EL→EN, RU→EN and EN→RU. Cypriot speech is reported separately.

| Step | Compare | Question | Move on if |
|---|---|---|---|
| E0 | Full sentence | What are the quality ceiling and the slowest case? | Stage timers add up to the measured total |
| E1 | wait-k, LocalAgreement, prefix agreement with hidden tail | Which training-free policy wins? | At least 1 s less than E0 with an agreed quality loss |
| E2 | E1 winner, with and without the clause check and the fast path for numbers | Does the check prevent harmful errors? | No extra wrong numbers or lost negations |
| E3 | Chunks of 160, 320, 560 ms; hold-back of 0, 250, 500 ms | Best recognition setting per language? | Lower total lag, sustained on a phone |
| E4 | Attention policy or a small read/write head | Is access or training worth it? | Another 0.3 s, or better quality at equal lag |
| E5 | Clause, two-word and full-sentence voice; overlap on or off | Where does speech stop sounding natural? | Listeners accept it and there are no gaps |
| E6 | Source-order fine-tuning | Can we commit earlier? | Only if E1–E4 miss the target |

Start with E0–E2: they need no training and answer the largest question. As a starting limit, we propose losing at most 2 BLEU or 0.02 COMET against E0. The owner decides.

## How to measure

| Measure | Use | Note |
|---|---|---|
| LongYAAL | Main text lag on long audio | Primary metric at IWSLT 2026 |
| StreamLAAL | Comparison with older papers | Less reliable |
| First and last audible output | What the user feels | Recorded externally, includes Bluetooth |
| p50, p95, p99 per clause | Queue and rare long waits | Never the average alone |
| Stage timers | Small engineering gains | Milliseconds per stage |

[Polák et al.](https://arxiv.org/abs/2509.17349) recommend LongYAAL with their SoftSegmenter tool. It picks the truly faster system 90% of the time when scores differ by about 260 ms, and almost always at 440 ms. Smaller gains must be proved with stage timers.

Always publish compute-aware values. Report the tail too: one IWSLT system averaged about 1.5 s but had a p99 of 4.2 s, or 3.0 and 6.3 s in its slower mode ([MLLP-VRAIN](https://arxiv.org/abs/2606.17255), English → German). Scores from different papers use different metrics and languages, so they cannot be ranked against each other.

Latency is always shown next to quality: COMET, wrong numbers, lost negations, omissions and listener ratings. Automatic scores can miss a wrong price. See [Measurements and devices](/dev/quality/benchmarks) and [From speech to translation](/dev/architecture/data-flow).

## What we still do not know

- Any simultaneous result for Greek → Russian or for Cypriot speech.
- Whether the chosen translation engine exposes attention or can continue a fixed prefix.
- Sustained speed and heat with all three models running on our phones.
- Real delay of the owner's headphones, including LE Audio on Android.
