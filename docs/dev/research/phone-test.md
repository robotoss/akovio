# Phone test

On 2027-01-02 we ran the five leading models on two of the owner's phones. All of them start on both. On the old Xiaomi only TinyASR working **in whole pieces** keeps the lag short.

::: warning What these numbers are
One counted run per row, on a charger, without airplane mode. 20 recordings of read speech per language, 60 sentences for translation. Battery use, work without a charger, the microphone, noise, voices and an hour of work are `NOT_RUN`.
:::

| Phone | System | Memory |
|---|---|---|
| iPhone 14 Pro Max | iOS 26.6.1 | `NOT_RUN` |
| Xiaomi Redmi Note 10 (M2101K7AG) | Android 12 | 4 GB |

## Recognition

Seconds of work per 10 s of speech, median. Above 10 the model falls behind.

| Model | iPhone | Xiaomi | Peak memory, Xiaomi |
|---|---|---|---|
| TinyASR, whole recording | 0.1–0.3 | 0.4–1.2 | 219–256 MB |
| TinyASR, streaming | 2.1–3.7 | 6.0–6.4, **Greek 10.9** | 227–236 MB |
| Cohere Nano | 0.3–0.4 | 4.4–4.8 | 741–803 MB |
| GigaAM v4 | 0.2 | 4.3–4.6, with two threads 1.9 | 447–465 MB |

- **The text is nearly the same as on the Mac.** Word errors differ by 0.5 points at most, which means nothing on 20 recordings. GigaAM was tested on the Mac from another file, so its texts differ more often.
- **On the iPhone** Cohere Nano and GigaAM use the graphics chip, TinyASR the processor.
- **The first start of Cohere Nano on the iPhone** took 12 s, later ones under 1 s.
- **Two threads instead of four** make GigaAM on the Xiaomi more than twice as fast: this phone has only two fast cores.

## Translation

Median per sentence, one direction, to or from English.

| Model | iPhone | Xiaomi | Peak memory, Xiaomi |
|---|---|---|---|
| Firefox | 14–43 ms | 56–143 ms | 234–312 MB |
| TinyTranslate | 64–99 ms | 574–663 ms | 186–192 MB |

On the iPhone the texts match the Mac in 57–60 sentences of 60. On the Xiaomi Firefox matches in 55–58 and TinyTranslate in 46–57. We have not checked whether the differing translations are worse.

## Ten minutes without a break

Recordings go one after another at the speed of real speech. The lag is the time from the end of a recording to the finished translation: median, and the 5% of slowest in brackets.

| Recognition and translation | iPhone | Xiaomi |
|---|---|---|
| TinyASR whole, Firefox, EL→RU | 0.4 s (0.6) | **1.5 s (2.3)** |
| TinyASR streaming, Firefox, EL→RU | 0.5 s (0.8) | falls behind by 69 s |
| TinyASR streaming, TinyTranslate, EL→RU | 0.5 s (0.8) | falls behind by 80 s |
| Cohere Nano, Firefox, EL→RU | 0.6 s (0.8) | 4.8 s (7.0) |
| GigaAM v4, Firefox, RU→EL | 0.2 s (0.3) | 5.6 s (9.4) |

- **This is not yet the lag a listener will feel.** A whole piece has to be heard to its end first, and our recordings last about 11 s. How to cut speech into shorter pieces: [first results on the Mac](/dev/research/short-pieces).
- **Heat is an open question.** The iPhone reported serious heating from the 5th minute in one run, streaming TinyASR with Firefox. The same recognition with TinyTranslate stayed cool. None of these runs slowed down. We will measure heat and battery use without a charger in the 60-minute runs (D-47). The Xiaomi reported no heating, its battery stayed at 34–36 °C.
- **Memory on the Xiaomi.** The Cohere Nano chain took 868 MB at its peak, GigaAM 660 MB. On a phone with 4 GB this is risky.

## What we suggest for now

1. **For every phone:** TinyASR in whole pieces and Firefox through English.
2. **As an option for strong phones:** Cohere Nano for Greek, Spanish and English, GigaAM for Russian. They are more accurate on clean speech but take 257–335 MB.
3. **Streaming TinyASR** stays a candidate for strong phones only.

The choice itself is made at the end of step 1, after voices and the long runs: [what is left](/dev/research/step-1-status).

## What we learned about building

- All five engines add 10 MB to the Android app. The whole test app takes 15 MB, 21 MB on the iPhone, without models.
- GigaAM runs on the same engine as Cohere Nano, transcribe.cpp, so sherpa-onnx is not needed for it (D-46).
- TinyASR and TinyTranslate cannot be linked separately: each brings a copy of the Rust standard library. One small Rust module with both solves it.
- The shared Kotlin code drives both native interfaces. Swift receives the state through a callback.
- The Android app has no network permission, so the system gives it and its engines no internet access.

## How we test

We want to know whether the leading models can run on the oldest phones we have. The owner agreed on this plan on 2027-01-02 (D-40 to D-45).

### What we run

| Part | Choice |
|---|---|
| Phones | Xiaomi Redmi Note 10 (4 GB of memory, Android 12) and iPhone 14 Pro Max |
| Recognition | TinyASR (whole recording and streaming), Cohere Nano, GigaAM v4 |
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
- This test says nothing about the microphone, noise, headphones, voices or an hour of work. Those stay `NOT_RUN`.
