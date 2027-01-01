# 0003. Size limit

**Accepted** · 2027-01-01 · owner decisions D-06 and D-10

## Context

The first draft aimed at 200–250 MB for the app with one active language set. That left almost no room for natural voices, two-way conversation or a small language model. The owner set a wider limit.

## Decision

- The installed app without models: **up to 200 MB**.
- The app and everything needed for **one language pair** (the language you hear and the language you get), in both directions: **up to 1 GB**.
- More languages are separate packs the user adds. With them the total may exceed 1 GB, and the download screen says so.

## What fits

This is an **estimate** from published files checked on 2027-01-01, not a measurement on a phone. Sizes are **installed**: the model files download compressed and take more space once unpacked. It shows only that the limit is realistic.

| Part | One pair (EL and RU) | Three languages (EL, RU, EN) | All eight languages |
|---|---|---|---|
| App, at its limit | 200 MB | 200 MB | 200 MB |
| Recognition, voice activity and language ID (TinyASR) | 85 MB | 85 MB | 159 MB |
| Translation (TinyTranslate), both directions | 70 MB | 91 MB | 194 MB |
| Voice (Supertonic 3 INT8, one engine for all languages) | 145 MB | 145 MB | 145 MB |
| **Total** | **about 500 MB** | **about 520 MB** | **about 700 MB** |
| Left within 1 GB | about 500 MB | limit does not apply | limit does not apply |

The smallest ready-made, openly licensed model we would trust with error repair, Qwen3 0.6B at 4 bits, is a 344 MB file. It fits next to one pair. Its reported peak memory of 1.5–2.1 GB is a harder limit than disk, see [Translation](/dev/research/translation).

The voice line is only a rough guide: each language will get its own voice ([ADR 0008](/dev/adr/0008-language-packs)), so the totals for three and eight languages will change. Piper voices, for example, take about 63 MB per language. See [Voices and audio](/dev/research/voices-and-audio).

## Consequences

- A local language model is no longer ruled out by size. It still has to prove its value, see [Context and mixed languages](/dev/research/translation-quality).
- Disk size is not memory. Only the engines in use are loaded, and peak RAM is measured separately on every test device.
- The download screen shows the size of each pack and the total.
- Store download size, installed size, pack size and temporary update space are reported as separate numbers.
- During an update, old and new versions of a pack exist side by side. That temporary space must be checked before the download starts.

## Revisit when

If measured sizes differ from the estimate by more than 20%.
