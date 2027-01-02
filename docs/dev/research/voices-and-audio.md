# Voices and audio

As of 2027-01-01 we found no voice that covers Greek, Russian and English with clear terms, proven speed on a phone and continuing support. Supertonic 3 is still the only compact candidate for all three, but its maker has archived it. The owner therefore chose a separate best voice for each language, and allowed non-commercial ones ([ADR 0008](/dev/adr/0008-language-packs)). Below: voices, output delay, background work and model delivery. Our first run of the voices on a Mac is [below](#first-run-of-the-voices), speed on phones is [here](/dev/research/phone-test#voices); the rest we have not measured ourselves.

## First run of the voices

On 2027-01-02 we spoke the same 30 phrases in 61 voices on a Mac. The owner rated some of them without knowing the names: [ratings and samples](/dev/research/listen). The Greek and Spanish phrases have not been checked by a native speaker.

| Engine | Languages | Work per second of sound, Mac | Usual whole phrase, Mac |
|---|---|---|---|
| Silero v5 CIS base | RU | 0.008 s | 24 ms |
| Piper | EL, RU, ES | 0.02–0.03 s | 59–63 ms |
| Pokka Mini | RU, EN, ES | 0.028 s | 69 ms |
| Pocket TTS, INT8 | EL | 0.14 s | 353–404 ms |
| Supertonic 3, INT8 | all four | 0.19 s | 565–686 ms |

One run, processor only, one or two voices per engine: Silero and Pokka in Russian, Piper and Supertonic in Russian and Greek, Pocket TTS in Greek. These numbers say nothing about speed on a phone, but the order is clear: Supertonic is about seven times slower than Piper.

Then TinyASR listened to the voices. Voices of one language differ little in misheard words, and the recognizer makes errors of its own, so this does not measure how pleasant a voice is. Something else stands out:

- **Supertonic is weak on Russian numbers.** With both chosen voices “15%” is recognized as 50% or 53%, “1987” as another year, and “sixty” as “6:10”. Piper, Pokka and Silero do not do this on these phrases. It has to be confirmed by ear.
- **Numbers are better turned into words by our own code.** Only Silero said “2 tablets” with the right Russian form, because it was given the number as a word.
- **In Greek** “7:45” was understood with only one of the seven voices on the listening page. Whether the voice or the recognizer is wrong is unknown.

`NOT_RUN`: Pocket TTS in Spanish (the license of the ready voice sample is not stated), Kokoro (needs MediaPipe, which sends usage statistics to Google by default), system voices. Speed on phones and time to first sound are in the [phone test](/dev/research/phone-test#voices).

Greek Pocket TTS was given two voice samples from its authors, `eleni` and `kostas`. They say these are Mozilla Common Voice recordings (CC0). The model runs through our own code, so it may sound different in the authors’ version.

Script: `benchmarks/voice_bench.py`, phrases: `benchmarks/fixtures/voice-phrases.json`.

### The Greek voice

The owner does not speak Greek and asked us to choose by an automatic check (D-49). Three recognizers listened to 13 voices, 30 phrases each. The table shows the share of words they misheard; lower is better.

| Voice | TinyASR | Cohere Nano | Whisper turbo | Average |
|---|---|---|---|---|
| **Supertonic 8, male** | 3.4% | 3.4% | 6.3% | **4.4%** |
| Supertonic 6, male | 3.9% | 3.4% | 6.3% | 4.5% |
| **Supertonic 4, female** | 4.8% | 3.4% | 8.2% | **5.5%** |
| Pocket TTS, kostas | 6.8% | 4.8% | 7.7% | 6.4% |
| Piper, rapunzelina | 8.2% | 6.3% | 12.1% | 8.9% |
| Pocket TTS, eleni | 10.1% | 8.7% | 11.6% | 10.1% |

The other seven Supertonic voices got 5.6 to 8.5%. The phrases hold only about 200 words, so a gap of 1–2 points settles nothing: 8 and 6 are equal. The check shows how clear a voice is, not how pleasant. The Greek voices have no long pauses inside a phrase, which the owner disliked in other languages: the longest is 0.46 s.

Supertonic is the slowest of our engines. On phones [five steps instead of eight](/dev/research/phone-test#voices) are enough for it. Pocket TTS cannot replace it on a weak phone, because it falls behind there.

## Voices for Greek, Russian and English

| Voice | EL / RU / EN | Download size | Terms | Main problem |
|---|---|---|---|---|
| [Supertonic 3, INT8](https://huggingface.co/csukuangfj2/sherpa-onnx-supertonic-3-tts-int8-2026-05-11/tree/main) | yes / yes / yes | 145 MB | OpenRAIL-M | Archived upstream |
| [Piper](https://huggingface.co/rhasspy/piper-voices) | yes / yes / yes | 63 MB per voice | Per voice; GPL phonemizer | Licenses |
| [Pocket TTS Greek](https://huggingface.co/myned-ai/pocket-tts-greek/tree/main) | yes / no / separate model | 438 MB, FP32 | CC BY 4.0 | Community model |
| [Silero v5 Russian](https://github.com/snakers4/silero-models) | no / yes / not checked | not found | Non-commercial, allowed as a separate pack | Size, mobile build |
| [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M/raw/main/VOICES.md) | no / no / yes | not checked | Apache-2.0 | No Greek, no Russian |
| System voices | depends on device | not counted in our limit | OS | Quality, offline use |

### Supertonic 3

- **Size.** The INT8 files in the sherpa-onnx package add up to 145,295,768 bytes (145 MB, 139 MiB), counted from the file list. The [original FP32 ONNX files](https://huggingface.co/api/models/Supertone/supertonic-3/tree/main?recursive=true) add up to 398 MB. The figure of about 105 MB used earlier is wrong.
- **Total size (estimate).** With this voice, three languages need about 520 MB and all eight about 700 MB. The full table is in [ADR 0003](/dev/adr/0003-size-budget).
- **Support.** The [source repository is archived](https://github.com/supertone-oss-archive/supertonic): development and support have ended, with no fixes or security patches. Weights are still downloadable.
- **License.** [BigScience Open RAIL-M](https://huggingface.co/Supertone/supertonic-3/raw/main/LICENSE). We would have to pass its use restrictions on to users and ship the license text.
- **Greek quality (upstream claim).** The [README](https://raw.githubusercontent.com/supertone-oss-archive/supertonic/main/README.md) gives a Greek word error rate of 3.54 on Minimax-MLS-test (2.96 for OmniVoice, 3.22 for VoxCPM2). It shows how well a recognizer understands the speech, not how natural it sounds. We found no independent report on Greek. Cypriot is untested.

::: warning Two license clauses affect an interpreter
The license forbids presenting generated content without saying it is machine generated, and forbids using the model for information in justice, law enforcement, immigration or asylum processes. The guide and store text would have to say both.
:::

### Piper voices and licenses

Each Greek or Russian model file is about 63 MB. The license depends on the training data of the voice.

| Voice | Dataset license | Usable for us |
|---|---|---|
| [el rapunzelina](https://huggingface.co/rhasspy/piper-voices/raw/main/el/el_GR/rapunzelina/medium/MODEL_CARD) | CC0 | yes |
| [el joy](https://huggingface.co/rhasspy/piper-voices/raw/main/el/el_GR/joy/medium/MODEL_CARD) | CC BY-NC 4.0 | only as a non-commercial pack |
| [ru denis](https://huggingface.co/rhasspy/piper-voices/raw/main/ru/ru_RU/denis/medium/MODEL_CARD) | CC0 | yes |
| [ru ruslan](https://huggingface.co/rhasspy/piper-voices/raw/main/ru/ru_RU/ruslan/medium/MODEL_CARD) | CC BY-NC-SA 4.0 | only as a non-commercial pack |
| [ru irina](https://huggingface.co/rhasspy/piper-voices/raw/main/ru/ru_RU/irina/medium/MODEL_CARD) | unknown | no |

The maintained engine, [piper1-gpl](https://github.com/OHF-Voice/piper1-gpl), is GPL-3.0, and the [espeak-ng](https://github.com/espeak-ng/espeak-ng) phonemizer Piper relies on is GPL 3 or later. Our code is Apache-2.0, so shipping this path needs a license decision. Whether a sherpa-onnx Piper build can avoid the GPL part is unverified.

### Russian stress, homographs and numbers

- [Silero's repository license](https://raw.githubusercontent.com/snakers4/silero-models/master/LICENSE) is CC BY-NC-SA 4.0. The v5 Russian voices with automatic stress fall under it. Only the CIS base models are MIT, and they need stress marks in the input.
- [silero-stress](https://github.com/snakers4/silero-stress) is a separate MIT package of about 50 MB. Upstream claims an F1 of 0.92 on about 2,200 homographs. Whether Supertonic reacts correctly to stress marks is untested.
- Supertonic claims to read numbers and currency without pre-processing, but the published examples are English. Greek and Russian numbers are untested. Plan to expand numbers to words in our own code and test prices first.

### Newest releases, October 2026 to 2027-01-01

Telegram released speech **recognition** ([TinyASR](https://t.me/s/durov)) and an early text [translator](https://github.com/dkaraush/tinytranslate). We found no Telegram voice synthesis or speech-to-speech model in its [Hugging Face account](https://huggingface.co/api/models?author=TelegramMessenger), the [author's repositories](https://api.github.com/users/dkaraush/repos?sort=pushed&per_page=12), its blog or its founder's channel.

| Model | EL / RU | Size | Why not now |
|---|---|---|---|
| [ZONOS3-Mini](https://huggingface.co/Zyphra/ZONOS3-Mini) | yes / yes | about 1.1 GB, GGUF model and codec (estimate) | Exceeds the whole limit by itself |
| [ZONOS3-Small](https://huggingface.co/Zyphra/ZONOS3-Small) | yes / yes | 61B parameters | Not a phone model |
| [Orin TTS](https://huggingface.co/iForge-Technologies/Orin-TTS) | yes / yes | 192 MB | Files look like a relabelled Supertonic 3 |
| [Pokka Mini](https://huggingface.co/bgub/pokka) | no / yes | 162 MB, Q8 | No Greek |
| [NeuTTS Mini 1](https://huggingface.co/neuphonic/neutts-mini-1) | no / no | 80 MB | Neither language |
| [Gradium Phonon](https://gradium.ai/blog/phonon-15-languages-dec-2026) | no / no | 40M per language | Neither language |
| [Mat-TTS v3](https://huggingface.co/matreek/mat-tts-v3) | no / yes | 407 MB, INT8 | Slower than real time on a PC CPU |
| [Zubr TTS 2](https://huggingface.co/Zubr-AI/zubr-tts-2-multilingual) | no / yes | 0.6B parameters | No Greek, large |
| [GigaEdge TTS](https://huggingface.co/drakulavich/gigaedge-tts-ru) | no / yes | 280 MB | Russian only |
| [Chotu](https://huggingface.co/KingNish/Chotu-TTS-v0.3), [caramel-2](https://huggingface.co/naklecha/caramel-2) | no / no | 1 MB, 2.4 GB | English only |

Hugging Face language tags are not reliable: NeuTTS Mini 1 appears in Greek and Russian filters but its card lists neither. Two more models are worth a listening test: the Greek [Pocket TTS](https://huggingface.co/myned-ai/pocket-tts-greek) (28 September 2026, about 110M parameters, streaming; its authors say Cypriot was judged by ear only) and the 160 MB [Echo Greek ONNX pack](https://huggingface.co/stavros-gnp/echo-pocket-tts-onnx).

### Streaming and time to first sound

| Engine | Streaming | Phone evidence | Source type |
|---|---|---|---|
| Supertonic 3 INT8 | Not documented inside a phrase | RTF 1.06–1.20 on Snapdragon 685, under 0.50 on stronger chips | [One developer](https://dev.to/fromych1/shipping-25-offline-neural-tts-voices-on-a-180-android-phone-in-flutter-supertonic-3-piper-cik) |
| Piper | Not documented inside a phrase | RTF 0.29–0.33 on Snapdragon 685 | Same developer |
| Pocket TTS | Yes | About 200 ms to first chunk, device not stated | [Upstream claim](https://github.com/kyutai-labs/pocket-tts) |
| System voices | Buffer callbacks | Android system voice RTF under 0.10 | Same developer |

RTF is synthesis time divided by audio length; above 1 the voice cannot keep up. We found no iPhone figure for Supertonic 3. Until we measure it, we assume that a whole phrase or clause is synthesized at once, so we cut text into short clauses.

System voices need no download. iOS can [write speech to buffers](https://developer.apple.com/documentation/avfaudio/avspeechsynthesizer); Android marks voices that [need a network](https://developer.android.com/reference/android/speech/tts/Voice). Which Greek and Russian voices work offline on our test phones is unverified.

## Output delay

Measured delay runs from under a tenth of a second over a wire to almost half a second over Bluetooth. These are tap-to-sound times from different years and setups, so they include touch delay and are not directly comparable.

| Route | Figure | Conditions | Source |
|---|---|---|---|
| Wired | 61 ms | 2016 test app | [Coyle](https://stephencoyle.net/airpods) |
| Built-in speaker | 83 ms | iPad Pro, 2022 | [Notebookcheck](https://www.notebookcheck.net/AirPods-Pro-2-Apple-s-latest-TWS-earbuds-offer-significantly-lower-Bluetooth-latency-than-their-predecessors.670224.0.html) |
| AirPods Pro 2 | 126 ms | Same test | Same |
| Android A2DP | 244–484 ms, depending on the phone | Four phones, 2021 | [SoundGuys](https://www.soundguys.com/android-bluetooth-latency-22732/) |
| LE Audio | not found | No measured end-to-end figure | unverified |

In the SoundGuys test the codec averages were SBC 308, aptX 316, LDAC 324 and AAC 369 ms. Newer phones may be better; we need to measure ours. We found no figure for AirPods Pro 3.

## Microphone and headphones

For live translation, use the phone microphone and A2DP headphones.

- Classic Bluetooth lowers audio quality once the headset microphone is used; A2DP itself is [output only](https://developer.apple.com/documentation/avfaudio/avaudiosession/categoryoptions-swift.struct/allowbluetootha2dp). If one device offers both and both options are set, iOS prefers HFP, so set only A2DP.
- iOS 26 adds [`bluetoothHighQualityRecording`](https://developer.apple.com/documentation/avfaudio/avaudiosession/categoryoptions-swift.struct/bluetoothhighqualityrecording) for some AirPods. Apple says it is **not supported in the European Union**, may add input delay and is not recommended for real-time communication. Do not build on it.
- Android selects a headset microphone with [`setCommunicationDevice`](https://developer.android.com/develop/connectivity/bluetooth/ble-audio/audio-manager). LE Audio allows input and output up to [32 kHz](https://developer.android.com/develop/connectivity/bluetooth/ble-audio/overview) on Android 13 and later, if both ends support it.
- Distance costs accuracy. On the AMI meeting corpus, a [2013 study](https://www.cstr.ed.ac.uk/downloads/publications/2013/Swietojanski_ASRU2013.pdf) reports word error of 26.7% with headset microphones and 55.4% with one distant microphone. These were not phones or current models. Test our phones at 0.3, 1 and 3 m.

## Background work and heat

- **iOS.** Background playback needs the [audio background mode](https://developer.apple.com/documentation/avfoundation/configuring-your-app-for-media-playback). Continuous recording with a locked screen must be proven on a device; the pages we opened do not spell out its conditions.
- **Android.** A microphone foreground service [must be started while the app is visible](https://developer.android.com/develop/background-work/services/fgs/restrictions-bg-start). The [six-hour limit](https://developer.android.com/develop/background-work/services/fgs/timeout) applies to `dataSync` and `mediaProcessing`, not to microphone or playback.
- **Heat.** We found no study of speech models running continuously on phones. For a language model, [one paper](https://arxiv.org/abs/2603.23640) reports an iPhone 16 Pro losing nearly half its throughput within two runs. A 60-minute run is required before any battery or speed promise.

## Model delivery

- **Apple.** Apple-hosted managed packs use [`AssetPackManager`](https://developer.apple.com/documentation/backgroundassets/assetpackmanager), available from **iOS 26.0**. The Background Assets framework itself starts at iOS 16, for self-managed use. Limits are [200 GB and 200 packs](https://developer.apple.com/help/app-store-connect/reference/app-uploads/apple-hosted-asset-pack-size-limits).
- **Google.** The Play Asset Delivery pages talk about games. For models in any app, Google documents [Play for On-device AI](https://developer.android.com/google/play/on-device-ai): AI packs up to 1.5 GB each, 4 GB in total, library version `0.1.1-alpha01`. Only an upload to the internal track will show whether Play accepts our app.
- **Data.** The [Play Asset Delivery page](https://developer.android.com/guide/playcore/asset-delivery) states that device metadata and app version are collected to serve packs. The AI library also falls under Play Core terms. The owner accepted this as a narrow exception for pack delivery ([ADR 0008](/dev/adr/0008-language-packs)).

## What we do not know and how we will test it

| Unknown | Experiment |
|---|---|
| Greek, Cypriot and Russian voice quality | Blind listening to the same 30 phrases per voice |
| Time to first sound | Measure each voice on the three test phones |
| Numbers and stress | Run a list of prices and homographs through every voice |
| Headphone delay | Loopback recording for each route |
| Locked screen, heat | 60-minute run on each phone |

All sources were opened on 2027-01-01.
