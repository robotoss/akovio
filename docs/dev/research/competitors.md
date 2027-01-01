# Competitors

As of 2027-01-01 we found **no free app that combines continuous speech into headphones, full offline use, Greek and Russian**. So we build Akovio ourselves, reuse open components and do not fork an existing app. This conclusion rests on store pages and documentation; no product was installed or tested (**NOT RUN**).

## Comparison

| Product and platform | Offline | Spoken output | Greek and Russian | Price or license |
|---|---|---|---|---|
| [Apple Live Translation](https://support.apple.com/en-us/123185), iOS | After downloads | Continuous, AirPods | Neither | With iPhone |
| [Google Translate](https://support.google.com/translate/answer/6142474?hl=en), Android, iOS | Pixel 9–11 only | Yes | Offline: Russian only | Free |
| [Samsung Interpreter](https://news.samsung.com/global/samsung-expands-language-support-across-ai-experiences-on-galaxy), Galaxy | Claimed, with packs | Yes | Russian only | With Galaxy |
| [RTranslator](https://github.com/niedev/RTranslator), Android | Yes | Turn by turn | Both | Apache-2.0 code |
| [Offline Translator](https://github.com/DavidVentura/offline-translator), Android | Yes | Read aloud, no live mode | Both likely | GPL-3.0 |
| [EarPal](https://apps.apple.com/us/app/earpal-translator/id6761786603), iOS | Claimed | Yes | Russian; Greek not named | Free 60 min a month, Pro |
| [Echo](https://apps.apple.com/us/app/id6742157123), iOS | Claimed | Continuous, headphones | Russian only | Free |
| [Parley](https://apps.apple.com/app/id6775229382), iOS | Claimed | Optional | Russian only | Free |
| [Translate Speech Live](https://apps.apple.com/us/app/translate-speech-live/id6761038727), iOS | Partly | Not stated | Both | Free, Pro |
| [Glose](https://apps.apple.com/us/app/glose-transcribe-translate/id6845801950), iOS | Yes, unless you add your own API key | Not stated | Not listed by name | Free |
| [LiveSub](https://apps.apple.com/us/app/livesub/id6771318855), iOS | Claimed | Not stated | Not checked | $1.99 |
| [LiveSub: Hear & Translate](https://apps.apple.com/us/app/livesub-hear-translate/id6825362454), iOS | Claimed | Automatic with headphones | Not named | Free |
| [Hearvia](https://apps.apple.com/cy/app/hearvia/id6823200947), iOS | Optional modes | Subtitles | No Greek listed | Free |
| Tilma | not found | not found | not found | UNVERIFIED |

"Claimed" means the store description says so.

## Platform features

- **Apple.** The [availability page](https://www.apple.com/ios/feature-availability/) lists neither Greek nor Russian for Live Translation with AirPods. Greek is also absent from the Translate app list; Russian is there. It needs iPhone 15 Pro or later, iOS 26, Apple Intelligence and specific AirPods. Apple [announced the EU launch](https://www.apple.com/ie/newsroom/2025/11/live-translation-on-airpods-expands-to-the-eu/) for December 2025; we have not checked it on a device.
- **Google.** Headphone live translate works on Android and [iOS](https://techcrunch.com/2026/03/26/google-translates-real-time-headphone-translations-feature-expands-to-ios-and-more-countries/) with over 70 languages. Offline live translation is [limited to Pixel 9, 10 and 11](https://support.google.com/translate/answer/6142474?hl=en), in pairs with English; Russian is among them, Greek is not. The same page says it continues with the screen locked.
- **Samsung.** The October 2026 list of 24 Galaxy AI languages includes Russian but not Greek.
- **Telegram.** It is not an offline speech interpreter. It released on-device [recognition](https://t.me/s/durov) and an early-stage [translation library](https://github.com/dkaraush/tinytranslate); we found no voice synthesis or interpreter mode.

## What users complain about

| Lesson | Evidence |
|---|---|
| Delay breaks conversation, worse in noise | [Which? test of Apple](https://www.which.co.uk/news/article/we-tested-apples-live-translation-feature-does-it-really-work-aClEt6o0zOut), 28 July 2026 |
| Hearing the speaker and the voice-over together distracts | Same test |
| A missing system voice engine blocks the app | [RTranslator issue 8](https://github.com/niedev/RTranslator/issues/8), custom Android ROMs |
| Voice quality varies inside one engine: odd pauses, rushed Russian | [Offline Translator issue 137](https://github.com/DavidVentura/offline-translator/issues/137) |

So: never depend on a system engine without a fallback, listen to every voice before shipping it, and show text even if speech fails.

## Build, fork or reuse

| Option | For | Against |
|---|---|---|
| Fork RTranslator | Greek and Russian work offline today | Android only, turn by turn, [1.2 GB download and 6 GB RAM](https://github.com/niedev/RTranslator), NLLB is non-commercial |
| Fork Offline Translator | Same model families as ours, [voice input since 0.9.0](https://github.com/DavidVentura/offline-translator/releases) | Android only, GPL-3.0 against our Apache-2.0, no live mode |
| **Build, reuse libraries** | iOS first, streaming design, our own size limit | Most work |

**Recommendation: build.** Reuse libraries and models whose licenses fit. Study RTranslator for turn taking and Offline Translator for pack management; copy no GPL code.

::: warning The gap may close quickly
Several iOS apps in this table were released or updated within the last three months. Repeat this check before the public release, and do not claim to be the only such app.
:::

## What is still unchecked

- Install RTranslator, Offline Translator, EarPal, Echo and Translate Speech Live and run the [test procedure](/dev/research/competitors#method) in airplane mode.
- Check whether EarPal or Translate Speech Live really translate Greek offline; Apple's Translate list has no Greek.
- Search Google Play, F-Droid and the Cyprus storefront more widely. Our search was not exhaustive.
- Confirm Apple's EU availability and Google's Greek in headphone mode on a phone.

All sources were opened on 2027-01-01.

## How we compare products {#method}

The method for testing other products. So far we have read only store pages and documentation; no product has been installed.

### Where to search

App Store (including the Cyprus and EU storefronts), Google Play, F-Droid, GitHub, Hacker News, Reddit.

### Comparison criteria

| Area | Check |
|---|---|
| Freshness | Current version and release date, last commits, known problems |
| Cost | Price and in-app purchases |
| Independence | No servers; works offline after downloads |
| Modes | Continuous speech into headphones; two-way conversation |
| Coverage | All target languages |
| Openness | Source code and license |
| Footprint | App and model size |

### Test procedure

1. Take the same licensed 5–10 minute recording for every product.
2. Use the same devices, headphones and playback speed.
3. Download all packs, then switch on airplane mode.
4. Record results against the criteria above with versions and dates.
5. If the product was not tested on a device, fill in only what the documentation says and mark it **NOT RUN**.

The output is a competitor matrix and a build, fork or reuse verdict (tasks S0-04 and S1-08). The [rules for the verdict](/dev/research/) apply.
