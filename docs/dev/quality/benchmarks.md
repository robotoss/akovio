# Measurements and devices

Here are the speed and resource targets, how we measure them and which devices we check. The targets are starting points for engineering, not promises.

::: info Nothing measured on phones yet
None of the targets below has been measured. Accuracy of models on a Mac is in [First results](/dev/research/first-run). The bench reads files; it does not replay them in real time yet.
:::

## Targets

<ProjectTable of="metrics" />

p50 means that half of the cases are faster than this value; p95 means that 95 out of 100 are. A result appears here only with the phone model and a link to the raw data.

There is no single target yet for how well a translation keeps the meaning. A fixed error rate for all languages would be made up, so we first measure the baseline in S1 and then agree on thresholds.

### How each target is counted

| Target | Counting rule |
|---|---|
| First recognized words | From the start of the recognized speech |
| Complete number | After the whole numeric group has been spoken |
| Short phrase | From the end of the phrase; also report from its start |
| Lag behind speech | Normal speaking pace; p95 is measured |
| Voice first audio | Warm, on a reference device; generation and physical output counted separately |
| Real-time factor | Sustained, with headroom for stages running in parallel |
| Continuous run | No crash, leak or unbounded queue; stress on reference devices |
| Network | No outgoing app requests during translation once the models are ready |

Size limits come from [ADR 0003](/dev/adr/0003-size-budget).

## Where latency is measured

Timestamps are taken at every point below, on a monotonic clock.

```mermaid Timestamps from captured speech to audible translation
flowchart TB
  A[Audio capture]:::native --> B[First draft text]:::model
  B --> C[Source text final]:::shared
  C --> D[Translation final]:::shared
  D --> E[TTS begins]:::model
  E --> F[First PCM]:::model
  F --> G[Playback scheduled]:::native
  G --> H[Audible output]:::guard
```

::: warning Scheduled is not audible
The scheduled playback time says nothing about when the listener heard the sound. Measure Bluetooth and real sound with a loopback or an external recording.
:::

Report the parts of the delay separately: waiting for meaning, ASR compute, MT compute, TTS, output buffer and backlog.

## Method

1. Build a reproducible replay harness: the same audio files, streamed in real time. The first sample is YouTube (D-26): the clip plays in a browser, and all models get the sound of the same playback (D-32). The sound is not saved. Speed is measured separately, one model at a time, on openly licensed or our own files: models running together slow each other down.
2. Then measure end to end on devices.
3. Publish the scripts, aggregated results and permitted fixtures. Private recordings are never published.

Do not compare the offline RTF of one file with the live lag of another engine. A replay on a desktop says nothing about heat or latency on a phone.

### Coverage

- Several iPhone classes (the chosen minimum, mid-range, current) and Android (mid-range, flagship).
- Wired, Bluetooth and speaker output.
- Airplane mode, and a check of outgoing traffic while online.

Only some of these classes are available today, see the [device matrix](/dev/quality/benchmarks#devices). Missing ones stay `NOT_RUN`.

## What to record with every run

| Group | Fields |
|---|---|
| Device | Phone model, OS and build, thermal state, battery |
| Audio | Settings, sample rate, route |
| Engine | Engine tag, precision, threads |
| Run | Cold or warm, corpus version, number of runs |

## What to report

| Area | Values |
|---|---|
| Latency | p50, p95, p99, each for cold and warm |
| Streaming lag | Average Lagging, LAAL or DAL on aligned segments where applicable; tail lag at session end |
| Stability | Underrun and overrun, dropped frames, missed or doubled spans |
| Revisions | Revision or erasure rate, forced corrections |
| Resources | CPU, GPU and ANE use, peak RAM, joules or battery change, thermal throttling |

Accuracy measures are on [Test speech](/dev/quality/corpus). There is no universal WER cutoff for all languages: first get a baseline, then agree the criteria with the owner.

## Device matrix {#devices}

These are the devices to check, the manual scenarios and the adaptive layout requirements for a release. Almost every result is **NOT RUN**; two phones have had their first model runs.

### What is available

| Device | Access | Result |
|---|---|---|
| iPhone 14 Pro Max | Physical | [Short and 10-minute runs](/dev/research/phone-test) |
| iPhone 17 Pro Max | Physical | NOT RUN |
| Google Pixel 9 | Physical | NOT RUN |
| Samsung Galaxy Z Fold5 | Physical | NOT RUN |
| Xiaomi Redmi Note 10, 4 GB of memory, Android 12 (D-43) | Physical | [Short and 10-minute runs](/dev/research/phone-test) |
| iPhone Duo | Simulator only | NOT RUN |
| iPad | Simulator only | NOT RUN |

The owner chose these phones (D-27). OS versions are written down with every run. Both iPhones were top models when they came out, so they say little about the oldest phones we want to support.

::: warning A simulator is not a device
A simulator can check layout and a deterministic engine. It cannot prove real Bluetooth latency, fold hardware, heat, battery drain or physical sound. Never report a simulator run as a device test.
:::

### Minimum set of screens

| Class | Configurations |
|---|---|
| iPhone | Compact; current regular |
| iPhone Duo | Outer and inner display, different postures (Device Hub, plus hardware if available) |
| iPad | Full, narrow, split |
| Android phone | Compact |
| Fold | Inner display 1:1 and 4:3 |
| Flip or other foldable | Folded and unfolded |
| Tablet | Full and multi-window |

#### Record for every run

Device, OS, window and posture; simulator or physical; audio route; build; layout; font scale; theme; who or what ran it; model revision; expected and actual result; screenshot or video; defect.

### Adaptive checks

On every configuration:

- Live translation, Conversation, text only and audio only;
- model and voice settings, the history list and a single record;
- denied permission, error and active session;
- large fonts, dark and light theme, screen reader, system insets, narrow split, long translations.

No overlap or clipping may block use, and **Stop** is always reachable.

#### Folding during a session

On a reference foldable, make at least 20 transitions during an active session: fold, unfold, resize and rotate. Expected:

- no new `sessionId` and no duplicated final spans;
- no audio gaps or model reloads caused by the interface;
- selection is kept and **Stop** stays available.

An audio route change is logged separately with its cause. On the shared screen, both people must be able to read and use the app from their own side. Independent physical displays are used only after a capability test.

#### Required for release

- CI runs snapshot or UI tests for compact, medium and expanded widths.
- A review on real hardware is required before claiming that Fold or Duo is optimized.
- Basic adaptivity is not left to the last stage. A hardware-specific capability may be explicitly limited, with the owner's agreement.

### Manual scenarios

| Area | Scenarios |
|---|---|
| Network | Airplane mode, no network |
| Audio | A2DP and HFP headsets, unplug, Bluetooth disconnect, echo, overlap |
| Interruptions | Phone call, background, lock and unlock |
| Permissions | Denied, revoked |
| Resources | Battery, heat and overheating, low storage |
| Speech | Silence, noise, mixed dialect, a repeated or corrected number |
| Models | Cancelled download, damaged pack |
| Session | Language change midway, with nothing left of the previous voice |
| Data | Wrong key, database deletion and backup, export |
| Layout | Shared screen, fold and unfold, tablet multitasking, text scaling |

Screenshots and tests made with the help of AI are only a supplement. If the owner has to run a check, provide the steps and the fixture and keep the status **NOT RUN** until results arrive. A store release needs evidence from people and real devices wherever simulation is not enough.

See [Sizes and platforms](/dev/design/adaptive) and [Definition of done](/dev/release/#definition-of-done).
