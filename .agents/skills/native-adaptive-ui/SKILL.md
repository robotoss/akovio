---
name: native-adaptive-ui
description: Design or change Akovio screens on iOS or Android. Use for any UI work - layout, navigation, states, foldables, tablets, accessibility.
---

# Native adaptive UI

1. Use SwiftUI with UIKit on iOS, and Views with XML and Material Components on Android. No Compose, WebView or shared renderer.
2. Lay out by the window's real bounds, safe areas, fold position and font size. Never by device name or fixed orientation.
3. A rebuilt view attaches to the running session. It never starts a second capture, resets captions or repeats speech.
4. One main action per screen. Stop is always visible and reachable.
5. Cover every state from `docs/dev/design/states.md`, including errors, missing packs, denied microphone and uncertain speech.
6. Check the largest font, light and dark, screen reader order, keyboard, long German and Greek text, and that no meaning depends on colour alone.
7. Save screenshots at compact, medium and expanded widths. Say whether each came from a simulator or a device.

Platform details: `docs/dev/design/adaptive.md`.
