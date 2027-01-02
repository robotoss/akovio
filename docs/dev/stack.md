# What we use and why

Some of the technology is settled, and the models for the first four languages were chosen in [step 1](/dev/research/step-1-status). We start with Greek, Russian and English and want to add Spanish, Italian, French, German and Portuguese by the public release.

## The app

| What | Our choice | Why | State |
|---|---|---|---|
| iPhone interface | SwiftUI and UIKit | Best access to the system: sound, background work, accessibility | Decided |
| Android interface | Views, XML, Material Components | The same; there are few screens, and Views are stable | Decided, reviewed in step 2 (Q-27) |
| Shared logic | Kotlin Multiplatform | The session is the hardest part, and we write and test it once. Otherwise we would debug it twice | Kotlin is decided, the borders of the core are proposed: [ADR 0006](/dev/adr/0006-shared-core) |
| Rust or C++ | Inside the engines only | The model libraries are written in them. We don't build a second layer of logic there | Proposed, [ADR 0006](/dev/adr/0006-shared-core) |
| History | SQLCipher, key in Keychain or Keystore | Conversations are private, so only encrypted data reaches the disk | Candidate, [details](/dev/privacy/) |
| Model files | App stores, with a full copy on GitHub | Stores resume downloads by themselves; GitHub serves older phones and lets us change the source | Decided, [ADR 0008](/dev/adr/0008-language-packs); Google Play will be tested at the start of step 3 |

## Models

Chosen in step 1 by [our own measurements](/dev/research/step-1-status).

| Part | Pick | Why | Main risk |
|---|---|---|---|
| [Recognition](/dev/research/recognition) | Cohere Nano for Greek, English and Spanish; TinyASR for Russian and weak phones | Cohere is more accurate and steadier in noise, but doesn't know Russian. TinyASR takes 37–40 MB per pack | TinyASR is often wrong in noise and loses negations |
| [Translation](/dev/research/translation) | Firefox through English | Better into Greek than TinyTranslate, faster on phones | Connected live conversation is not tested |
| [Voice](/dev/research/voices-and-audio) | Silero for Russian, Pokka Mini for English and Spanish, Supertonic 3 for Greek | Picked by the owner; Greek by an automatic check | The Greek voice is slow; Supertonic is no longer maintained |

Greek and Russian in both directions take 661 MiB without the app itself.

## What we ruled out

| Option | Why not |
|---|---|
| Cloud translation | Conversations would leave the phone, and nothing would work offline |
| Apple's and Google's translators inside the app | They translate on the phone but may collect usage data. We use them only for comparison |
| Forking another app | The closest ones are Android only, don't translate continuously or have an unsuitable licence: [comparison](/dev/research/competitors) |
| A large language model for all translation | It needs too much memory. A small one that fixes mistakes is [postponed](/dev/adr/0009-no-ai-repair): it more often does harm |
| Flutter, React Native, WebView, Compose | The owner chose a fully native interface |

The [ADRs](/dev/adr/) record how we made the architecture decisions, with options and consequences.
