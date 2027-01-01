# Releasing to the stores

To publish the source code and the apps, everything on this page has to be ready and the owner has to agree. No store has checked any build of this project yet.

## The path to publication

```mermaid What is checked before publication
flowchart TB
  Done{Definition of done met?}:::guard -->|no| Back[Rework]:::stop
  Done -->|yes| Test[TestFlight and Play testing]:::native
  Test --> Pack[Review package]:::shared
  Pack --> Owner{Owner authorizes?}:::guard
  Owner -->|no| Back
  Owner -->|yes| Pub["Repository, tags, stores"]:::native
```

## Who authorizes publication

Only the owner. Each step needs explicit consent: creating the public repository, pushing tags, publishing to the App Store, Google Play or, optionally, F-Droid, and submitting a featuring nomination. The owner also confirms the publisher name, app name, trademark, bundle IDs and store metadata.

## What the open repository contains

- README with screenshots or a GIF once there is a UI, a clear statement of what works offline and under which conditions, and build instructions that need no private services.
- Pinned dependencies and lockfiles, model download and conversion tooling, reproducible benchmark.
- `CONTRIBUTING`, `SECURITY.md`, `LICENSE` (Apache-2.0 for own code), `TRADEMARK.md` (the name and logo are not part of the license), `NOTICE` and third-party notices, catalog of model licenses.
- SBOM, dependency and license audit.
- CI with Gradle and Xcode tests (macOS runner). Signing credentials only in the owner's protected CI secrets; no certificates or keys in the repository.
- An honest statement of where open code ends and system SDKs and separately licensed model weights begin.
- No user data or proprietary fixtures.
- Issue templates never require private recordings. Security reports go through a private channel or email.
- No promise of regular support unless there are resources for it.

## Rules for both stores

- Free, no in-app purchases, no accounts, no external data collection. Store crash reports only within store policy.
- Do not use Apple or Telegram names, icons or brands as your own.
- Category by purpose (translation or utilities), not to avoid requirements.
- Do not claim any capability that has not been proven.

## App Store

- Current Review Guidelines, including 2.5.4, 2.5.14 and 5.1.1.
- Deployment target and SDK.
- Privacy policy URL and in-app link.
- Microphone purpose string, background modes and their justification.
- Privacy manifest, App Privacy labels, [export compliance](https://developer.apple.com/help/app-store-connect/manage-app-information/overview-of-export-compliance) for encrypted history, with separate rules for France.
- Accessibility, age rating, EU region including the DSA declaration: every account states [trader or non-trader](https://developer.apple.com/help/app-store-connect/manage-compliance-information/manage-european-union-digital-services-act-trader-requirements).
- Apple-hosted model packs checked in TestFlight.

Review notes: a step-by-step example, a test language pack or a way to download without an account, explanation of offline work and background microphone. No hidden features.

## Google Play

- Target SDK, AAB, asset delivery.
- Permission and foreground service declarations; the microphone service needs [a description and a video](https://support.google.com/googleplay/android-developer/answer/13392821).
- Data Safety, privacy policy.
- DSA declaration, [trader or non-trader](https://support.google.com/googleplay/android-developer/answer/17594752): existing accounts by **1 February 2027**.
- New personal accounts first run a closed test with [12 testers for 14 days](https://support.google.com/googleplay/android-developer/answer/14151465).
- Builds outside Play (GitHub, F-Droid) fall under [developer verification](https://developer.android.com/developer-verification): four countries since September 2026, all others in 2027.

## European Union

[Article 50](https://artificialintelligenceact.eu/article/50/) of the EU AI Act applies since 2 August 2026, and open source is not exempt from it. Whether the translated voice must be marked as synthetic is **not settled**: we found no official answer for speech interpreters. Before release the app says plainly that the voice is machine generated, and the question goes to a lawyer. This page is not legal advice.

## Review package

- Short video of the full offline flow and of Stop on the lock screen.
- Steps to download languages and test in airplane mode without an account.
- Explanation of foreground service and background audio.
- [Permission register](/dev/privacy/#permissions).
- App Privacy answers and Data Safety answers.
- SDK SBOM and model licenses.
- Results of the network capture.
- Description of how history is deleted.

### Review log

Planned file `docs/dev/release/review-log.md`: date, store, build, policy item, result, rejection reason if any, fix and new evidence. Never invent rejections and never promise approval.

## Policies to check before submission

Check the current versions, not only those seen on 2027-01-01.

- [Apple Review Guidelines](https://developer.apple.com/app-store/review/guidelines/)
- [Apple purpose strings](https://developer.apple.com/help/app-review/guideline-reference/5-1-1-purpose-strings/)
- [Android foreground service types](https://developer.android.com/develop/background-work/services/fgs/service-types)
- [Background start restrictions](https://developer.android.com/develop/background-work/services/fgs/restrictions-bg-start)
- [Google Play foreground service policy](https://support.google.com/googleplay/android-developer/answer/16559646)
- [Google Play Data Safety](https://support.google.com/googleplay/android-developer/answer/10787469)

## Featuring: a goal, not a promise

Being featured by Apple is a quality goal. Once the work is confirmed, a Featuring Nomination in App Store Connect may describe the open code, usefulness for travellers and multilingual communities, privacy, accessibility and native design, with **measured** figures, a short demo, the release plan, adaptation to iPhone Duo and iPad, and continuity when folding. Prepare Duo screenshots and metadata according to the current App Store Connect rules.

Never claim “recommended by Apple” before it happens. Do not base the roadmap on unconfirmed assumptions about Apple restrictions in the EU.

Full criteria: [Definition of done](/dev/release/#definition-of-done).

## Definition of done {#definition-of-done}

This is the single checklist for the first public release, in line with the owner's decisions. A failed item, or a critical one that was not run, means the release is not done.

### Research and decisions

- Research and ADRs complete; versions, licenses and measurements reproducible.
- Baseline compared with correction, context and direct speech translation on dated evidence (R19–R22): critical meaning cases, dialects and mixed languages, no invented content.
- Optional correction is on only if evidence and the size limit justify it.
- Skills audited and pinned, or a documented manual equivalent.
- Critical decisions discussed with the owner; open questions and approvals recorded.

### Product behaviour

- Installs from the official stores (release candidate through TestFlight and Play testing). No accounts, paywall or server.
- Live translation runs and speaks locally, in headphones with a locked screen while an allowed session is active. The microphone does not stop during speech output on a supported route.
- **Turn-by-turn A↔B conversation is reliable.** Manual choice and correction work; automatic direction ships only if it passes its tests ([ADR 0004](/dev/adr/0004-turn-based-conversation)).
- Overlap and full duplex have a written feasibility report. They do not block the release. Independent routes and real simultaneity are claimed only as far as confirmed.
- Handling of mixed languages is proven to the extent claimed.
- All claimed languages and directions are checked. Audio, text and transcription-only modes and voice choice work.
- Models can be downloaded and deleted separately.
- No silent omissions and no final span spoken twice; low confidence and queueing are shown honestly.
- Uncertain speech is voiced with a hedge. A wrong number spoken confidently is a release blocker ([ADR 0002](/dev/adr/0002-hedged-output)).
- Support levels are shown honestly; Greek starts as approximate, Cypriot Greek as experimental ([ADR 0005](/dev/adr/0005-honest-accuracy)).

### Architecture and process

- Replaceable recognition, translation, speech and optional context or guard contracts, with contract tests.
- Stable session ownership, native UI, shared one-way state (UDF/MVI or an approved equivalent), no dependency cycles, documented ADRs.
- Every behaviour ticket has a mini-spec, evidence, tests, code review, skeptical review and verification.
- Real GitHub Actions runs for shared code and both platforms. Mutation testing covers new or changed behaviour with meaningful tests and an honest scope; no full-repository run on every PR.
- Step exit and rework rules, traceability, rollback and status pages are up to date.

### Privacy and history

- History is opt-in; encryption verified on disk; backup exclusions, viewing, session deletion and full wipe tested.
- Search and partial deletion (P1) and extended export (P2) are tested if they ship.
- No telemetry and no network activity by the translator at runtime; privacy, permission and lifecycle tests pass.
- The permission register matches the release manifest.

### Publication checks

- Two separate clean installs on a physical device.
- The model is missing, downloaded, deleted or updated; the download conditions are correct.
- Russian and Greek voice samples.
- The app in the background and with the screen locked; access to history.
- No in-app purchases, analytics or ad SDK.
- Any unconfirmed capability is removed from marketing text and UI until proven.

### Measurements

- Latency, quality, size, RAM, battery and long-run stability measured on physical hardware.
- App at most 200 MB, with one language pair at most 1 GB ([ADR 0003](/dev/adr/0003-size-budget)).
- Significant deviations documented and accepted by the owner.

### Interface and devices

- Native UI and accessibility checked.
- [Adaptive acceptance](/dev/design/adaptive) filled in: compact and wide layouts, the shared screen and session continuity tested.
- Fold/Flip confirmed on physical hardware in the claimed scope. iPhone Duo and iPad are confirmed **in the simulator only** and described that way.

### Release materials

- Licenses, notices, SBOM, privacy and store metadata, build instructions and the review package are ready.
- Source code is available.
- The owner has authorized publication. No release without physical tests.
