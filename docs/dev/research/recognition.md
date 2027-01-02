# Recognition

S1 tests every recognition model that fits on a phone: the current list is in [Models for the phone](/dev/research/phone-models#recognition). This page is the first round of research: why we start with TinyASR, what else we looked at, and what to use for voice activity (VAD) and language identification (LID). Sources were opened on 2027-01-01. Our own measurements are in [First results on a Mac](/dev/research/first-run); here every number is an **upstream claim** unless marked **estimate**.

## First shortlist

1. **TinyASR** (Telegram), packs `el` and `en-ru-uk`: the only candidate found that streams, covers Greek, Russian and English, has published mobile integration and costs about 35 MB per pack. This is the product candidate.
2. **Nemotron 3.5 ASR Streaming 0.6B** through sherpa-onnx: a streaming model for comparison. Greek is only "adaptation-ready", and the weights take most of the 1 GB limit.
3. **TranscribePsy2-0.6B, 4-bit** (431 MB): a model for comparison that cannot stream. We will use it to test mixed speech and a possible second pass.

**Main risk:** Greek speech with English words. The `el` pack has no English token block, each session takes exactly one language, and nobody has published an EL+EN measurement.

::: warning No confidence score and no N-best in TinyASR
The public C API returns words with timestamps and an end-of-turn probability, but no confidence. [Hedged output](/dev/adr/0002-hedged-output) cannot be built on it without changing the library.
:::

## What we found out about TinyASR

| Question | Finding |
|---|---|
| Exists | Yes: [code](https://github.com/dkaraush/tinyasr), [weights](https://huggingface.co/TelegramMessenger/TinyASR) |
| Age | Repository 2026-11-09, weights 2026-12-17 |
| Last commit seen | `82df8aaa`, 2027-01-01 |
| License, code and weights | Apache-2.0 for both; moved from GPL-3.0 |
| Training data | Mainly YODAS v3, CC BY 3.0: attribution needed |
| Streaming | 320 ms chunks; open sentence re-decoded every 0.32 s or more |
| Memory | About 120 MiB per model |
| Speed | About 48x real time on Galaxy Z Fold7, full-context pass only |
| iOS and Android | Rust static library with C API; Telegram iOS source uses it |
| Word timestamps | Yes |
| Hotwords | Context text, up to 32 phrases; no explicit phrase list in C API |

Algorithmic delay is the 320 ms chunk plus compute (**estimate** from [session.rs](https://github.com/dkaraush/tinyasr/blob/main/src/session.rs)). No iPhone speed and no live-mode accuracy are published. A bug that hurt live text ([#162](https://github.com/dkaraush/tinyasr/issues/162)) was closed on 2026-12-31: pin a commit after it.

Two open reports to weigh: a static [security audit](https://github.com/dkaraush/tinyasr/issues/176) (1 critical, 8 high, not verified by us) and an [independent Mac comparison](https://github.com/dkaraush/tinyasr/issues/135) where Apple was better on clean English (6.6 against 8.4 WER) and TinyASR was about equal or better in far-field English.

The Telegram iOS repository contains a [TinyASR dictation engine](https://github.com/TelegramMessenger/Telegram-iOS/tree/master/submodules/TelegramUI/Components/Chat/ChatInputDictationEngine/Sources) for dictation and voice messages. According to its [design note](https://github.com/TelegramMessenger/Telegram-iOS/blob/master/docs/superpowers/specs/2026-11-16-tinyasr-server-models-design.md), the models are downloaded from Telegram servers. Use in the Android client is **unverified**. We found no other Telegram model for recognition, VAD or LID: TinyLID was merged into TinyASR.

### Accuracy and size

| Language (pack) | FLEURS WER | Common Voice 17 WER | Download |
|---|---|---|---|
| Greek (`el`) | 10.6 | 9.2 | 35.8 MB |
| Russian (`en-ru-uk`) | 5.1 | 7.6 | 33.4 MB |
| English (`en-ru-uk`) | 7.8 | 13.5 | same file |

The numbers are the authors' own, from the [README](https://github.com/dkaraush/tinyasr#models). With VAD (1.9 MB) and LID (3.9 MB), the three languages are a **75 MB** download. All eight target languages (`el`, `en-ru-uk`, `en-es-it-pt`, `fr-de`, VAD, LID) come to **139.5 MB**.

## Mixed Greek and English

What the files show:

- `en-ru-uk`: Russian sessions may output the English token block ([model.rs](https://github.com/dkaraush/tinyasr/blob/main/src/model.rs)), so RU+EN in one phrase is possible in principle. One user [reports](https://github.com/dkaraush/tinyasr/issues/85) 5 of 9 English IT terms right with `ru` (synthetic audio), against 9 of 9 for Whisper large-v3-turbo.
- `el`: one language block. It holds some Latin pieces (104 of about 1,050 [tokens](https://huggingface.co/TelegramMessenger/TinyASR/blob/main/checkpoints/float32/el/tokens.json)), mostly short fragments. Quality on English insertions is **untested**.

| Option | Extra size and memory | Weak point |
|---|---|---|
| Measure `el` as is | none | May transliterate or drop English |
| Run `el` and `en-ru-uk` together | +33 MB, +120 MiB RAM | No confidence to merge the two results |
| Switch pack by LID | +4 MB | Cannot handle a word inside a phrase |
| Fine-tune `el` with an English block | a few MB (**estimate**) | Needs data and training work |

Fine-tuning is realistic: float32 checkpoints and training code are published, and a [Persian–English pull request](https://github.com/dkaraush/tinyasr/pull/116) reports mixed-speech word errors falling from 288 to 167 on 959 words (its own local test).

We found only one study of Greek–English speech itself ([Sophea, 2026](https://arxiv.org/abs/2609.13498)), and it shows how hard this is: on its code-switched benchmark WER is 59.74, 42.83 and 45.40 for three large recognizers, and 23.84 when the three models vote. The same paper reports 9.79 for Whisper turbo with decoding changes, so results depend heavily on the test set.

## Other candidates

### Can run on a phone

| Candidate | EL / RU / EN | Streaming | Size and license | Verdict |
|---|---|---|---|---|
| [Nemotron 3.5 0.6B](https://huggingface.co/nvidia/nemotron-3.5-asr-streaming-0.6b) | weak / yes / yes | yes, 80–1120 ms | 677–742 MB, OpenMDW-1.1 | Slightly over the size limit |
| [TranscribePsy2 0.6B](https://huggingface.co/qvac/TranscribePsy2-0.6B) | yes / yes / yes | no | 431 MB q4, Apache-2.0 | For comparison |
| [TranscribePsy 250M EU](https://huggingface.co/qvac/TranscribePsy-250M-EU) | weak / yes / yes | no | 1,016 MB float, Apache-2.0 | Reject: Greek WER 32.8 on Common Voice |
| [Parakeet TDT 0.6B v3](https://huggingface.co/nvidia/parakeet-tdt-0.6b-v3) | yes / yes / yes | chunked | 714 MB q8, CC-BY-4.0 | Reject: Greek WER 20.7 |
| [Cohere Transcribe 2 Nano](https://huggingface.co/CohereLabs/cohere-transcribe-2.0-nano) | yes / **no** / yes | no | 912 MB, Apache-2.0 | Reject: no Russian |
| Whisper turbo ([whisper.cpp](https://github.com/ggml-org/whisper.cpp), WhisperKit) | yes / yes / yes | window re-run | 574 MB q5, MIT | To test: q5 fits on a phone |
| [Vosk](https://alphacephei.com/vosk/models) `el-gr-0.7` | yes / no / no | yes | 1.1 GB, Apache-2.0 | Reject: server model |

Sizes come from file listings; we did not measure memory. Smaller quantizations may exist or can be made, but their accuracy is unknown.

### Platform recognizers

| Option | Finding | Verdict |
|---|---|---|
| Apple on-device dictation | [Apple's list](https://www.apple.com/ios/feature-availability/) has Russian and English, **no Greek** | Reject for Greek |
| Apple `SpeechTranscriber` | Locales are queried on the device; Greek and Russian **unverified** | Check on iPhone |
| Android on-device `SpeechRecognizer` | Languages depend on the installed service; offline guarantee **unverified** | Reject as the main path |

Apple's classic API may need the network for some languages ([docs](https://developer.apple.com/documentation/speech/sfspeechrecognizer)). The Android [reference](https://developer.android.com/reference/android/speech/SpeechRecognizer) offers confidence, alternatives and language detection as optional results. On 2027-01-01 it also marked `createOnDeviceSpeechRecognizer` deprecated at API level 10000 (a preview level); recheck before relying on it.

### Releases from October 2026 to today

| Release | Date | Why in or out |
|---|---|---|
| TinyASR | 12-17 | In |
| TranscribePsy and TranscribePsy2 | 10-14, 12-01 | 0.6B for comparison; `EU-sub` has no EL or RU |
| [Cohere Transcribe 2](https://cohere.com/blog/transcribe-2) | 12-04 | No Russian |
| [ILSP Cypriot Whisper](https://huggingface.co/ilsp/Cypriot_Greek_whisper) | 10-14 | Research baseline, 967 MB for small |
| [Trelis Streaming 2](https://huggingface.co/Trelis/streaming-transcription-2) | 12-30 | Streams EL/RU/EN, but 1.6 GB even at Q4 |
| [VoxNexus-ASR-v1](https://arxiv.org/abs/2612.14803) | 12-09 | English and Mandarin only |
| [argmaxinc/tinyasrkit](https://huggingface.co/argmaxinc/tinyasrkit) | 12-30 | Empty placeholder repository |
| [Qwen-Audio-4](https://www.marktechpost.com/2026/12/31/qwen-audio-4-live-asr-tts/), MAI-Transcribe-2.5 | 12-30, 12-03 | Cloud only |

Older families also rejected: Moonshine (no Greek or Russian recognition), Kyutai STT (English and French), Voxtral Mini Realtime (no Greek, 8.9 GB), Qwen3-ASR 0.6B (Greek WER 48.13 in Cohere's table). Dates are 2026.

## Greek and Cypriot Greek

Greek accuracy varies a lot between sources. They use different test code and text normalisation, so do not rank rows from different sources against each other.

| Model | Greek FLEURS WER | Measured by |
|---|---|---|
| TinyASR `el` | 10.6 | its authors |
| Cohere Transcribe 2 Nano | 7.38 | Cohere |
| Whisper large-v3 | 11.11 | Cohere |
| Parakeet TDT 0.6B v3 | 20.70 / 34.76 | NVIDIA / Cohere |
| Nemotron 3.5, lowest delay | 35, after fine-tuning 24 | [NVIDIA](https://huggingface.co/blog/nvidia/fine-tuning-nemotron-35-asr) |

**Cypriot Greek is much harder, and we found no streaming model for it that would fit on a phone.**

| Setup | Cypriot WER | Source |
|---|---|---|
| Whisper small, not fine-tuned | 81.27 | [Klimi et al.](https://arxiv.org/abs/2612.03953) |
| Whisper small, curriculum fine-tune | 35.61 | same |
| Whisper large-v3, curriculum fine-tune | 24.89 | same |
| Whisper large-v3, fine-tune | 33.93 | [Stamou et al.](https://aclanthology.org/2026.dialres-1.30/) |

The ILSP checkpoints reach 33.37 at best, but were selected on test WER, so the figure is optimistic. TinyASR has **no** published Cypriot result.

| Data | Content | License |
|---|---|---|
| Common Voice Spontaneous Speech `el-CY` 23.0 | 10.9 h, 10 speakers | **unverified** |
| [RIK Cypriot collections](https://huggingface.co/Elormiden) | Broadcast data; size not checked | CC-BY-4.0 tag |
| [GRDD](https://github.com/StergiosCha/Greek_dialect_corpus) | Written text of four dialects | CC BY-SA 4.0 as shown on the page |

Check every dataset license and speaker consent before training on it.

## VAD, end of turn and language ID

| Component | Size | License | Verdict |
|---|---|---|---|
| [Silero VAD](https://github.com/snakers4/silero-vad) | 1.9 MB gzipped | MIT | Use |
| [TEN VAD](https://github.com/TEN-framework/ten-vad) | about 0.3–0.7 MB | Apache-2.0 plus non-compete terms | Reject |
| TinyASR end-of-turn head | inside the pack | Apache-2.0 | Of our two packs, only in `en-ru-uk` |
| [Smart Turn v3.2](https://huggingface.co/pipecat-ai/smart-turn-v3) | 8.7 MB | BSD-2-Clause | Has Russian, no Greek |
| TinyLID (in TinyASR) | 3.9 MB | Apache-2.0 | Use with thresholds |

The [checkpoint notes](https://huggingface.co/TelegramMessenger/TinyASR/blob/main/checkpoints/README.md) list an end-of-turn head only for `en-ru-uk` and `en-es-it-pt`. For Greek the library falls back to punctuation and up to 3 s of silence, so the app needs its own end-of-turn rule.

LID always names one of the candidates. The authors call the first seconds inaccurate and use thresholds of 0.85 at 1 s, 0.75 at 2 s and 0.6 from 5 s ([integration guide](https://github.com/dkaraush/tinyasr/blob/main/INTEGRATION.md)). The older [TinyLID table](https://github.com/dkaraush/tinylid) (58 languages) shows 45–76% accuracy at 1 s. Per-language Greek accuracy is **unverified**.

## What we do not know and how we will test it

| Unknown | Experiment in S1 |
|---|---|
| EL+EN and RU+EN quality | Record short and long insertions; compare `el`, both packs, TranscribePsy2 |
| Delay on real phones | First partial and final-text delay on iPhone and Android |
| Live-mode accuracy | Score streaming output, not only the second pass |
| Cypriot speech | Same test set for every candidate; report separately |
| Noise and far microphone | Mix in babble at fixed levels |
| Confidence | Prototype token scores from the decoder |
| Memory and battery | Two packs loaded, 30-minute session |
| Greek end of turn | Find a VAD silence threshold that does not cut speech off early |

## Sources

All links were checked on **2027-01-01**. Key files: TinyASR [README](https://github.com/dkaraush/tinyasr/blob/main/README.md), [LICENSE](https://github.com/dkaraush/tinyasr/blob/main/LICENSE), [tinyasr.h](https://github.com/dkaraush/tinyasr/blob/main/include/tinyasr.h), [models.json](https://huggingface.co/TelegramMessenger/TinyASR/blob/main/models.json), [file listing](https://huggingface.co/TelegramMessenger/TinyASR/tree/main/models). See also [mixed languages](/dev/research/translation-quality#mixed-languages) and [starting candidates](/dev/research/experiments).
