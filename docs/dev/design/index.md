# Design principles and accessibility

This page says how the app should feel and what the first screens must contain. It is a set of requirements and proposals for design work: no final mockups exist yet and nothing here has been usability-tested.

## Principles

- **A well-made system tool on each OS.** Do not port one interface to both platforms and do not stretch a phone screen onto a tablet.
- **Easy translation comes first.** The app is not a showcase of visual effects.
- **Adaptive from the start.** iPhone Duo, Android Fold and Flip, iPad and Android tablets are target form factors. Layout, lifecycle and accessibility requirements are fixed before the architecture and UI state contracts.
- **Design runs alongside the engine experiments.** Final polish comes after the speech pipeline is proven to work.
- **Calm visuals.** Clear typography, generous space, a considered grid, one obvious main command, few but informative animations, well-made states and transitions.
- **No promises the platform cannot keep.** The UI offers only what the capability matrix has confirmed.

## Main screen hierarchy

1. Mode: **Live translation** or **Conversation**.
2. Input language (or **Auto**), output language, direction swap where it makes sense.
3. Whether the app is ready to work offline.
4. One main command: Start, Pause or Stop.
5. The current translation.
6. Audio route and the **Audio / Text / Both** switch.
7. Original text, optional.

History and Settings are reached through native navigation and stay in the background. Transcription-only mode shows no unnecessary settings.

### By output mode

| Mode | Centre of attention |
|---|---|
| Audio only | Session status, actual route, Pause and Stop, a quiet speech and delay indicator |
| Captions | Large text, stable scrolling that keeps position, reading earlier phrases and returning to live |

Captions never jump on every partial result and never show outdated words as final.

### Conversation

- Sides A and B carry clear language names. Colour and flags are never the only difference.
- With Auto, show the suggested language, a button to confirm or correct it, and the direction.
- The manual fallback is plainly labelled A→B and B→A. It is never presented as simultaneous translation, see [ADR 0004](/dev/adr/0004-turn-based-conversation).
- **Shared screen:** a separate area for each person, text can be turned 180° by explicit choice, readable across a table.
- One shared Stop is reachable from both sides. A duplicated button never creates a second session.

## Onboarding

Proposal for the shortest path:

1. Choose a language.
2. See the missing pack and its size.
3. Start the download explicitly.
4. See “Ready to work offline”.
5. Press Start; the microphone is requested at that moment.

Before first use there is no account, no tutorial and no permission request for notifications, history or analytics. Choosing Auto never downloads models silently in the background: the app offers only the packs that are needed. The voice preview is generated on the device.

## Navigation and controls

- Use system sheets, menus, toolbars and navigation. Haptics are optional.
- History uses list–detail on wide windows. The model manager shows progress, space and errors. Route and language can be changed in settings.
- Do not create a separate screen for every small option.
- **One main command per screen.** It never covers captions, the hinge, the keyboard or system gesture areas.

## What is not copied between platforms

| Topic | iOS | Android |
|---|---|---|
| Visual language | Native controls, current Liquid Glass through system components, fallback on older OS | Material Components for Views, Dynamic Color where available and readable |
| Main command | Its own native control pattern | FAB or extended FAB allowed if it helps |
| Layout | Bounds of the window or scene | Window size classes and fold features |

iOS must not look like Material, and Android must not look like iOS. No decorative glass behind text. A FAB is optional; on expanded or tabletop layouts it may move into a toolbar or control panel. The final choice comes from usability and accessibility checks.

## Design work and deliverables

### Before product UI

- Study Apple HIG, Designing for iPhone Duo, Apple Design Resources and current Tech Talks; Android adaptive apps, Material 3, responsive layouts with Views, Large Screen App Quality. Links are on [iOS and Android](/dev/design/adaptive#platforms).
- Check the SDKs, simulators, API limits and real form factors available on the date of work.
- Study the UX of Apple Translate, Google Translate, Glose, EarPal and a few of the best native live-caption apps. Do not copy their assets.
- Test the person's tasks: in noise, bargaining, with headphones, talking over a counter, with large text, one-handed.
- Prototype 2–3 variants of the key screens, including folded and unfolded transitions. Choose by task completion, not by looks.

### Files to produce

These do not exist yet and appear in S2 in `docs/dev/design/`. Rules for [layouts](/dev/design/adaptive), [platforms](/dev/design/adaptive#platforms), [states](/dev/design/states), [accessibility](/dev/design/#accessibility) and [devices](/dev/quality/benchmarks#devices) are already here and get refined in place.

| Deliverable | Content |
|---|---|
| `information-architecture.md`, `user-flows.md` | Screens and paths |
| `design-tokens.md` | Meaning of tokens, not one pixel style for both systems |
| `design-review.md` | Reviews and usability sessions |
| `mockups/` | Wireframes and approved mockups, for example SVG or PNG with an openable source |

- Figma is not required and no cloud account is needed.
- Provide screenshots for each size and state, with sizes, spacing, typography, focus order and control behaviour.
- Never invent usability results: record participants, method and status.
- Mockups contain only fictional speech.
- Use system fonts, SF Symbols and permitted Android icons. Check the license of every asset we add.

## Accessibility, languages and UI speed {#accessibility}

Everyone should be able to use the app, and the interface must not disturb speech processing. Everything below is a requirement for future work; none of it is verified yet.

### Accessibility

- System light and dark themes.
- Dynamic Type and font scaling, including accessibility sizes.
- Contrast of at least 4.5:1, or 3:1 for large text, in both themes; meaning never carried by colour alone.
- Touch targets of at least 44 pt on iOS (our rule; [Apple](https://developer.apple.com/design/human-interface-guidelines/accessibility) calls it the default and allows 28) and 48 dp on Android.
- VoiceOver and TalkBack, semantic labels. Focus order is defined separately for the mirrored halves of the shared screen.
- Switch Control and Switch Access, keyboard and pointer.
- Partial text updates must not flood the screen reader or interfere with speech. Announce completed blocks, controlled by a setting. Screen reader speech and the translation would share the same headphones: how they take turns is an open design question.
- Reduce Motion and Reduce Transparency; no flashing. The waveform is optional and dimmed when saving battery.
- Large text readable from a distance.

### Localization

- System fonts with Cyrillic, Greek and diacritics.
- Room for long German strings; numbers formatted by locale.
- Pseudolocalization and readiness for right-to-left.
- Never rely on national flags.

### Privacy on screen

- During screen mirroring and in the app switcher, do not show private history unnecessarily. Evaluate native preview protection and do not promise that screenshots can always be blocked on iOS.
- The lock screen shows session status without text by default.
- Do not add permissions for decorative features.

### Rendering performance

- The interface never blocks the audio callback or model inference.
- Coalesce partial updates and waveform frames.
- Virtualize a long transcript.
- Do not keep two independent renderings of all data without need.

Measure jank and frame timing, first usable render, memory and audio gaps during resize, with Instruments, Android Studio profiling and physical tests.
