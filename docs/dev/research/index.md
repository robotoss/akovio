# Research: what we learned

These are the findings from sources in step 0, and the rules we use to decide what to trust. Everything was collected on **2027-01-01**. Our own measurements began in [step 1](/dev/research/experiments): see the [first results](/dev/research/first-run).

| Topic | Short answer |
|---|---|
| [Reducing delay](/dev/research/latency) | Speak by clause instead of waiting for the sentence |
| [Recognition](/dev/research/recognition) | TinyASR from Telegram first, then every other model that fits on a phone |
| [Translation](/dev/research/translation) | TinyTranslate first, Firefox Translations as the fallback; Greek quality unknown |
| [Voices and audio](/dev/research/voices-and-audio) | No single good voice for all three languages, so one per language |
| [Context and mixed languages](/dev/research/translation-quality) | Keep 2–3 previous phrases; correct only behind strict checks |
| [Two-way conversation](/dev/research/conversation) | Turn by turn is realistic, both at once is unproven |
| [Competitors](/dev/research/competitors) | No free app found that does the same |

## Languages in scope

| Stage | Languages |
|---|---|
| P0: experiment and first end-to-end MVP | English (en), Russian (ru), Greek (el) |
| P1: public release target | P0 plus es, it, fr, de, pt |
| Next candidates | Turkish (relevant in Cyprus), Ukrainian |

We want all 56 translation directions between the eight languages, but claim none until it is confirmed. The six EL/RU/EN directions are checked first; step 1 also measures Spanish (D-25). Check `el-GR` and `el-CY`, `en-GB` and `en-US`, `pt-PT` and `pt-BR`, and Spanish regional variants separately: a model that knows a language may still not understand an accent. Interface languages are independent of speech languages: at least EN and RU for testing, all eight with human review for release.

## How far to trust the data

| Label | Meaning |
|---|---|
| **measured** | Our own run, with versions, device, date and log |
| **upstream claim** | The author or vendor says so |
| **estimate** | Calculated from claims or assumptions |
| **untested** | Nobody has checked it; `UNVERIFIED` in data files |
| **NOT RUN** | A planned test that has not been executed |

Posts on Hacker News or Reddit are useful leads and first-hand experience, never proof of performance.

## What we record for every candidate

| Group | Fields |
|---|---|
| Identity | URL, check date, commit or tag, file hashes |
| Licenses | Code, weights, tokenizers, phonemizers, dictionaries, datasets, voices; redistribution and store compatibility |
| Footprint | Exact compressed and unpacked size, RAM, cold and warm start, hardware support |
| Behaviour | True streaming or window reprocessing, partial and stable output, timestamps, confidence |
| Coverage | All eight languages, 56 translation directions |
| Operations | Offline guarantees, mobile builds, maintenance and open issues |
| Results | Benchmark results with the machine log |

Read the original license, not a repository badge. GPL, AGPL, BSL, OpenRAIL, non-commercial and CC terms and store rules are analysed separately: a free app is not exempt. Permissive components are preferred; others need documented permission to distribute and the owner's agreement. Closed system APIs are kept apart from the open-source core. Never promise that all weights are fully open source if licenses restrict them.

## Build, fork or reuse

- Test the best existing products on a physical device in airplane mode before deciding.
- Give a verdict with reasons. Do not bend them to justify writing our own.
- Take no code from closed-source or incompatibly licensed projects.
- Look for a way to contribute upstream instead of duplicating work.

## Sources {#sources}

External links from the first research plan, by topic. Newer research keeps its links next to each claim: [delay](/dev/research/latency), [recognition](/dev/research/recognition), [translation](/dev/research/translation), [voices and audio](/dev/research/voices-and-audio), [competitors](/dev/research/competitors). Check date: **2027-01-01**. The main ones were compared with public descriptions that day; the rest are starting points. Neither is a pinned dependency: record tags, commits, model versions and licenses before use.

### Recognition, language ID, streaming

| Link | Note |
|---|---|
| [TinyASR and TinyLID](https://github.com/dkaraush/tinyasr) | Streaming ASR and separate LID |
| [TinyASR model catalogue](https://github.com/dkaraush/tinyasr/blob/main/web/index.html) | Language grouping; English insertions depend on package |
| [Nemotron Labs Unified ASR 0.6B](https://huggingface.co/nvidia/nemotron-labs-unified-asr-0.6b) | Streaming candidate |
| [SimulStreaming](https://github.com/ufal/SimulStreaming) | Simultaneous decoding research code |
| [Apple SpeechAnalyzer](https://developer.apple.com/documentation/Speech/SpeechAnalyzer) | System recognition on iOS |

### Translation

| Link | Note |
|---|---|
| [TinyTranslate](https://github.com/dkaraush/tinytranslate) | Compact modular MT, early stage |
| [ML Kit translation](https://developers.google.com/ml-kit/language/translation/) | English pivot and attribution |
| [ML Kit terms and privacy](https://developers.google.com/ml-kit/terms) | Metrics collection |
| [ML Kit data disclosure](https://developers.google.com/ml-kit/android-data-disclosure) | Required if we ever use it |
| [ML Kit translation attribution](https://developers.google.com/ml-kit/language/translation/translation-terms) | Attribution rules |
| [ML Kit GenAI Speech Translation](https://developers.google.com/ml-kit/genai/speech-translation/android) | Alpha API via AICore |
| [SpeechTranslator reference](https://developers.google.com/android/reference/kotlin/com/google/mlkit/genai/speechtranslation/SpeechTranslator) | Two-way session, audio output |
| [Apple TranslationSession](https://developer.apple.com/documentation/Translation/TranslationSession) | Local, but collects usage metrics |

### Voice

| Link | Note |
|---|---|
| [Supertonic in sherpa-onnx](https://k2-fsa.github.io/sherpa/onnx/tts/supertonic.html) | Supertonic 3 and INT8 |
| [Supertonic 3 model card](https://huggingface.co/Supertone/supertonic-3) | Weights and license |
| [Russian samples](https://k2-fsa.github.io/sherpa/onnx/tts/all/Russian/supertonic-3-ru.html) | Audio examples |
| [Greek samples](https://k2-fsa.github.io/sherpa/onnx/tts/all/Greek/supertonic-3-el.html) | Audio examples |
| [Silero models](https://github.com/snakers4/silero-models) | Russian stress and homographs |

### Existing products

| Link | Note |
|---|---|
| [Offline Translator](https://github.com/DavidVentura/offline-translator) | Android, local packs |
| [Glose](https://apps.apple.com/us/app/glose-transcribe-translate/id6845801950) | Local captions, optional cloud |
| [EarPal](https://apps.apple.com/us/app/earpal-translator/id6761786603) | Claims local processing, paid voice |

### Literature

| Link | Note |
|---|---|
| [CoVoGER, EMNLP 2025](https://aclanthology.org/2025.emnlp-main.320/) | Generative error correction |
| [Inverted Projection, IWSLT 2021](https://aclanthology.org/2021.iwslt-1.28/) | Robust speech translation |
| [ASR errors and MT, AMTA 2014](https://aclanthology.org/2014.amta-researchers.20/) | Impact of error classes |
| [Error detection, IWSLT 2012](https://aclanthology.org/2012.iwslt-papers.1/) | Interactive resolution |
| [Columbia speech projects](https://www.cs.columbia.edu/speech/projects.cgi?view=classic) | Code switching |

### Audio, storage and model delivery

| Link | Note |
|---|---|
| [iOS A2DP option](https://developer.apple.com/documentation/avfaudio/avaudiosession/categoryoptions-swift.struct/allowbluetootha2dp) | Headphone route |
| [Android AudioRecord](https://developer.android.com/reference/android/media/AudioRecord) | Capture |
| [Foreground service types](https://developer.android.com/develop/background-work/services/fgs/service-types) | Microphone service rules |
| [Apple-hosted asset packs](https://developer.apple.com/documentation/backgroundassets/downloading-apple-hosted-asset-packs) | Claimed limit 200 GB compressed per app; not one file or free device space |
| [Asset packs overview](https://developer.apple.com/help/app-store-connect/manage-asset-packs/overview-of-apple-hosted-asset-packs/) | OS and pack requirements |
| [Managed asset packs](https://developer.apple.com/documentation/backgroundassets/creating-managed-asset-packs) | How to create |
| [On-demand resources limits](https://developer.apple.com/help/app-store-connect/reference/app-uploads/on-demand-resources-size-limits) | ODR deprecation |
| [Play Asset Delivery](https://developer.android.com/guide/playcore/asset-delivery) | Described mainly for games; test in Play Console |
| [PAD integration](https://developer.android.com/guide/playcore/asset-delivery/integrate-java) | Implementation |
| [Feature Delivery on demand](https://developer.android.com/guide/playcore/feature-delivery/on-demand) | Alternative; no executable code in models |
| [Google Play size limits](https://support.google.com/googleplay/android-developer/answer/9859372) | Limits |
| [SQLCipher](https://github.com/sqlcipher/sqlcipher) | Preferred; verify real linking, WAL, FTS, migrations, release build |
| [SQLCipher Community terms](https://www.zetetic.net/sqlcipher/community/) | BSD-style terms |
| [Keychain accessibility](https://developer.apple.com/documentation/Security/restricting-keychain-item-accessibility) | Key protection |

### Store rules

| Link | Note |
|---|---|
| [App Review Guidelines](https://developer.apple.com/app-store/review/guidelines/) | No build of this project has been reviewed |
| [Apple privacy and data use](https://developer.apple.com/support/user-privacy-and-data-use/) | Disclosure |
| [Getting featured](https://developer.apple.com/app-store/getting-featured/) | Featuring |
| [Featuring nominations](https://developer.apple.com/help/app-store-connect/manage-featuring-nominations/nominate-your-app-for-featuring/) | Nomination |

### Design: Apple

| Link | Note |
|---|---|
| [Preparing for iPhone Duo](https://developer.apple.com/iphone-duo/prepare/) | Preparation |
| [Designing for iPhone Duo](https://developer.apple.com/design/human-interface-guidelines/designing-for-iphone-duo) | HIG |
| [Adaptive layout Tech Talk](https://developer.apple.com/videos/play/tech-talks/111463/) | Video |
| [Prepare your app Tech Talk](https://developer.apple.com/videos/play/tech-talks/111461/) | Video |
| [HIG Layout](https://developer.apple.com/design/human-interface-guidelines/layout) | Layout |
| [Liquid Glass](https://developer.apple.com/documentation/technologyoverviews/liquid-glass) | Material |
| [iPad multitasking](https://developer.apple.com/documentation/uikit/multitasking-on-ipad-mac-and-apple-vision-pro) | Multiwindow |
| [Screenshot specifications](https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications) | Store |
| [Duo store announcement](https://developer.apple.com/news/?id=kkphp5qo) | News |

### Design: Android

Some current guides use Compose. Apply the principles with Views and WindowManager.

| Link | Note |
|---|---|
| [Foldables](https://developer.android.com/develop/adaptive-apps/guides/foldables/learn-about-foldables) | Basics |
| [Fold aware](https://developer.android.com/develop/adaptive-apps/guides/foldables/make-your-app-fold-aware) | Posture |
| [Responsive Views](https://developer.android.com/develop/ui/views/layout/responsive-adaptive-design-with-views) | Layout |
| [Window size classes](https://developer.android.com/develop/ui/views/layout/use-window-size-classes) | Breakpoints |
| [Two-pane Views](https://developer.android.com/develop/ui/views/layout/twopane) | Panes |
| [Activity embedding](https://developer.android.com/develop/ui/views/layout/activity-embedding) | Embedding |
| [FAB in Views](https://developer.android.com/develop/ui/views/components/floating-action-button) | Component |

### Architecture and UI platforms

| Link | Note |
|---|---|
| [KMP native UI](https://kotlinlang.org/docs/multiplatform/build-ios-android-app.html) | Shared logic, native UI |
| [Kotlin Multiplatform](https://kotlinlang.org/docs/multiplatform.html) | Docs |
| [Android architecture](https://developer.android.com/topic/architecture) | Guide |
| [Recommendations for Views](https://developer.android.com/topic/architecture/views/recommendations-views) | Guide |
| [UI layer for Views](https://developer.android.com/topic/architecture/views/ui-layer) | Guide |
| [SwiftUI](https://developer.apple.com/documentation/swiftui) | Docs |
