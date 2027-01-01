# From speech to translation

This page follows speech from the microphone to the headphones and shows what may still change at each step. The commit and queue rules are proposals until they are tested and fixed in an ADR; the guarantees about spoken text are requirements.

## Pipeline

```mermaid From microphone to headphones
flowchart TB
  subgraph hear["Hear"]
    direction LR
    Cap["Native capture"]:::native --> Ring["Bounded ring buffer"]:::native --> Vad["Resample, VAD"]:::native
  end
  subgraph understand["Understand"]
    direction LR
    Asr["Streaming ASR, language ID"]:::model --> Stab["Stability check"]:::guard --> Mt["Incremental translation"]:::model --> Com["Commit policy, guards"]:::guard
  end
  subgraph speak["Speak and show"]
    direction LR
    Tts["Normalize, synthesize"]:::model --> Q["Ordered PCM queue"]:::shared --> Play["Native playback"]:::native
  end
  Ui["Captions: draft text first, then final; optional history"]:::shared
  hear --> understand --> speak
  understand --> Ui
```

Original text, translated text and voice can be switched on and off independently. Audio only, captions only, both, and recognition without translation or speech are all valid. A disabled stage does not run its model. If history is off, the session is not stored. If every output is off, listening stops: the app never records in the background without a purpose.

## Text states

```mermaid What may still change
stateDiagram-v2
  [*] --> hypothesis
  hypothesis --> hypothesis : revised
  hypothesis --> stable
  stable --> committed
  committed --> spoken : playback starts
  spoken --> [*]
```

| State | May change? | Meaning |
|---|---|---|
| `hypothesis` | Yes | Partial result of an engine |
| `stable` | Rarely | Prefix judged unlikely to change |
| `committed` | Only before playback, with safe cancel and regeneration | Accepted for speaking |
| `spoken` | Never | Immutable log of what was heard |

The commit ledger keeps the mapping between source spans and target spans, so nothing is skipped or voiced twice.

## Commit rules

- Audio capture keeps one input stream. Timestamps are preserved through resampling. Audio is converted to 16 kHz mono only if the model needs it.
- Recognition uses a stable prefix, VAD endpointing and enough pre-roll. A second pass runs only outside the critical path. A window or a pause must not produce duplicates.
- A number spoken quickly is committed once the whole number has been said, not word by word.
- Translation re-translates the growing context with a bounded window and a cache, and aligns the source span with the target prefix. Names, numbers, units and negations are protected.
- Two hypotheses agreeing is not enough: the unit of meaning must also be complete.
- A spoken prefix is never replaced, even if word order in the translation changes. If it cannot be continued reliably, the app waits for the end of the phrase or issues an explicit correction.
- The app never invents words and never hides gaps.

Language identification uses hysteresis and caches or preloads only a limited number of models. Mixed speech is handled within what the engine can really do. Doubtful text is handled as described in [When the app is unsure](/dev/architecture/uncertainty).

## Grouping for speech

- Speak groups that make sense and sound natural, never fragments of words.
- Normalize punctuation and text; keep the same voice and style.
- Use a small lookahead where the engine supports it, and prepare the next PCM while the current one plays.
- Verify whether an engine truly streams PCM or generates the whole utterance first.
- Unplayed audio can be cancelled. Transitions have no clicks, and neighbouring utterances never overlap.

## Queue and backlog

| Rule | Detail |
|---|---|
| Bounded queue | No unbounded growth of text or audio |
| Catch up gently | With Sync on, adaptive speed-up that keeps pitch, 1.0–1.25x; with Sync off, normal tempo ([ADR 0007](/dev/adr/0007-clause-speech)) |
| Trim only silence | Remove artificial pauses only |
| Keep content | Full translation mode never drops meaningful speech |
| Show the lag | If people speak faster than the translation can be voiced, lag is unavoidable and the app shows it |
| Skip to live | Explicit action with a warning; text is kept if history is on |
| No summaries | A summary never stands in for the translation |

Modes such as Fast, Natural and Accurate may change commit delay, group size and speed, but must never lose meaning silently.

## Workers and resources

Capture, recognition, translation, synthesis and playback run in parallel on bounded workers with control of threads, priorities, RAM and thermal state.

- Heavy models do not run at the same time without measurements that allow it.
- Engines warm up after the languages are chosen, and runtime and model sessions are reused.
- Read-only weights are memory-mapped where supported.
- On older devices quality may drop, and the user can see it. The cloud is never used.

::: warning The capture callback is real-time
It does no disk or network work, no large allocation, no blocking call and no UI work. Overflow of the ring buffer is reported explicitly. See [audio](/dev/architecture/audio).
:::

## Cases the shared tests must cover

Mutable prefix, duplicate revisions, out-of-order events, races between commit and cancel, stale PCM, silence, a wrong partial number, a negation that turns into an affirmation, a language or direction switch mid-session, a disconnected device, the queue, and a monotonic clock. No committed span may be spoken twice without an explicit correction event.
