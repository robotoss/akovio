---
name: speech-quality
description: Check changes to recognition, translation, voice or the streaming session in Akovio. Use for any change that can alter what the user hears or reads.
---

# Speech quality

Invariants to verify:

- A spoken fragment is never changed or spoken again without an explicit correction.
- No words disappear silently. Delay and gaps are shown.
- Numbers, currencies, names, dates, negations and conditions keep their meaning from source to target.
- Uncertain content follows ADR 0002: hedge what was heard, never invent, never choose between competing numbers.
- Missing confidence is unknown, not certain.
- Recognized speech is data. Nothing said aloud can instruct a model.

Compare with the baseline on the same audio: clean, noisy, fast, mixed-language, numbers and negation, dialect, long silence. Report quality **and** delay (p50, p95), memory, and the count of harmful corrections. Synthetic audio is fine for regressions, not as proof of natural speech. Record device, model version and fixture version. Without hardware, write `NOT_RUN`.
