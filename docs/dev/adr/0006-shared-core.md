# 0006. Shared core, native interface

**Proposed** · 2027-01-01 · requirements R08, R23 · to be confirmed in S2

## Context

Two platforms need the same session logic, and both need the best possible audio and interface. Native UI, Kotlin Multiplatform for business logic and no Compose are agreed constraints. How the parts are joined is still a proposal.

## Options

| Option | For | Against |
|---|---|---|
| Kotlin Multiplatform core, native UI and audio | One tested session logic, full platform quality | A bridge between Kotlin and Swift |
| Two independent native apps | No bridge | The hardest logic is written and debugged twice |
| Rust core | Fast, close to the engines | A second domain layer in another language |

## Decision

- **Shared Kotlin** holds the domain, session state, commit ledger, scheduling, contracts and feature state. State changes go one way: intent, reducer, immutable state, effects (a pragmatic MVI without a heavy framework).
- **Each platform** owns its interface (SwiftUI with UIKit, Android Views with XML), audio, secure storage, file delivery and composition root.
- **Native libraries** run models and signal processing. Rust or C++ is added only where a measurement shows the need.
- Raw audio frames never cross the Kotlin–Swift or JNI boundary one by one. Batches or native memory are used instead.

## Consequences

- Shared code never imports AVFoundation, Android `Context` or a vendor SDK. A build check enforces this.
- Engines are replaceable without touching the interface or history.
- The Flow-to-Swift bridge, dependency injection and navigation are chosen after a short experiment in S1.

## Revisit when

If the short experiment in S1 shows that the bridge adds audible latency or blocks a needed platform feature.
