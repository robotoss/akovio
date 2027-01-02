# Phone test

On 2027-01-02 we ran the leading models and voices on three of the owner's phones. The old Xiaomi keeps up only with TinyASR working **in finished pieces** and with the [Silero and Pokka](#voices) voices. The iPhone and the Pixel 9 keep up with the big models too.

::: warning What these numbers are
One counted run per row, on a charger, without airplane mode. 20 recordings of read speech per language, 60 sentences for translation. Battery use, work without a charger, the microphone, noise and an hour of work are `NOT_RUN`.

There is one Pixel here, and it is a flagship. It says nothing about cheaper modern Android phones.
:::

| Phone | System | Memory |
|---|---|---|
| iPhone 14 Pro Max | iOS 26.6.1 | `NOT_RUN` |
| Pixel 9 Pro XL | Android 17 | 16 GB |
| Xiaomi Redmi Note 10 (M2101K7AG) | Android 12 | 4 GB |

## Recognition

Seconds of work per 10 s of speech, median. Above 10 the model falls behind.

| Model | iPhone | Pixel 9 | Xiaomi | Peak memory, Pixel / Xiaomi |
|---|---|---|---|---|
| TinyASR, whole recording | 0.1–0.3 | 0.1–0.4 | 0.4–1.2 | 284–314 / 219–256 MB |
| TinyASR, streaming | 2.1–3.7 | 3.2–4.9 | 6.0–6.4, **Greek 10.9** | 287–305 / 227–236 MB |
| Cohere Nano | 0.3–0.4 | 2.0–2.4 | 4.4–4.8 | 664–690 / 741–803 MB |
| GigaAM v4 | 0.2 | 1.2 | 4.3–4.6, with two threads 1.9 | 483–511 / 447–465 MB |
| GigaAM Multilingual v2 | 0.4 | 2.5–3.6 | `NOT_RUN` | 733–745 MB / `NOT_RUN` |

- **The text is nearly the same as on the Mac.** Word errors differ by 0.5 points at most, which means nothing on 20 recordings. GigaAM v4 was tested on the Mac from another file, so its texts differ more often.
- **On the iPhone** Cohere Nano and GigaAM use the graphics chip, TinyASR the processor. On the Pixel and the Xiaomi everything runs on the processor.
- **GigaAM Multilingual v2 on the Pixel** takes 2–3 times as long as GigaAM v4 and about one and a half times the memory.
- **The first start of Cohere Nano and GigaAM Multilingual v2 on the iPhone** took 12 s, later ones under 1 s.
- **Two threads instead of four** make GigaAM on the Xiaomi more than twice as fast: this phone has only two fast cores. On the Pixel four are better: with two, GigaAM Multilingual v2 slows from 2.5 to 6.0 s and Cohere Nano from 2.0 to 2.5 s, while GigaAM v4 hardly changes.

## Translation

Median per sentence, one direction, to or from English.

| Model | iPhone | Pixel 9 | Xiaomi | Peak memory, Pixel / Xiaomi |
|---|---|---|---|---|
| Firefox | 14–43 ms | 25–68 ms | 56–143 ms | 295–370 / 234–312 MB |
| TinyTranslate | 64–99 ms | `NOT_RUN` | 574–663 ms | `NOT_RUN` / 186–192 MB |

On the iPhone the texts match the Mac in 57–60 sentences of 60. On the Pixel and the Xiaomi Firefox matches in 55–58, TinyTranslate on the Xiaomi in 46–57. We have not checked whether the differing translations are worse.

## Voices

The same 30 phrases. Medians, with the slowest 5% in brackets.

| Voice | iPhone, phrase | Pixel 9, phrase | Xiaomi, phrase | Peak memory, Pixel / Xiaomi |
|---|---|---|---|---|
| Silero ekaterina, RU | 0.07 s (0.13) | 0.2–0.3 s (0.4–0.5) | 0.6–0.7 s (1.2–1.3) | 280–281 / 209–211 MB |
| Pokka Mini, RU, EN, ES | 0.2–0.3 s (0.5–0.6) | 0.4–0.5 s (0.9–1.1) | 1.0–1.2 s (2.0–2.2) | 332–335 / 278–287 MB |
| Supertonic 3, 8 steps, EL, EN, ES | 0.7–0.8 s (1.5–1.8) | `NOT_RUN` | **2.7–2.9 s (5.2–6.0)** | `NOT_RUN` / 399–415 MB |
| Supertonic 3, 5 steps, EL | 0.5 s (1.2) | 1.2 s (2.7) | 2.1 s (4.3) | 465 / 405–410 MB |
| Pocket TTS, kostas, EL | 0.8 s (1.8) | `NOT_RUN` | **3.3 s (8.7)** | `NOT_RUN` / 565–572 MB |

- **Time to first sound.** Pokka speaks in parts: sound starts after 0.1 s on the iPhone, 0.1–0.2 s on the Pixel and 0.3–0.4 s on the Xiaomi. We did not subtract silence at the start of a phrase. Silero and Supertonic in our app prepare the whole phrase first.
- **Supertonic with eight steps is too slow for the Xiaomi.** A second of sound takes 0.9–1.05 s of work, so nothing is left even before recognition and translation. Silero needs 0.25 s, Pokka 0.4–0.5 s.
- **Five steps instead of eight** cut Supertonic’s time by 27–33%. Three recognizers on the Mac misheard 5.0% of words on average instead of 4.4%. With four steps it is 8.5% already, with two or three over 20%.
- **Pocket TTS** starts speaking after 0.04 s on the iPhone and 0.2 s on the Xiaomi, but on the Xiaomi it falls behind its own speech: 1.24 s of work per second of sound. It would stutter.
- **Threads.** In the table Supertonic and Pocket TTS on every phone and Pokka on the Xiaomi use two threads, Pokka on the iPhone and the Pixel four. With four threads Supertonic with eight steps is slower: 1.3–1.4 s on the iPhone and 3.8–7.8 s on the Xiaomi. On the Pixel, with five steps, the gap is small: 1.35 s against 1.2 s.
- **The sound is nearly as clear.** TinyASR misheard almost as many words from the phones as from the Mac: up to 2.4 points apart, which means little on 30 phrases.
- **What is missing here.** Numbers, stress and splitting of the text were prepared on the Mac, and that time is not measured on a phone. The voices ran alone, without recognition and translation. One iPhone run of Spanish Supertonic was cut short, we did not find out why, and the repeat finished.

## Ten minutes without a break

Recordings go one after another at the speed of real speech. The lag is the time from the end of a recording to the finished translation: median, and the 5% of slowest in brackets.

| Recognition and translation | iPhone | Pixel 9 | Xiaomi |
|---|---|---|---|
| TinyASR whole, Firefox, EL→RU | 0.4 s (0.6) | 0.5 s (0.8) | **1.5 s (2.3)** |
| TinyASR streaming, Firefox, EL→RU | 0.5 s (0.8) | `NOT_RUN` | falls behind by 69 s |
| TinyASR streaming, TinyTranslate, EL→RU | 0.5 s (0.8) | `NOT_RUN` | falls behind by 80 s |
| Cohere Nano, Firefox, EL→RU | 0.6 s (0.8) | 1.7 s (2.8) | 4.8 s (7.0) |
| GigaAM v4, Firefox, RU→EL | 0.2 s (0.3) | 0.8 s (1.2) | 5.6 s (9.4) |
| GigaAM Multilingual v2, Firefox, RU→EL | 0.6 s (0.9) | 3.3 s (5.7) | `NOT_RUN` |

- **This is not yet the lag a listener will feel.** A whole piece has to be heard to its end first, and our recordings last about 11 s. How to cut speech into shorter pieces: [first results on the Mac](/dev/research/short-pieces).
- **Heat is an open question.** The iPhone reported serious heating from the 5th minute in one run, streaming TinyASR with Firefox. The same recognition with TinyTranslate stayed cool. None of these runs slowed down. We will measure heat and battery use without a charger in the 60-minute runs (D-47). The Xiaomi reported no heating, its battery stayed at 34–36 °C. Nor did the Pixel, its battery was at 34–37 °C.
- **GigaAM Multilingual v2 is too slow for the Pixel.** On our recordings recognition and translation alone take 3.3 s, already over the goal of 2–3 s, and the voice is still to come. GigaAM v4 has room to spare.
- **Greek on the Pixel.** With the voice added to the lag, Cohere Nano comes to about 3 s and TinyASR to about 1.7 s. This is an **estimate**: we added medians, they [run together below](#the-whole-translation-with-a-voice). The goal is 2–3 s.
- **Memory on the Pixel.** 829 MB at the peak with Cohere Nano, 895 MB with GigaAM Multilingual v2, 669 MB with GigaAM v4, 508 MB with TinyASR.
- **Memory on the Xiaomi.** The Cohere Nano chain took 868 MB at its peak, GigaAM 660 MB. On a phone with 4 GB this is risky.

## The whole translation with a voice

Now everything works together: cutting speech, recognition, Firefox and the voice. The delay runs from the end of the last word to the first sound of the translation: the median, the longest in brackets. Recordings of reading aloud played for a minute, 11–13 phrases each.

| Chain | iPhone | Pixel 9 |
|---|---|---|
| Cohere Nano, EL→RU, Silero | **1.3 s (3.8)** | **2.1 s (4.7)** |
| TinyASR, EL→RU, Silero | 1.8 s (4.3) | 2.1 s (4.5) |
| GigaAM Multilingual v2, RU→EL, Supertonic | 1.9 s (5.6) | `NOT_RUN` |
| GigaAM v4, RU→EL, Supertonic | 2.6 s (8.4), 4 minutes | 3.5 s (6.9) |

- **The limit:** the median up to 3 s, 95% of phrases up to 5 s ([why](/dev/research/latency#limit)). From Greek into Russian both models pass on both phones. From Russian into Greek neither chain passes: on the Pixel the Greek voice needs about 2 s a phrase, and on the iPhone the median of 2.6 s is fine, but the slowest 5% of 57 phrases were almost 6 s late.
- **Greek is clearer with Cohere Nano.** TinyASR breaks phrases more often, and some of the translation loses its meaning. This is an impression from the same phrases; we didn't measure it separately.
- **With the microphone** the owner listened to Greek and Spanish speech on the Pixel in Bluetooth headphones, for less than two minutes, and found it fine overall (D-51). In the log the delay is 0.9–3.6 s for Greek and 1.1–5.7 s for Spanish. The delay of the headphones themselves is not included.
- **Why the wait jumps.** If the speaker pauses, a piece is ready in 1.5–2 s. Without pauses we wait up to 6 s. We tried cutting more often, but [it got worse](/dev/research/short-pieces#big-models). Instead, the voice speaks 10–20% faster when it lags.
- **Without a charger on the iPhone.** Cohere Nano, EL→RU, worked on recordings for 37 minutes, 519 phrases. The delay didn't grow: the median was 1.6 s at the start and at the end, the slowest 5% about 5 s. No heat warnings, memory stayed at 494 MB. The battery went from 100% to 98%. Take that with care: the owner read 98% on the screen after plugging in, and the phone's scale is imprecise near full.
- **Still missing:** the memory of the previous phrase, Pokka for English and Spanish (Supertonic speaks), the Pixel without a charger (skipped, D-55), the microphone on the iPhone.

## What we picked

Cohere Nano recognizes Greek, English and Spanish, TinyASR recognizes Russian. On weak phones TinyASR does everything, in finished pieces. Firefox translates through English. The voices are Silero, Pokka Mini and Supertonic 3 with five steps. Why, and what is not checked yet: [the results of step 1](/dev/research/step-1-status).

## What we learned about building

- All five engines add 10 MB to the Android app. The whole test app takes 15 MB, 21 MB on the iPhone, without models.
- With Pokka and ONNX Runtime, which runs Silero and Supertonic, the test app grew to 62 MB on Android and 58 MB on the iPhone. Nearly all of the growth is ONNX Runtime.
- GigaAM runs on the same engine as Cohere Nano, transcribe.cpp, so sherpa-onnx is not needed for it (D-46).
- TinyASR and TinyTranslate cannot be linked separately: each brings a copy of the Rust standard library. One small Rust module with both solves it.
- The shared Kotlin code drives both native interfaces. Swift receives the state through a callback.
- The Android app has no network permission, so the system gives it and its engines no internet access.

## How we test

We want to know whether the leading models can run on the oldest phones we have, and what a modern one adds. The owner agreed on this plan on 2027-01-02 (D-40 to D-45).

### What we run

| Part | Choice |
|---|---|
| Phones | Xiaomi Redmi Note 10 (4 GB of memory, Android 12) and iPhone 14 Pro Max, later a Pixel 9 Pro XL |
| Recognition | TinyASR (whole recording and streaming), Cohere Nano, GigaAM v4, later GigaAM Multilingual v2 |
| Translation | Firefox and TinyTranslate |
| Speech | The same public FLEURS recordings as in the [first run](/dev/research/first-run), in Greek, Russian, English and Spanish. No microphone |
| App | Akovio Bench, a temporary app in `benchmarks/phone`: shared Kotlin, SwiftUI and Android Views |

### How it goes

1. Build the app and try it on the Mac, in the simulator and the emulator. Those runs only show that the app works; they are not results.
2. Connect a phone by cable, install the app, copy the models and recordings.
3. Turn on airplane mode. Each model works alone on a cool phone with the same recordings.
4. Chains of recognition and translation then work for 10 minutes without a break.
5. Copy the results over the cable and remove the app with its files from the phone.

### What we write down

| Value | Why |
|---|---|
| Did the model start, and how long did it load | A model that can't start is no use |
| Seconds of work per 10 s of speech, median and slowest 5% | Does it keep up with speech |
| Peak memory | The system closes apps that take too much |
| Heat state and speed in the 1st and the 10th minute | Does the phone slow down when warm |
| Battery charge before and after | A rough figure only: 10 minutes is short |
| Does the text match the one from the Mac | Did moving to the phone break the model |
| Size of the engines in the finished app | It counts towards 200 MB |

Every result also names the phone, its system version and the number of runs.

### Rules

- If an old phone can't cope, we try a newer one and write down which phone the model needs. The model is dropped only if the newer one fails too.
- Thresholds for “fast enough” are agreed with the owner after the first numbers.
- The runs on recordings say nothing about the microphone, noise, headphones or an hour of work.
