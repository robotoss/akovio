# Models for the phone

Here are all the models we found that can work offline on a phone, and what it takes to run each one on iOS and Android. Models that do not fit on a phone are not considered (D-34). Sources were opened on 2027-01-01.

::: warning Nothing has been run on a phone yet
Sizes come from file listings. Accuracy and speed are the authors' claims, and "fits" is our estimate. On phones the status of every model is `NOT_RUN`. What we measured on a Mac is in [First results](/dev/research/first-run).
:::

## What counts as suitable

- The app with one language pair stays within [1 GB](/dev/adr/0003-size-budget). Recognition gets about 660 MB, translation about 570–650 MB depending on the voice. One set cannot use both maximums at once.
- The license lets us [hand out the pack](/dev/adr/0008-language-packs), and no GPL code is linked into the app.
- The model knows at least one of the four languages of step 1. Each language may have its own model.

**First wave** can be tried on a Mac with an existing engine. **Second wave** needs conversion, a patch or a license answer first.

In the tables, **ready** means the engine has an official build for the system, **port** means a community build exists, and **adapt** means we have to build it ourselves. None of this proves that the model starts on our phones: that is task S1-10.

## Recognition

| Model | Languages | Size | iOS / Android | Main point |
|---|---|---|---|---|
| [TinyASR](https://github.com/dkaraush/tinyasr) | EL RU EN ES | 32–36 MB per pack | ready / adapt: write a JNI layer | Streams. No confidence; an open [pull request](https://github.com/dkaraush/tinyasr/pull/24) adds it |
| [Nemotron Labs Unified 0.6B](https://huggingface.co/nvidia/nemotron-labs-unified-asr-0.6b) | EL RU EN ES | 485 MB | port / adapt | Streams. Claimed Greek word error 13.4% offline, 19.4% at 0.32 s |
| [Cohere Transcribe 2 Nano](https://huggingface.co/CohereLabs/cohere-transcribe-2.0-nano) | EL EN ES | 335 MB | port / port | Best claimed Greek, 7.4%. Does not stream |
| [Whisper large-v3 turbo, q5](https://huggingface.co/ggerganov/whisper.cpp) | EL RU EN ES | 574 MB | ready / ready | Gives word probabilities. Does not stream |
| [Parakeet Redux, int4](https://huggingface.co/moondream/parakeet-redux) | EL RU EN ES | 388 MB | ready / ready | Claimed Greek error 32%, so mostly for the other three |
| [TranscribePsy2 0.6B, q4](https://huggingface.co/qvac/TranscribePsy2-0.6B) | EL RU EN ES | 431 MB | adapt / adapt | Does not stream |
| [GigaAM v4](https://huggingface.co/ai-sage/GigaAM-v4) | RU EN | 247 MB | ready / ready | Claimed Russian error 6.0%. This build does not stream |
| [GigaAM Multilingual v2](https://huggingface.co/handy-computer/gigaam-multilingual-v2-e2e-rnnt-gguf) | RU EN ES | 465 MB | port / port | One pack for 21 languages, DE, FR, IT and PT among them. No Greek. In Russian, level with GigaAM v4 [in quiet](/dev/research/first-run), more accurate [in heavy noise](/dev/research/noise) |
| [Canary 180M Flash](https://huggingface.co/nvidia/canary-180m-flash) | EN ES | 207 MB | ready / ready | Does not stream |

Second wave: Phonon-2.5 (156 MB), Omnilingual 300M, Greek fine-tunes of Cohere Nano and Whisper small, small streaming Vosk for Russian, Kroko for Spanish. Nemotron 3.5 is slightly over the limit at 677–682 MB, and its Greek is only "adaptation-ready".

### Which languages the big models know, and whether they can be fine-tuned

Of the eight release languages, Cohere Nano knows all but Russian, and GigaAM Multilingual v2 all but Greek. Together they cover all eight. Neither knows Turkish or Ukrainian.

Both can be fine-tuned: their licenses, Apache-2.0 and MIT, allow it. These are the authors' claims; we haven't fine-tuned anything.

| Attempt | Result |
|---|---|
| [Turkish, which Cohere Nano did not know](https://huggingface.co/ekremcet/cohere-transcribe-2.0-nano-tr) | 13.5% errors after training on 540 thousand phrases |
| [Greek, which it already knew](https://huggingface.co/Petrouil/cohere-transcribe-2.0-nano-greek) | 7.56% on FLEURS against 7.38% for the original: no gain there |
| [GigaAM](https://github.com/salute-developers/GigaAM) | The authors published fine-tuning code. We found no recipe for Multilingual v2 itself |

## Translation

| Model | Directions between EL, RU, EN, ES | Size | iOS / Android | Main point |
|---|---|---|---|---|
| [TinyTranslate](https://github.com/dkaraush/tinytranslate) | All 12 direct | about 70 MB for EL and RU | port, simulator only / port | No published Greek quality; [we measured it](/dev/research/first-run#translation) |
| [Firefox Translations](https://github.com/mozilla/translations) | 6 direct, 6 through English | about 115 MB for EL and RU | port / port, both in [translate-kit](https://github.com/duckduckgo/translate-kit) | Published Greek scores |
| [OPUS-MT tiny](https://huggingface.co/Helsinki-NLP/opus-mt_tiny_ell-eng) | 6 direct, 6 through English | about 50 MB per direction | adapt / adapt | Gives scores and several variants through CTranslate2 |
| [NLLB-200 600M, int8](https://huggingface.co/JustFrederik/nllb-200-distilled-600M-ct2-int8) | All 12 direct | 647 MB, barely fits | adapt / adapt | Non-commercial license |
| [LMT-60 0.6B](https://huggingface.co/NiuTrans/LMT-60-0.6B) | 6 with English; the rest are probably untrained | 484 MB | ready / ready | Accepts previous phrases in the prompt; the effect is untested |

Second wave: SMaLL-100 and M2M-100 (convert to int8 ourselves), direct Greek–Spanish OPUS models, quickmt, Argos. Hy-MT3 1.8B is out at its usual 1.35 GB. A 1.25-bit file of 462 MB exists, but it needs an unmerged llama.cpp patch and the authors' own scores drop most on newly added languages, Greek among them. MArMoT still has no license, and Wren-Translate does not make redistribution clear.

## Voice

| Model | Languages | Size | iOS / Android | Main point |
|---|---|---|---|---|
| [Supertonic 3](https://huggingface.co/csukuangfj2/sherpa-onnx-supertonic-3-tts-int8-2026-05-11) | EL RU EN ES | 145 MB | ready / ready | Male and female. No longer maintained |
| [Pocket TTS Greek](https://huggingface.co/myned-ai/pocket-tts-greek) | EL | 146 MB | adapt / port | Male and female, streams. Trained mostly on podcasts |
| [Pocket TTS Spanish](https://huggingface.co/haex-space/pocket-tts-sherpa-onnx) | ES | 146 MB | port / port | Streams. Only a female ready-made voice |
| [Kokoro](https://huggingface.co/litert-community/Kokoro-82M) | EN ES | 295 MB | ready / ready | Male and female |
| [Piper](https://huggingface.co/rhasspy/piper-voices) | EL RU EN ES | 63–77 MB per voice | adapt / adapt | Needs a phonemizer without GPL. No male Greek voice |
| [Silero v5 CIS base](https://huggingface.co/ttsfree/silero-v5-cis-base-nostress-onnx) | RU | 44 MB | adapt / adapt | Needs stress marks from another tool |
| [Pokka Mini](https://huggingface.co/bgub/pokka) | RU EN ES | 162 MB | adapt / adapt | Male and female, streams |

Second wave: Silero v5 Russian with automatic stress (non-commercial, and its export has to be built), Vosk TTS, Kitten TTS 2 (needs a phonemizer without GPL), MMS-TTS. NeuTTS Mini 1 and Phonon need someone to accept their terms before a download. We reject Orin TTS: its files look like a relabelled Supertonic 3, which is our inference from matching file hashes.

## AI help with meaning

**Postponed:** step 1 and the first release have no such layer ([ADR 0009](/dev/adr/0009-no-ai-repair)). The list stays so that we don't have to search again. Nobody has published how well any of these repairs Greek, Russian or Spanish speech errors.

| Model | Size | iOS / Android | Main point |
|---|---|---|---|
| [Qwen3.5 0.8B](https://huggingface.co/litert-community/Qwen3.5-0.8B) | 487 MB | ready, early preview / ready | Claimed peak memory on iPhone 17 Pro: 1.2 GB on the CPU, 5.5 GB on the GPU |
| [Qwen3 0.6B](https://huggingface.co/unsloth/Qwen3-0.6B-GGUF) | 397 MB | ready / ready | Apache-2.0 |
| [Gemma 3 270M](https://huggingface.co/unsloth/gemma-3-270m-it-GGUF) | 292 MB | ready / ready | Small; probably needs fine-tuning |
| [mmBERT small](https://huggingface.co/jhu-clsp/mmBERT-small) | 143 MB | adapt / adapt | Does not rewrite text, only points at unlikely words |

Second wave: a small corrector such as ByT5 that we would train on real recognition errors. Apple's built-in model knows neither Greek nor Russian. Gemini Nano through ML Kit sends metrics to Google, so we do not use it.

Published results are a warning: small models often make the text worse. What is known, and the order of our tests, is in [Can AI fix misheard words?](/dev/research/ai-repair)

## Engines: size and privacy

Engines are part of the app, so they count towards its [200 MB](/dev/adr/0003-size-budget). Sizes below are the unpacked Android libraries for one processor type (arm64), read from the published packages on 2027-01-01. Nothing has been installed.

| Engine | License | Used for | Size on Android |
|---|---|---|---|
| [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx) 2.0.4, static build | Apache-2.0 | Recognition and voices. Since 2.0 it no longer includes the GPL phonemizer | 27 MB |
| [LiteRT-LM](https://github.com/google-ai-edge/LiteRT-LM) 0.21.0 | Apache-2.0 | Qwen3.5, Kokoro | 10 MB |
| [translate-kit](https://github.com/duckduckgo/translate-kit) | Apache-2.0 | Firefox Translations | 7 MB |
| [llama.cpp](https://github.com/ggml-org/llama.cpp), [whisper.cpp](https://github.com/ggml-org/whisper.cpp) | MIT | AI help, LMT-60, Whisper | No ready package; not checked |
| [CTranslate2](https://github.com/OpenNMT/CTranslate2) | MIT | OPUS, NLLB | No phone build; not checked |
| TinyASR, TinyTranslate | Apache-2.0 | Recognition, translation | Not checked |

On iOS the LiteRT-LM library alone is 51 MB. The size of static iOS libraries says little about the finished app, so the real number comes from a test build in S1-10. Every set of models in S1-07 reports the weight of its engines separately.

### Telemetry

The models do not send anything: a model is a file with numbers. Telemetry comes from the engine code. Microsoft's [privacy page](https://github.com/microsoft/onnxruntime/blob/main/docs/Privacy.md) says official ONNX Runtime builds send usage events to Microsoft by default, on iOS and Android too. Recognition works offline, but the events would leave when the phone is online, and we promise users that nothing is collected.

It can be switched off when the engine is built, so this does not rule out any model:

| Build | Telemetry |
|---|---|
| Official ONNX Runtime | On by default: we don't use it |
| sherpa-onnx for iOS | Off: [built with](https://github.com/csukuangfj/onnxruntime-libs) `--no_telemetry` |
| sherpa-onnx for Android, ordinary | The [build script](https://github.com/csukuangfj/onnxruntime-libs/blob/master/.github/workflows/android-shared.yaml) has no such flag, so it is probably on: we don't use it |
| sherpa-onnx for Android, static | Probably off: its [build script](https://github.com/csukuangfj/onnxruntime-build/blob/main/build-static_lib.sh) does not turn telemetry on |
| LiteRT-LM | Not checked |

This comes from build scripts, not from the finished files. In S1-10 we watch the network traffic of the test app.

## Files

Exact files of the first wave with versions, sizes, hashes and licenses are in [`models/candidates.json`](https://github.com/robotoss/akovio/blob/main/models/candidates.json). The owner approved downloading it (D-37). `python3 -I benchmarks/fetch_models.py` downloads the files into `benchmarks/.cache/models`, which git ignores, and checks their hashes.
