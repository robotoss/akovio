# Model packs and engines

Models are delivered separately from the app and verified before use; after installation everything works offline. Below are the manifest, installation, delivery options, security rules and the contracts engines follow.

## Manifest

A signed or built-in trusted manifest describes every pack.

| Group | Fields |
|---|---|
| Identity | id, engine, version, format |
| Content | language or languages, voice IDs |
| Requirements | platform, OS, ABI, runtime, dependency DAG |
| Source | URL or store pack ID, source commit, conversion recipe |
| Integrity and rights | bytes, SHA-256, license URL or SPDX ID |

The manifest signature is checked with a proven library (for example Ed25519), then the hashes. A checksum taken from the same untrusted source does not authenticate anything. Versions are pinned; a mutable “latest” is not used.

## Install, update, roll back

```mermaid Installing or updating a pack
flowchart TB
  Req["User asks for a pack"]:::native --> Space["Check space and network permission"]:::guard
  Space -->|no| Stop["Explain and stop"]:::stop
  Space -->|ok| Down["Download or import into staging"]:::native
  Down --> Ver["Verify signature, hashes, limits, paths"]:::guard
  Ver -->|no| Rej["Discard, keep the old version"]:::stop
  Ver -->|ok| Swap["Atomic install"]:::shared
  Swap --> Ready["Offline readiness check"]:::shared
```

- Downloads happen on the user's request, never automatically during a session. Mobile data needs permission.
- No mandatory update ever blocks translation. A pack in use is not unloaded or replaced.
- The previous compatible version is kept if an update fails. There is no silent rollback to a vulnerable version.
- The user can prepare a set before a trip and check that it works offline.
- If the OS evicts a pack, the app says it must be downloaded again.
- Deleting a model never deletes history.

Before release, two clean installs on a physical device are tested with the model absent, downloaded, removed and updated, including the download conditions.

## Delivery options

The route is decided in [ADR 0008](/dev/adr/0008-language-packs): a master copy on GitHub, stores as the main route. The table lists what must still be proven.

| Path | Role | Still to prove |
|---|---|---|
| Apple-hosted managed packs | Main route on iOS 26 and later | API availability, TestFlight, offline use after download, removal and update, limits and region |
| Google Play packs | Main route on Android if the S1 test passes | Eligibility of a non-game app, real AAB on the internal track, module size, offline access |
| GitHub Releases | Master copy of every pack; route for older iOS and open builds | License, splitting files over 2 GiB, link stability, hashes, IP disclosure, no hidden requests |
| Local import of a signed pack | Both platforms where allowed | System file picker without broad file access, integrity, transfer with no network at all |
| Bundled starter pack | Optional | Download size, review without network, no duplication |

**Apple.** Use Managed Background Assets with on-demand packs, tested through TestFlight and App Store Connect. Apple documents up to 200 GB of compressed assets (upstream claim). `AssetPackManager` for Apple-hosted packs starts at iOS 26.0; older versions need hosting of our own. Check eviction, local testing and the real store lifecycle. Do not build on On-Demand Resources: they are deprecated, and Apple stops accepting new apps that use them in early 2027. For older OS versions consider a small bundled pack or an explicit HTTPS download of a signed resource.

**Google.** For models in any app Google documents [Play for On-device AI](https://developer.android.com/google/play/on-device-ai): up to 1.5 GB per pack, library still alpha. Play delivery collects device metadata and app version, an accepted narrow exception for pack delivery ([ADR 0008](/dev/adr/0008-language-packs)). Confirm with current documentation, Play Console and internal testing that Play Asset Delivery applies to a non-game app. If not, study Play Feature Delivery for resources or an explicit download of static weights. Resource packs never become downloadable code. A separate F-Droid or GitHub flavor has no Play SDK and uses manual import or GitHub Releases. Published limits are [1.5 GB per pack, 100 packs, 30 GB in total](https://support.google.com/googleplay/android-developer/answer/9859372), but the [AI pack page](https://developer.android.com/google/play/on-device-ai) says 4 GB in total; a real upload has to settle this and whether a non-game app qualifies.

**GitHub.** Code, manifests and small fixtures live in Git. Large weights stay in upstream releases, separate GitHub Releases or store hosting where the license allows redistribution. Check limits, bandwidth and availability; Git LFS is not a free CDN. A store-only build never contacts GitHub by itself. For any external host, say openly that the host can see the IP address and requested file; external HTTPS needs a clear user action and an allowlist.

If store packs are unavailable on old OS versions, offer local import or an explicit fallback. No backend is created. Before the choice, delivery options are compared by cost, limits, review rules, OS availability, sizes, eviction, rollback, automatic system updates and support horizon.

## Security rules

::: danger Packs contain data only
No downloadable scripts, dylib or dex files, no custom operators and no unverified executable extensions.
:::

- Model graphs, tokenizers and configs are verified data for a runtime already built into the app.
- Install into staging and swap atomically; reject any mismatch.
- Limit sizes; protect against zip slip, symlinks, path traversal and malformed files.
- Check App Review Guideline 2.5.2 and current Google Play rules. Downloading weights must not be a way around review.

## Size accounting

Report these separately: store download size, installed size, each pack, temporary update space and peak RAM. Do not mix MB (10⁶) and MiB (2²⁰). The limits and the estimate are in [ADR 0003](/dev/adr/0003-size-budget).

- A two-way conversation needs a second recognizer and reverse translation roles.
- In the modular scheme claimed upstream for TinyTranslate, a new source role is about 10 MiB and a target role about 10 MiB more, so a new language is not always 10 MiB.
- Share common parts and do not duplicate files between directions.
- Keep in RAM only the engines needed now.

Proposed profiles, to be offered only after benchmarks: **Lightweight** (least memory and delay), **Standard** (good voice, default) and **HD** (larger optional voice or model). All translate fully and differ in delay, voice and footprint. There are no dozens of manual settings. If no option passes the mandatory requirements, that is recorded as a blocker; privacy or number accuracy is not lowered silently.

## References

- [Downloading Apple-hosted asset packs](https://developer.apple.com/documentation/backgroundassets/downloading-apple-hosted-asset-packs)
- [Creating managed asset packs](https://developer.apple.com/documentation/backgroundassets/creating-managed-asset-packs)
- [On-Demand Resources size limits and deprecation](https://developer.apple.com/help/app-store-connect/reference/app-uploads/on-demand-resources-size-limits)
- [Play Asset Delivery](https://developer.android.com/guide/playcore/asset-delivery/integrate-java)
- [Google Play size limits](https://support.google.com/googleplay/android-developer/answer/9859372)
- [Apple App Review Guidelines](https://developer.apple.com/app-store/review/guidelines/)

## Engine contracts {#engine-contracts}

Engines are replaceable: swapping one recognizer or voice for another must not touch the UI or history. This section lists the contracts, what each engine declares and how adapters are tested. All signatures are proposals; the meaning matters more than the names.

### Interfaces and events

| Kind | Names |
|---|---|
| Audio | `AudioInput`, `AudioOutput`, `AudioRouteProvider` |
| Engines | `VadEngine`, `LanguageIdEngine`, `StreamingAsrEngine`, `TranslationEngine`, `SpeechSynthesizer` |
| Services | `ModelStore`, `HistoryRepository`, `SecureKeyStore`, `Clock` |
| Events | `AudioFrame`, `AsrHypothesis`, `StableSpan`, `TranslationHypothesis`, `CommittedChunk`, `PlaybackEvent` |
| Language and conversation events | `LanguageSuggestion`, `LanguageSpan`, `ConversationTrack`, `OverlapEvent` |

Events carry monotonic timestamps, `sessionId` and sequence, source range, revision, language, confidence (nullable) and support cancellation. Confidence is never invented when a model does not return it.

### Capabilities

Every engine declares what it can really do. A capability is not filled in with a placeholder.

- locales, dialects, code-switching;
- streaming, offline, direct speech translation;
- partial revisions, timestamps, N-best, confidence, hotwords, context;
- voices and styles, PCM format;
- cancellation, thread safety;
- memory and disk cost;
- model pack version, compatible runtime, license.

### Lifecycle of an engine

Methods such as `prepare(pack, options)`, `start(config)`, `push(...)`, `finish` or `flush`, and `cancel` or `close` depend on the engine type. One interface is not forced on all of them.

- Boundaries are asynchronous with backpressure.
- Handles are released on error and on stop.
- PCM arrays do not cross the JNI or Swift bridge frame by frame without a benchmark; use batches or native memory with checked lifetimes.
- An engine reads local files only. It never downloads anything during a session.
- Dependency injection swaps real engines for deterministic fakes.

### Text processing contracts

::: info Pseudocode
The block below shows shapes, not a ready library.
:::

```kotlin
// Pseudocode, not a working API.
data class SourceSpan(val id: SpanId, val revision: Long, val startMs: Long,
    val endMs: Long, val language: LanguageTag?, val raw: String)
interface ContextProvider { suspend fun snapshot(request: ContextRequest): ContextSnapshot }
interface RecognitionRepair { suspend fun repair(request: RepairRequest): RepairResult }
interface ContextualTranslator { suspend fun translate(request: TranslationRequest): TranslationResult }
interface SemanticGuard { fun validate(request: ValidationRequest): ValidationResult }
```

| Type | Carries |
|---|---|
| `RecognitionHypothesis` | Raw text, span, revision, optional alternatives, confidence, timestamps, model ID, language spans. Unsupported fields are null, not 100% |
| `ContextSnapshot` | Bounded window, direction, source and target text, glossary version, domain hint, allowed languages |
| `RepairResult` | no-change, corrected, uncertain, timed-out or unsupported; evidence kind, original, candidate, reason code, uncertainty |
| `TranslationResult` | Target text, covered spans if possible, protected entities, uncertainties, model and version, latency, request and revision |

An engine that produces no alignment is not required to fake one. Repair and guard are replaceable and have a no-op baseline, so they can be compared without changing the app. Behaviour is described in [When the app is unsure](/dev/architecture/uncertainty).

### Direct speech translation

A fused engine that turns speech directly into translation has its own contract. It is not made to imitate recognition or synthesis stages it does not have. It still has to declare capabilities, mark uncertainty and respect the commit rules.

### Contract test suite

The same suite runs against the fake and against every real adapter:

- pack or version mismatch;
- cancellation, which returns audio to a consistent state;
- empty input;
- unsupported locale;
- late results;
- no network access.

Platform adapter tests also check that shared state does not depend on iOS or Android UI, and that capability detection never reports a route that does not exist.
