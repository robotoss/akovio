# Sizes and platforms

Screens adapt to the window they have, not to the device model. Layouts for foldables and tablets are designed from the start, not in the last step, and we claim nothing about them until the checks below are done.

## Layout by context

| Context | Live translation | Conversation | History and Settings |
|---|---|---|---|
| Compact portrait, cover screen | One column, large translation, reachable Stop | A and B in one column, switched or stacked | List then detail |
| Compact height, landscape | Side or compact controls; text not covered | Two areas if wide enough, else stack or scroll | Window never locked to portrait |
| Flat unfolded, wide | Original and translation side by side, segments linked | One area each for A and B, shared controls | List–detail or side pane |
| Book posture, vertical fold | Panes on both sides of the hinge | A and B, or original and translation, in safe regions | List and detail on different sides |
| Tabletop, laptop posture | Captions on top, controls below, hands-free | Adjustable split; shared screen only if it is really readable | Scroll and controls clear of the fold |
| Tent, opposite sides | Adapt the available window; test real reading | Shared screen if the SDK allows, else one screen with two zones | Never push private data to another screen |
| Tablet, expanded, desktop window | Large transcript, optional source pane and settings | Two full language panes, Stop equally reachable | Sidebar or list–detail, resize, keyboard and trackpad |
| Split View, free resize | Smooth move to compact layout | Keeps directions, choices and scroll | Keeps the open item |

## Posture and window rules

- Decide from the **actual window bounds**, safe areas, text size, height and the position of the fold, hinge or occlusion. Never from the device name, the global screen size or orientation alone.
- Not every wide screen is a foldable.
- No text in a region that cannot be seen.
- On a small window with the largest font, scrolling and less visible content are fine; controls never disappear. Two panes are not mandatory.

::: warning Three different capabilities
“Two panes in one window”, “output to two physical displays at once” and “two independent audio outputs” are separate things. Investigate each on its own; none is guaranteed.
:::

- No camera permission, OEM or private API, overlays or a fake second scene to reach an unsupported external display.
- If a documented API offers concurrent cover and inner presentation: separate opt-in, minimum data, immediate stop and clear. Otherwise one screen with the shared-screen mode.
- Never switch a second display on automatically and never send history there without an explicit choice.

## Session continuity

The session lives independently of the screen. This is an architecture contract.

- The shared `SessionCoordinator` owns the single active session, immutable replayable UI snapshots, monotonic timestamps and the recognition, translation and speech queues.
- The platform audio owner is independent of the screen and is not recreated when a view or Activity is rebuilt.
- Layout and posture state stay in the native layer. The shared domain does not import UIKit or WindowManager and does not choose layouts by device.
- `sessionId`, sequence IDs, routes, model leases, language pair, committed spans, playback cursor and history policy survive UI changes.
- A new scene or Activity subscribes to the existing state. Atomic commands prevent two Starts or Stops, repeated speech and duplicate history.
- Several windows: one physical audio owner, explicit control, the second view is passive by default, a new microphone never starts silently.
- A resize does not reset the live transcript, mode, language, voice, playback queue, history selection or scroll anchor.
- If the OS really interrupts audio: show it, resume only by the allowed rules and record the gap. Never promise uninterrupted work against a system restriction.

See [Audio and background work](/dev/architecture/audio).

## Acceptance

For every device, OS, window and posture record: simulator or physical, route, build, layout, font scale, theme, result, screenshot or video, defect.

### Minimum set

| Target | How it can be checked now |
|---|---|
| Compact iPhone | Simulator |
| Current regular iPhone | Physical |
| iPhone Duo: outer, inner, poses | Simulator only (Xcode Device Hub) |
| iPad full, narrow, split | Simulator only |
| Compact Android phone | Physical phone if it is compact, else emulator |
| Fold, square 1:1 and wide 4:3 inner displays | Physical Fold/Flip for its own shape, else emulator |
| Flip and hinged profiles | Physical Fold/Flip or emulator |
| Tablet and multi-window | Emulator |

A simulator result is never reported as a physical one. The devices are listed in [Device matrix](/dev/quality/benchmarks#devices).

### Checks

1. On every target: live translation, conversation, text only, audio only, model and voice settings, history list and detail, denied permission, error, active session.
2. **At least 20 fold, unfold, resize or rotate transitions** during an active session on a reference foldable (the count is a proposal). Verify: no new `sessionId`, no duplicate committed spans, no audio gaps or model reloads caused by UI, choices kept, Stop reachable.
3. Log the reason separately when the physical audio route changes.
4. Shared screen: both people can read and the controls work from both sides.
5. Large fonts, dark and light, screen reader, system insets, narrow split, long translations: nothing important is covered or clipped, and Stop is always reachable.
6. Snapshot or UI tests in CI for compact, medium and expanded widths.

Independent physical displays are tested only after a capability test. A real hardware review is required before calling anything optimized for Fold or Duo. A hardware-specific capability may be explicitly limited after the owner agrees.

## iOS and Android {#platforms}

This section lists the components, the APIs to verify and the pitfalls on each platform. Signatures and availability are **unverified** in this project: there is no Xcode or Android build yet.

### iOS, iPadOS and iPhone Duo

#### Components

SwiftUI, with UIKit where needed: basic layout containers, `NavigationStack` and `NavigationSplitView`, toolbar, sheets, adaptive presentations, size classes, safe area, Dynamic Type.

#### Rules

- Views take the bounds of the current window or scene. Do not use `UIScreen.main` or `userInterfaceIdiom` to decide layout.
- Keep the hierarchy correct with vertical tab bars or toolbars and system reserved areas.
- Prefer the automatic adaptation of standard components.
- Guard extra APIs by availability and provide a fallback for older supported iPhones.
- The build SDK is not the deployment target. Do not raise the minimum OS only for visual effects if the basic flow and security work on older ones.
- Do not request camera access.

#### To verify

| Item | What to check |
|---|---|
| iOS SDK | Official docs on 2027-01-01 name iOS 27.1 for Duo optimization (**upstream claim**) |
| Xcode Device Hub | Duo poses in the simulator |
| `ArrangementView` | Exists in the chosen SDK; signature and availability |
| `ReservedRegion` (SwiftUI), `UIView.ReservedRegion`, `UIArrangementViewController` | Same |
| Dual physical display | The only documented way to use the outer screen while open needs an active camera session ([Tech Talk](https://developer.apple.com/videos/play/tech-talks/111464/)). Camera is out of scope, so plan for one screen on Duo |

#### What to exercise

Outer and inner screens, open and partly folded, book, tabletop or laptop, tent, rotation, Split View on Duo, resizable iPadOS windows, Stage Manager where available, system bars and Dynamic Island, scene changes.

#### Store screenshots

Use the current App Store Connect rules, including Duo. Apple announces Duo screenshot requirements from April 2027, but official pages describe the SDK scope differently (**unverified**): check the actual requirement right before submission. Prepare Duo assets early; add badge or optimization metadata and a Featuring Nomination only after it is confirmed to work.

### Android: phones, foldables, tablets

Views and XML. **No Compose**, including for adaptive layout: Views and WindowManager provide the needed primitives.

#### Components and APIs to verify

| API | Use |
|---|---|
| ConstraintLayout, fragments, Material Components, `WindowInsets` | Base UI |
| Jetpack WindowManager: `WindowMetricsCalculator`, `computeWindowSizeClass()` | Window size |
| `WindowInfoTracker`, `WindowLayoutInfo`, `FoldingFeature` | Fold and hinge |
| `SlidingPaneLayout` | List–detail |
| Activity Embedding, `ActivityEmbeddingController` | Only if justified and supported by the device |

Confirm current library versions before use.

#### Pitfalls

- Use window size classes including height, live window bounds, and `FoldingFeature` bounds, orientation, state, `isSeparating` and occlusion.
- Even a flat device with a physical hinge may need the content split.
- Some foldables can show content on both screens at once; Google's own example is an interpreter ([documented for Pixel Fold, Android 14+](https://developer.android.com/develop/adaptive-apps/guides/foldables/support-foldable-display-modes)). It is a later option for the shared screen, checked at run time.
- On screens 600 dp and wider, apps for Android 16 and later cannot lock orientation or size.
- Combine current resource qualifiers with runtime posture.
- Do not force orientation or restrict resizing.
- Handle Activity recreation, multi-resume, density and font-scale changes, keyboard, edge-to-edge and system gestures.
- Support cover and flip screens only within the window and API actually provided.
- Check Samsung, Google and other OEM features, but never make the basic experience depend on them.

#### What to test

Current Fold devices with square and wide inner displays, Flip, dual-screen or hinged profiles where available, tablet and compact phone. Use emulator profiles and physical devices where possible. Check the [adaptive app quality](https://developer.android.com/docs/quality-guidelines/adaptive-app-quality) list: “adaptive ready” is the minimum, “adaptive optimized” the aim. Check the Google Play requirements for tablet and foldable screenshots and for large-screen discoverability.

### Official sources

Checked 2027-01-01. Check again on the date of work.

#### Apple

- [Preparing for iPhone Duo](https://developer.apple.com/iphone-duo/prepare/)
- [Designing for iPhone Duo](https://developer.apple.com/design/human-interface-guidelines/designing-for-iphone-duo)
- [Adaptive layout Tech Talk](https://developer.apple.com/videos/play/tech-talks/111463/)
- [Prepare your app Tech Talk](https://developer.apple.com/videos/play/tech-talks/111461/)
- [HIG: Layout](https://developer.apple.com/design/human-interface-guidelines/layout)
- [Liquid Glass](https://developer.apple.com/documentation/technologyoverviews/liquid-glass)
- [iPad multitasking](https://developer.apple.com/documentation/uikit/multitasking-on-ipad-mac-and-apple-vision-pro)
- [Screenshot specifications](https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications)
- [Duo store announcement](https://developer.apple.com/news/?id=kkphp5qo)

#### Android

::: warning Google now puts Compose first
Since May 2026 Android develops new interface features for Compose, and classic Views only get maintenance ([announcement](https://android-developers.googleblog.com/2026/05/android-ui-development-is-compose-first.html)). Views still work and nothing is removed, but new adaptive components will not arrive there. Our choice of Views is the owner's constraint; it is raised again as Q-27.
:::

- [About foldables](https://developer.android.com/develop/adaptive-apps/guides/foldables/learn-about-foldables)
- [Make your app fold aware](https://developer.android.com/develop/adaptive-apps/guides/foldables/make-your-app-fold-aware)
- [Responsive and adaptive design with Views](https://developer.android.com/develop/ui/views/layout/responsive-adaptive-design-with-views)
- [Window size classes for Views](https://developer.android.com/develop/ui/views/layout/use-window-size-classes)
- [Two-pane layouts](https://developer.android.com/develop/ui/views/layout/twopane)
- [Activity embedding](https://developer.android.com/develop/ui/views/layout/activity-embedding)
- [Floating action button](https://developer.android.com/develop/ui/views/components/floating-action-button)
