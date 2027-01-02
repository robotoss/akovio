# What we picked in step 1

Step 1 was finished on 2027-01-02. The set of recognition, translation and voice is chosen. From Greek into Russian it works offline on an iPhone 14 Pro Max and a Pixel 9 Pro XL and stays within our limits. From Russian into Greek the translation is still late.

## What we take

| Part | Pick | Why | Still unknown |
|---|---|---|---|
| Recognition of EL, EN, ES | Cohere Nano, 335 MB | [More accurate on clean speech](/dev/research/first-run) and [steadier in noise](/dev/research/noise) | Modern Android phones cheaper than the Pixel |
| Recognition of RU, and of everything on weak phones | TinyASR, 37–40 MB per pack | Cohere Nano does not know Russian, while TinyASR is small and fast | [Often wrong in noise and from afar](/dev/research/noise) |
| Translation | Firefox through English | Clearly better than TinyTranslate into Greek, and faster on phones | Connected live conversation |
| Memory of earlier phrases | One earlier phrase | [Helps when the meaning depends on it](/dev/research/earlier-phrases), almost no harm | Connected conversation, speed on a phone |
| Cutting speech | At a pause, but after 6 s at most. With TinyASR and no pause, by the finished part of the phrase | [Hardly hurts recognition](/dev/research/short-pieces) | Live conversation |
| AI that corrects mistakes | Not used | [More often does harm](/dev/adr/0009-no-ai-repair) | Whether methods without AI help |

### Voices

The owner's ratings, given without knowing the names, except for Greek and the Russian roman, which the owner picked without a rating. [Listen to all the voices](/dev/research/listen).

| Language | Ahead | What to know |
|---|---|---|
| Russian | Silero: ekaterina (female), 5 of 5, and roman (male) | Picked by the owner (D-52). Our own code prepares numbers and stress |
| English | Pokka Mini, 4 of 5 | Tied with Supertonic 3 by rating, but [more than twice as fast on the Xiaomi](/dev/research/phone-test#voices) |
| Spanish | Pokka Mini (male), 4 of 5 | The same |
| Greek | Supertonic 3: voice 8 (male) or 4 (female) | Chosen by an [automatic check](/dev/research/voices-and-audio#the-greek-voice). No native speaker has listened. We take five steps instead of eight: faster, and nearly as clear. Still slow on the Xiaomi, 2.1 s per phrase |

## Does the set meet the limits

The limits come from studies and our own measurements: [delay](/dev/research/latency#limit) (D-53) and [errors](/dev/research/short-pieces#error-limit) (D-54).

| What we checked | Result | Passes |
|---|---|---|
| Delay EL→RU, Cohere Nano | iPhone 1.6 s (4.9), Pixel 2.1 s (4.7) | iPhone yes, just; Pixel yes, preliminary |
| Delay RU→EL with TinyASR | `NOT_RUN` | unknown |
| Delay RU→EL with GigaAM v4 | iPhone 2.6 s (5.9), Pixel 3.5 s (6.9) | no |
| Errors of Cohere Nano in quiet | EL 13.3%, EN 8.1%, ES 4.1% | yes, numbers in EN just |
| Errors of TinyASR in quiet, RU | 5.7% | no: 3 of 51 negations lost, 5.9% with a limit of 5% |
| Errors of TinyASR in quiet, EL, for weak phones | 12.4% | no: 5 of 53 negations lost, 9.4% |
| The whole chain with a voice on a weak phone | `NOT_RUN` | unknown |
| 37 minutes on an iPhone without a charger | No slowdown, no heat warnings | yes |
| The Pixel without a charger | `NOT_RUN`, the owner decided to skip it (D-55) | unknown |

In brackets: for the iPhone the slowest 5% of 519 and 57 phrases, for the Pixel the slowest of 11 phrases in one minute. EN→RU never ran live, and ES→RU only on 8 phrases with the microphone. Recognizing Russian hardly affects the RU→EL delay: the Greek voice takes most of the time, so we expect TinyASR to be late too.

## How much space it takes

Files for Greek and Russian in both directions, without the app itself. Translation and voices are the same in both two-way rows: 110 and 193 MiB.

| Set | All together |
|---|---|
| Only listening to Greek: Cohere Nano and a Russian voice | 431 MiB |
| Both ways: Cohere Nano and TinyASR | 661 MiB |
| Both ways on a weak phone: TinyASR only | 380 MiB |

GigaAM v4 would add 243 MiB. In Russian it is more accurate than TinyASR, above all [in the street and in noise](/dev/research/noise), but the pair would almost hit the 1 GB limit. It can return as a separate pack (D-56).

## What moves on

- **Speed up or replace the Greek voice:** with it the RU→EL translation is late on both phones.
- **Add to the live chain** the memory of the previous phrase and Pokka Mini. English and Spanish are spoken by Supertonic there for now.
- **Stop losing negations** in TinyASR in Russian and Greek.
- **Check** the microphone on the iPhone, the whole translation on a cheaper Android phone, and translation into Greek with a native speaker.
- **At the start of step 3:** folding the phone (S1-05), store delivery, the database and Kotlin with Swift (S1-06).
- **Put off:** reducing errors without AI (S1-09) and comparing similar apps (S1-08).
