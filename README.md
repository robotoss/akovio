<div align="center">

<img src="docs/public/logo.svg" width="120" alt="Akovio logo">

# Akovio

**The speech interpreter that stays on your phone.**

Listens to the speech around you and speaks the translation into your headphones.<br>
No cloud. No account. No ads. Free for everyone.

[![Status: step 1](https://img.shields.io/badge/status-step_1_%C2%B7_experiments-ffc53d)](docs/project/roadmap.md)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-1b1b1f)](LICENSE)
![Platforms: iOS and Android](https://img.shields.io/badge/platforms-iOS_%C2%B7_Android-1b1b1f)

[For users](docs/guide/index.md) · [For developers](docs/dev/index.md) · [Roadmap](docs/project/roadmap.md) · [Русский](docs/ru/index.md)

</div>

> [!NOTE]
> Akovio is being designed. There is no app to install yet, and everything below describes the goal.

## Why Akovio

- **Private by design.** Recognition, translation and voice all run on the device.
- **Works offline.** On a plane, abroad without roaming, in a basement.
- **Honest.** When it is not sure, it says so: "about five thousand, I think". It never invents what it did not hear.
- **Three languages first.** Greek, Russian and English, then Spanish, Italian, French, German and Portuguese.
- **Small.** The app, models and voice for a pair of languages fit in 1 GB.

## Quality, in the open

Targets are public from day one. Results appear here only after a real run on a physical phone.

| What we check | Target | Result |
|---|---|---|
| End of a short phrase to first translated sound | 0.8–1.5 s (median) | not measured |
| Lag behind normal speech | 2–3 s (median) | not measured |
| Non-stop work | 60 min without a failure | not measured |
| Network requests during translation | 0 | not measured |
| Test coverage | reported by CI | no product code yet |

[All metrics](docs/data/metrics.json) · [How we test](docs/dev/quality/index.md)

## Run the docs

Needs Node.js 22 or newer.

```bash
cd docs && npm ci && npm run dev
```

## Repository

| Folder | Contents |
|---|---|
| [`app/`](app) | Shared Kotlin core, native iOS and Android apps |
| [`models/`](models) | Model manifests, licenses, checksums |
| [`benchmarks/`](benchmarks) | Measurements and test recordings |
| [`docs/`](docs) | Documentation site and project data |
| [`tools/`](tools) | Repository scripts |

Want to help? Start with [CONTRIBUTING.md](CONTRIBUTING.md) and the [open questions](docs/data/questions.json).

## License

The code is open under [Apache-2.0](LICENSE). The Akovio name and logo are not: forks are welcome [under their own name](TRADEMARK.md). Models and voices keep their own licenses.
