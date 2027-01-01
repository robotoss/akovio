# Parts of the system

This page describes how Akovio is meant to be built: what may never change, which layer owns what, and where to find the details. No product code exists yet, so this is a design, not a report.

## The system in one picture

Akovio is an offline speech interpreter: one shared Kotlin core, two fully native apps, and replaceable on-device engines.

```mermaid Layers and who depends on whom
flowchart TB
  UI["Native UI: SwiftUI/UIKit, Android Views"]:::native --> Feat["Feature state"]:::shared
  Feat --> Sess["Session: scheduling and commit ledger"]:::shared
  Sess --> Ports["Domain types and ports"]:::shared
  Audio["Platform audio, storage, asset delivery"]:::native -.->|implements| Ports
  Engines["Engines: VAD, LID, ASR, MT, TTS"]:::model -.->|implements| Ports
  Root["Composition root, one per app"]:::native -->|wires| Audio
  Root -->|wires| Engines
```

| Layer | Owns | Must not own |
|---|---|---|
| Native UI | Screens, layout, fold posture, accessibility | Session rules, audio processing |
| Shared feature state | Intents, UI state, use cases | Platform APIs, engine SDKs |
| Shared session | One session, queues, commit ledger, scheduling | Views, layout choice |
| Platform adapters | Audio, secure storage, file delivery, background work | Translation policy |
| Engines | Running models behind a contract | Downloads, history, UI |

## Constraints that do not change

::: danger These are not trade-offs
A design that breaks one of these is rejected, even if it is faster or more accurate.
:::

| Area | Constraint |
|---|---|
| Offline | VAD, LID, ASR, MT, TTS, history and search run only on the device. After the packs are installed, the main functions work in airplane mode. No cloud recognition or translation, even on error |
| No servers | No backend, user database, accounts or push infrastructure |
| No tracking | No telemetry, analytics, crash SDK, remote config, ad SDK, identifiers or fingerprinting |
| Network | No hidden requests. The network is used only to download a pack the user asked for, to open a link the user tapped or to send feedback the user shares through the system interface |
| Money | Free forever: no purchases, subscriptions, ads, limits or paywall. Our own code is public |
| UI | SwiftUI/UIKit on iOS, Android Views with XML and Material Components. No Compose (Compose Multiplatform included), Flutter, React Native or WebView UI |
| Scope | No camera, text recognition in images, chatbots, sync or AI assistant |
| Shared code | Kotlin Multiplatform shares structure and logic, not rendering |
| Delivery | iOS and the App Store come first; Android is a full second client. The user never needs a jailbreak, sideloading, re-signing, a Mac or an external service |
| User control | The user controls the microphone, history, output and model downloads. No covert recording |
| Honesty | Translation is an aid, not a guaranteed transcript of legally or financially significant speech |

Akovio does not promise that the operating system or the store makes no network requests of its own.

## Size and memory

The installed app is at most 200 MB, and with one language pair at most 1 GB ([ADR 0003](/dev/adr/0003-size-budget)). Disk size is not memory: only the engines in use are loaded.

## How the constraints are checked

These checks are required before a public release. None has been run.

- Network capture of a release build with installed models, online and in airplane mode. Requests from the app and its SDKs are separated from background OS traffic.
- On Android, a separate offline flavor with manual import and without the `INTERNET` permission, if distribution allows it. Transitive manifests must not bring the permission back.
- On iOS, an audit of network calls and networking libraries, plus a capture on a physical device.
- On a network error the app processes locally or says clearly that something is unavailable. It never falls back to the cloud.
- No in-app purchase, analytics or ad SDK in the build.
- A capability that is not proven is removed from both the store text and the interface.

Research is not implementation: a design written here counts as done only with test evidence.

## Where the details are

| Page | Answers |
|---|---|
| [From speech to translation](/dev/architecture/data-flow) | How speech becomes a spoken translation |
| [Session and state](/dev/architecture/session-lifecycle) | Who owns a session and what survives interruptions |
| [State and effects](/dev/architecture/session-lifecycle#state-and-effects) | How state changes and reaches the UI |
| [Modules](/dev/architecture/#modules) | Where code lives and what may import what |
| [Engine contracts](/dev/architecture/model-packs#engine-contracts) | How engines are replaced and tested |
| [Audio and background work](/dev/architecture/audio) | Platform audio, routes, interruptions |
| [When the app is unsure](/dev/architecture/uncertainty) | What happens when speech was not heard clearly |
| [Model packs](/dev/architecture/model-packs) | How models are delivered and verified |

See also [decisions](/dev/adr/), [privacy](/dev/privacy/), [screens and platforms](/dev/design/adaptive) and [how we test](/dev/quality/). How code is split between the shared core and the platforms is still a proposal, see [ADR 0006](/dev/adr/0006-shared-core).

## Modules {#modules}

This section shows where product code goes, which way dependencies point and when a package becomes its own build module. The tree is a target: folders appear with their first real code ([ADR 0001](/dev/adr/0001-repository-layout)).

### Target tree

The names inside `app/shared` are proposed package boundaries, not a required number of Gradle modules.

```text
app/
  shared/                    Kotlin Multiplatform
    core/types/              language, audio metadata, IDs, capabilities, result types
    core/time/               clock, monotonic timing, dispatcher contracts
    audio/                   ports, frames, route and event contracts, DSP interface
    speech-to-text/          ASR contract, decoder adapters
    language-id/             language ID and mixed-language policy
    text-to-text/            translation contract, glossary, protected entities
    context/                 bounded context, optional repair, semantic guards
    text-to-speech/          speech contract, normalization, styles, PCM output
    session/                 streaming controller, commit ledger, scheduling, duplex
    model-management/        manifest, compatibility, asset lifecycle, verification
    history/                 use cases, repository API, encrypted storage adapters
    features/interpreter/    intents, state, use cases, presentation models
    features/conversation/
    features/settings/       languages, voices, routes, model management state
    features/history/        screen presentation, apart from persistence
    platform/                optional small source-set adapters
  ios/                       SwiftUI/UIKit, audio, navigation, secure storage, composition root
  android/                   Views/XML, audio service, ViewModels, composition root
  native/                    optional Rust/C++ with a C ABI, engine bindings
```

`models/`, `benchmarks/`, `tools/` and `docs/` sit next to `app/`. Dependency versions are pinned in one version catalog; convention plugins are added only when useful. Their exact place under `app/` is a proposal for S3.

### Dependency rule

- Adapters implement ports and are connected in composition roots, never the other way round.
- No cycles, and no service locator in the domain. Dependencies arrive through constructors.
- One composition root per app or session.
- A feature does not import the internals of another feature and does not control audio processing.
- The model catalog, not the UI, decides which engine and model versions are compatible. A runtime registry picks an adapter by capability, installed packs and settings.
- Not everything goes into `core` or `utils`.

### Forbidden imports

Shared domain code must not import:

- AVFoundation, UIKit;
- Android `Context`, WindowManager;
- SQLCipher specifics;
- any inference vendor SDK.

A build check (Gradle module graph or lint) enforces this as far as it can.

### When to split a module

Start compact: `core`, `engines`, `session`, `data`, `features` and the two apps, or something equivalent. Split further only for a real reason: cohesion, an independent runtime, build time or testability. A package of one or two files does not need its own module.

Commit to a stable interface where there are at least two engines or platforms, or a real need for a test double. Do not abstract every class. Use `expect`/`actual` for small platform primitives, and an interface with a platform implementation and injection for replaceable services, see [KMP expect and actual](https://kotlinlang.org/docs/multiplatform-expect-actual.html).

### Native code and toolchain

Native DSP, the audio session, hardware acceleration, secure storage and platform assets stay on the platform side. Kotlin does not take them over or cause needless round trips across the bridge. Rust or C++ is added only with a measured benefit, and is never a second domain layer.

Kotlin, AGP, Gradle, Xcode, Swift and SDK versions are fixed after a compatibility check, never guessed. Shared code is tested on the JVM and on Kotlin/Native. A passing JVM test does not replace an Xcode build.
