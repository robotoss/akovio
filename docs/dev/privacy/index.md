# Privacy and permissions

The app must follow these rules: what stays on the device, how history is protected and deleted, which permissions may be requested, and what must be proven before release. Nothing here is implemented or tested yet.

## What we promise

- No backend, cloud inference, accounts, analytics, advertising or tracking. No third-party crash reporting SDK. Apple and Google system diagnostics, controlled by the OS and the user, are acceptable.
- Speech is processed on the device. If something fails, the app processes locally or says it is unavailable; there is no cloud fallback.
- History is **off by default**. Source audio is not stored in the first version.
- The network is used only for pack downloads the user starts, links the user opens and reports the user shares. Nothing is sent automatically. Packs come from Apple, Google Play or GitHub ([ADR 0008](/dev/adr/0008-language-packs)): Google Play receives device metadata and the app version, GitHub sees the IP address. None of them ever receives speech, text or history.
- Secrets never go into preferences, source code or logs. History content is not written even to debug logs by default.
- Changing these rules or adding a dependency needs an ADR and the owner's agreement.

## What we protect against, and what we do not

Protected: history at rest and its copies in backups. **Not promised:** protection against root or jailbreak, or against someone holding an unlocked device. Physical erasure of flash memory and removal of copies already exported are not promised either.

The absence of a backend does not by itself make the product compliant with GDPR.

## History

### What is stored

Original text, translation, time, language, direction and uncertainty marks. The user turns it on explicitly, chooses retention (for example 1, 7 or 30 days, or forever) and can stop recording for the current session.

| Priority | Features |
|---|---|
| P0 | Session list, open with original and translation, time and languages, delete a session or everything, confirmation of irreversible deletion |
| P1 | Local search, select several segments or sessions, delete a fragment or date range |
| P2 | Export, see below |

When recording is turned off, the app says clearly that earlier records remain.

### Encryption and keys

- **SQLCipher Community Edition** is the main candidate. Version 4.22.0 is current (15 December 2026). We found no official way to use it from Kotlin Multiplatform on iOS, so that is an experiment.
- A shared schema in Kotlin Multiplatform is possible (SQLDelight or Room KMP only if real encryption is proven); native Swift and Kotlin drivers are acceptable.
- Unencrypted SQLite is never a fallback.
- On every open, check `PRAGMA cipher_version`; test that reading with a wrong key fails.
- The database key is random, 256 bits, from the system CSPRNG. On iOS it lives in the Keychain, on this device only and never synchronized. On Android it is wrapped by an Android Keystore key. We use Keystore directly because `androidx.security-crypto` is [deprecated](https://developer.android.com/jetpack/androidx/releases/security).
- Unlocking history with biometrics or the system PIN is the user's choice. No home-made cryptography.
- Keep the key and history content in memory no longer than needed.

### What happens to the data and its key

```mermaid Life of history data and its key
flowchart TB
  Off[History off]:::shared -->|user enables| Key[Create device-only key]:::native
  Key --> Db[Encrypted database]:::native
  Db -->|delete session| Del["Transaction, indexes, WAL checkpoint"]:::shared
  Del --> Db
  Db -->|delete all| Wipe[Close and delete files]:::native
  Wipe --> Kill[Destroy key]:::guard
  Kill --> Off
```

## Recording while the screen is locked: undecided

**Status: open, needs an ADR.** If the key is accessible only while the device is unlocked, we cannot guarantee that history is written while it is locked. Whichever option we choose, live audio translation must not depend on the database.

| Option | For | Against |
|---|---|---|
| Do not write history while locked (proposed secure default) | Simplest and safest | Gaps in history |
| Bounded buffer in RAM, written after unlock | Fewer gaps | Buffer can overflow or be lost; gaps must be marked |
| Write while locked, by deliberate user choice | Complete history | Weaker key protection; needs a documented threat model |

Whatever is chosen, the behaviour is visible to the user and gaps are marked.

## How history is deleted

- Delete segments and indexes in one transaction, then run a WAL checkpoint. Use `secure_delete` and `VACUUM` where they apply and the device can afford them.
- Delete everything: close the database, delete the files and destroy the key (crypto-erasure, if no other copies exist). New history gets a new key.
- Deleting a session leaves no search index behind.

## Backups and device protection

- Exclude the database, WAL and SHM files, exports and sensitive caches from cloud backups and device transfer where possible. This cannot be guaranteed: [Apple](https://developer.apple.com/documentation/foundation/optimizing-your-app-s-data-for-icloud-backup) treats the flag as guidance, and some [Android](https://developer.android.com/identity/data/autobackup) phones still copy data to a new device. The real protection is encryption with a key that never leaves the phone.
- Use iOS file protection and the Android sandbox.
- Protect the app switcher snapshot; add screen security for history if needed. Screenshots and accessibility are considered separately.

## Export (P2, proposal)

- TXT, Markdown, JSON, CSV (protected against formula injection); SRT or VTT optionally if timestamps are correct.
- The user chooses the content and range, previews the result, then opens the system share sheet or Files.
- Warn that a plain export is not protected and what happens next depends on the receiving app.
- Preferably offer a password-protected export: a vetted KDF and AEAD or archive format with an independent key. Test import and decryption separately.
- Keep no plaintext temporary files longer than necessary.

## Problem reports

**Report a mistake** builds a technical report on the device: version, platform, engine error codes. No audio, text or identifiers. The user previews it and sends it through the system mail or share sheet. If the user adds a phrase, warn that it will be transmitted. Nothing is sent automatically. See [ADR 0005](/dev/adr/0005-honest-accuracy). Where reports go is an [open question](/project/decisions#open-questions).

## How we check the network

| Check | How |
|---|---|
| Outgoing traffic | Release build with models loaded, network capture online and in airplane mode |
| Situations | Cold start, errors, locked screen |
| Scope | App process and system requests caused by SDKs; leave out unrelated OS traffic |
| iOS | Audit of calls and network libraries, capture on a physical device |
| Android | Check that dependencies bring no permission back into the merged manifest |
| Offline build | Android manual-import build without `INTERNET`, if distribution allows |

Models are local files with a verifiable manifest. Download and import are separate from inference; engines never download during a session.

Also audit dependencies, Apple privacy manifest and required reason APIs, SDK manifests, Google Data Safety and export compliance for encryption. Declare **Data Not Collected** only if what the app really does and every SDK comply. User support and email count too.

## History tests

- History off: no new rows, temporary files, logs with text or delayed flushes.
- Wrong key, inspection of files for plaintext, migrations, crash, backup restore.
- On lock, history follows the chosen default while live audio keeps working.

## Privacy policy and law

Publish the privacy policy on GitHub Pages or another static page: what is processed locally, what is saved only if the user opts in, which connections are used for downloads and voluntary export, and how to delete. Link it from the store page and from the app.

Before release, check the requirements of the EU and Cyprus: GDPR, the [DSA declaration and EU AI Act](/dev/release/#european-union), rules on consent and recording, and store regional availability. Running locally lowers the risks but does not exempt the app. Do not state that Apple Live Translation is restricted in the EU for a particular reason without a current official source.

Version for users: [Privacy and history](/guide/privacy). Full list: [Permissions](/dev/privacy/#permissions).

## Permissions {#permissions}

This register lists every permission, background mode and related capability, with the reason and the limits for each. It is a plan: there is no manifest yet. Any unexplained permission blocks a release.

### What to record for each entry

Tie every permission, entitlement, background mode, required-reason API and SDK to a real function. Record for each: platform and version, exact manifest key, purpose string per language, moment of request, data, where it is processed and stored, what leaves the device, behaviour on refusal, how to revoke, test, and evidence for review.

### Register

#### Microphone and speech

| Key or capability | Why | Limits and checks |
|---|---|---|
| iOS `NSMicrophoneUsageDescription` | Capture speech for local translation | Only after Start or Auto detection by user action; clear localized string; stops on Stop; refusal keeps history and settings working |
| Android `RECORD_AUDIO` | Same | Runtime grant before start; test deny and revoke; never started secretly |
| iOS speech recognition permission | Only if the system Speech API is used | Own recognition does not need it; a system engine is allowed only after offline and privacy checks |

#### Background work

| Key or capability | Why | Limits and checks |
|---|---|---|
| iOS `UIBackgroundModes=audio` | Keep an active session while locked | Only if proven; never keeps an idle app alive; review video, indicator, Stop |
| Android `FOREGROUND_SERVICE`, `FOREGROUND_SERVICE_MICROPHONE`, type `microphone` | Continue capture started by the user | Started from visible UI, ongoing notification with Stop; never from boot or background against the rules |
| Android `FOREGROUND_SERVICE_MEDIA_PLAYBACK`, type `mediaPlayback` | Only if background speech output really needs it | Justify by SDK and test; do not add automatically |
| Android `POST_NOTIFICATIONS` | Notification of an active session, if applicable | Check refusal per OS version; never for ads or reminders |

#### Audio devices, network, files, history

| Key or capability | Why | Limits and checks |
|---|---|---|
| Bluetooth: Android `BLUETOOTH_CONNECT`, iOS Bluetooth purpose string | Only if the chosen native API really requires it for the headset | Prefer the system route picker; no scan, location or extra device access; check each platform separately |
| Android `INTERNET`, if needed | Explicit pack download only | Prefer store delivery APIs; manual-import build without it if possible; no egress during inference; fixed host list |
| Face ID purpose string, `BiometricPrompt` | Optional unlocking of history | Only when protection is enabled; no access to biometric templates; not needed for translation |
| System document picker and share sheet | Import packs, later export history | No broad storage permission; the user picks the file |

### Purpose strings

Proposed iOS microphone string. Check the wording against [Apple's purpose string guidance](https://developer.apple.com/help/app-review/guideline-reference/5-1-1-purpose-strings/).

| Language | Text |
|---|---|
| EN | “The microphone captures nearby speech to translate it on your device.” |
| RU | «Микрофон нужен, чтобы переводить речь вокруг вас прямо на устройстве.» |

Strings for the other supported languages are still to be written.

### What the app tells the person

- Before starting: the microphone is active, and history is saved only if turned on.
- When talking with another person: think about their consent and local rules. A recording indicator does not replace consent.

### Never request

- Camera, contacts, location, background location
- Advertising ID or tracking permission (ATT), push
- Accessibility service, SMS, broad file access

Do not add permissions from templates or SDKs “for later”. System crash reporting by Apple or Google is not turned into the app's own telemetry.

### CI comparison

Planned check: CI compares this register with the final `Info.plist`, entitlements, `PrivacyInfo.xcprivacy` and the **merged** `AndroidManifest`. A difference that the register does not explain fails the build and blocks the release.

Related: [Privacy and permissions](/dev/privacy/), [Releasing to the stores](/dev/release/), [CI](/dev/quality/ci).
