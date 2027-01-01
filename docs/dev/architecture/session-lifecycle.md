# Session and state

This page defines the states of a session, who owns it, and what must survive when the screen, the window or the audio changes.

## One owner

A shared **session coordinator** owns the only active session: immutable, replayable UI snapshots, monotonic timestamps and the recognition, translation and speech queues. The platform audio owner lives independently of any screen and is not recreated when a view or an Activity is rebuilt. On Android it is tied to a service, on iOS to an audio owner separate from scene and view lifecycle.

## States

The state list is a proposal, to be refined in an ADR. Model download has its own separate state. Each direction or speaker keeps its own state inside the session.

```mermaid Proposed session states
stateDiagram-v2
  [*] --> Idle
  Idle --> Preparing : start requested
  Preparing --> Ready : engines warmed up
  Preparing --> Failed : cannot prepare
  Ready --> Listening : capture starts
  Listening --> Interrupted : system takes audio
  Interrupted --> Listening : allowed to resume
  Listening --> Paused : pause
  Paused --> Listening : resume
  Paused --> Stopping : stop
  Listening --> Failed : engine or device error
  Listening --> Stopping : stop
  Interrupted --> Stopping : stop
  Stopping --> Stopped : queues drained or cancelled
  Stopped --> Idle
  Failed --> Idle : dismissed
  state "Error" as Failed
```

`start`, `stop` and `close` are explicit commands. They are not called from `onAppear` or `onResume` without checking who owns the session.

## Continuity on resize and fold

Layout and posture are native presentation state. The shared domain does not import UIKit or WindowManager and never picks a layout by device model.

A new scene or Activity subscribes to the existing state. A UI switch or resize keeps:

| Group | Preserved |
|---|---|
| Session | `sessionId`, sequence IDs, language pair, mode, voice |
| Audio | Routes, model leases, playback queue, playback cursor |
| Text | Committed spans, live transcript |
| View | History policy, history selection, scroll anchor |

Commands are atomic, so there are never two Start or Stop actions, repeated speech or duplicate history rows. See [Sizes and platforms](/dev/design/adaptive).

## Several windows

There is one physical audio owner and control is explicit. A second view is passive by default: it attaches and detaches, and never starts another microphone capture or a second speech output.

## Interruptions

When the system really interrupts audio, the app shows it, resumes only by the allowed rules and records the gap. We do not promise uninterrupted work against a system restriction, and we promise nothing after a force quit. Platform cases are listed in [audio](/dev/architecture/audio).

## Changing engine or language in a live session

A change is a transaction, not a hot swap:

1. Drain and stop, or restart, according to an explicit policy.
2. Warm up the new engines.
3. Cancel stale revisions, so late results of the old engine are ignored.
4. Reset the translation context when session, language or participant changes, or when recovery from an error fails.

The app never switches on its own to a cloud engine or a system voice that needs the network.

## History and the lock screen

The proposed secure default: when the phone is locked, history writing pauses and live audio continues. This needs an ADR, and the user must be told about it. Details are in [privacy](/dev/privacy/).

Required tests for history:

- With history off there are no new rows, temporary files, logs with text or delayed flushes.
- After recording is turned off, the app explains that earlier records are kept.
- Deleting a session leaves no search index behind.

## State and effects {#state-and-effects}

Events change the state, side effects run separately and the native UI observes the result.

::: info Status of this design
Native UI and shared Kotlin business logic are agreed constraints. The one-way data flow below is a proposal ([ADR 0006](/dev/adr/0006-shared-core)). It is a pragmatic MVI: typed intents, reducers and explicit effects, without a heavy MVI framework.
:::

### The loop

```mermaid One-way data flow with audio on a separate path
flowchart TB
  Ui["Native UI"]:::native -->|intent| Red["Serialized state transition"]:::shared
  Red -->|"immutable UiState"| Ui
  Red -->|effect| Run["Effect runner"]:::shared
  Run --> Ports["Session, model, history, route ports"]:::shared
  Ports -->|"typed results and events"| Red
  Mic["Audio callback"]:::native --> Buf["Bounded PCM ring buffer"]:::native
  Buf --> Work["DSP and ASR workers"]:::model
  Work -->|events| Red
```

A reducer does no IO, starts no timers and does nothing unpredictable. Side effects run with structured concurrency.

### What must not be mixed up

| Keep apart | Why |
|---|---|
| Latest state and events that must not be lost | `StateFlow` keeps only the last value. Commit ledger, playback commands and history writes need a bounded channel or queue with an explicit policy |
| Control events and real-time audio | PCM frames never go through `UiState`, per-frame recomposition or the Flow bridge |
| One-off effects and state | Snackbar and navigation effects must be neither lost nor replayed uncontrollably; critical confirmations live in state |
| Model download state and session state | Different lifetimes |
| One direction or speaker and another | Separate state inside one session |
| Screen lifecycle and audio lifecycle | A rebuilt view must not restart capture |

### Identifiers and ordering

| ID | Purpose |
|---|---|
| `sessionId` | One session |
| `directionId` | A to B or B to A |
| `spanId` | A piece of source speech |
| `revision` | Version of a span |
| `generation` | Rejects callbacks from a cancelled or replaced run |
| `eventId` | Deduplication |

External events are idempotent and deduplicated, time comes from a monotonic clock, cancellation is supported and stale callbacks are ignored. Events carry sequence numbers and keep their order.

### Threading and UI updates

The audio callback only writes to the ring buffer. Workers are bounded. The UI receives coalesced captions and meters at a limited rate, and redrawing never delays sound.

### Platform bridges

| Platform | Bridge |
|---|---|
| Android | `ViewModel` or state holders with `repeatOnLifecycle`; service and session scope separate from Activity and Fragment; native Views with WindowManager |
| iOS | `Observable` or a compatible adapter on `MainActor`; Swift async sequences or a Flow bridge with explicit cancellation; AVAudioSession owner separate from view lifecycle |

The Flow bridge, dependency injection and navigation library are chosen after a short experiment, preferring simple standard tools. Current Kotlin to Swift export must be checked; experimental interop needs a justification. There is no shared UI abstraction, and the Android lifecycle is not copied into Swift.

All shared state and route transitions are tested with a virtual clock and fake engines. The physical audio path does not depend on who is observing the state.

### References

Check these again when versions are pinned. Google recommends Compose for new UI; Views remain an agreed constraint here. MVI is a way to organize one-way data flow, not an official replacement for MVVM.

- [Android architecture](https://developer.android.com/topic/architecture)
- [Android architecture recommendations for Views](https://developer.android.com/topic/architecture/views/recommendations-views)
- [Android UI layer](https://developer.android.com/topic/architecture/views/ui-layer)
- [Kotlin Multiplatform](https://kotlinlang.org/docs/multiplatform.html)
- [SwiftUI](https://developer.apple.com/documentation/swiftui)
