# What we use and why

Some of the technology is settled, but the models are only candidates: we have only [compared them on a Mac](/dev/research/first-run) and will choose after [step 1](/dev/research/experiments). We start with Greek, Russian and English and want to add Spanish, Italian, French, German and Portuguese by the public release.

## The app

| What | Our choice | Why | State |
|---|---|---|---|
| iPhone interface | SwiftUI and UIKit | Best access to the system: sound, background work, accessibility | Decided |
| Android interface | Views, XML, Material Components | The same; there are few screens, and Views are stable | Decided, reviewed in step 2 (Q-27) |
| Shared logic | Kotlin Multiplatform | The session is the hardest part, and we write and test it once. Otherwise we would debug it twice | Kotlin is decided, the borders of the core are proposed: [ADR 0006](/dev/adr/0006-shared-core) |
| Rust or C++ | Inside the engines only | The model libraries are written in them. We don't build a second layer of logic there | Proposed, [ADR 0006](/dev/adr/0006-shared-core) |
| History | SQLCipher, key in Keychain or Keystore | Conversations are private, so only encrypted data reaches the disk | Candidate, [details](/dev/privacy/) |
| Model files | App stores, with a full copy on GitHub | Stores resume downloads by themselves; GitHub serves older phones and lets us change the source | Decided, [ADR 0008](/dev/adr/0008-language-packs); Google Play still has to pass a test in step 1 |

## Models

All numbers are the authors' claims or our estimates from file sizes.

| Part | We try first | Why | Main risk | Compared with |
|---|---|---|---|---|
| [Recognition](/dev/research/recognition) | TinyASR, which powers dictation in Telegram | Streams, knows Greek, Russian and English, about 35 MB per pack | Will probably lose English words in Greek speech; gives no confidence | [Other phone models](/dev/research/phone-models#recognition) |
| [Translation](/dev/research/translation) | TinyTranslate, used in a Telegram beta | The smallest, translates Greek to Russian directly | Nobody has published its quality for Greek | [Other phone models](/dev/research/phone-models#translation) |
| [Voice](/dev/research/voices-and-audio) | Piper and Supertonic 3 | Both have Greek, Russian and English, and the files are small | Piper's engine is under the GPL, and we [can't link](/dev/adr/0008-language-packs) such code into the app, so it needs a way around. Supertonic is no longer maintained | [Other phone models](/dev/research/phone-models#voice) |

Greek and Russian together with the app should take about 500 MB; this is an estimate. [ADR 0003](/dev/adr/0003-size-budget) shows what it is made of.

## What we ruled out

| Option | Why not |
|---|---|
| Cloud translation | Conversations would leave the phone, and nothing would work offline |
| Apple's and Google's translators inside the app | They translate on the phone but may collect usage data. We use them only for comparison |
| Forking another app | The closest ones are Android only, don't translate continuously or have an unsuitable licence: [comparison](/dev/research/competitors) |
| A large language model for all translation | It needs too much memory. A small one that fixes mistakes is [postponed](/dev/adr/0009-no-ai-repair): it more often does harm |
| Flutter, React Native, WebView, Compose | The owner chose a fully native interface |

The [ADRs](/dev/adr/) record how we made the architecture decisions, with options and consequences.
