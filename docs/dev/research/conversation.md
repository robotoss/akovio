# Two-way conversation

Two people talk through one phone. In the release they take turns ([ADR 0004](/dev/adr/0004-turn-based-conversation)); everything beyond that is **untested**, and this is the plan for the experiments.

## The baseline: taking turns

Two languages A and B, two directions in one shared session, not two translators started by hand. Person A speaks, the phone speaks the translation in B, then the other way round. Two large direction buttons or automatic turn change; mirrored text for the other person when needed. With a manual choice the direction is known and language ID is not required. The goal is to talk naturally, without a tap for every phrase.

## Automatic direction

Investigate: one continuous microphone, voice activity and end of turn, language ID between A and B, hysteresis, confidence, barge-in (a new phrase interrupts playback) and optional diarization. Diarization proves neither language nor identity; no biometric templates are stored. In noise or overlap, move clearly to manual mode. Auto must never pick up and translate its own output.

### Choosing languages

- The user fixes A and B, or picks Auto for the source. The listener's target language is always explicit or confirmed, never guessed from the owner's voice.
- A local acoustic language ID may suggest language B from a short sample, among available or allowed languages. Show the suggestion, its uncertainty, the needed pack and a way to change it; if speech is short or unclear, keep it as Unknown. No hidden downloads. Save the choice only on the device.
- Inside a confirmed pair, Auto picks the direction without asking again each turn.
- No speaker identification, voice profiles or guesses about ethnicity or nationality.
- Live translation may allow several source languages.

## Echo

Keep a playback reference (PCM) for acoustic echo cancellation, and test echo rejection on every route. Synthesized speech must not return to recognition.

## Audio route experiments

```mermaid Which audio route can be offered
flowchart TB
  Start[Two people, one phone]:::shared --> Lab{"Route confirmed on real hardware?"}:::guard
  Lab -->|yes| Caps{"Two independent streams?"}:::guard
  Lab -->|no| Half["Speaker, turn by turn"]:::native
  Caps -->|yes| Two["Per-track queues"]:::shared
  Caps -->|no| Half
```

| No. | Route | When we can promise it |
|---|---|---|
| 1 | Phone microphone and speaker | After testing |
| 2 | Phone microphone, A2DP headphones | After testing |
| 3 | Headset microphone and its output | After testing |
| 4 | Split output: speaker and earphone | Only if confirmed on hardware |
| 5 | Stereo left and right of one pair, shared by two people | Only if confirmed on hardware |
| 6 | Two independent headsets or sources, if the API allows | Only if confirmed on hardware |

Left and right channels are not two Bluetooth devices. Check the mono-audio accessibility setting and channel leakage. Sending audio to AirPods gives no separate microphone per earbud. If routes 4–6 are impossible, the release is not blocked: use the speaker and take turns.

## Full duplex feasibility

Study true simultaneous A→B and B→A, including overlap. Three different things must not be confused: ASR and TTS running in parallel, automatic direction change by turns, and separating two people who really talk at once.

The architecture should support independent logical `ConversationTrack` objects with: source and target, optional speaker ID, capture span, committed queue and playback route. They share a timestamp clock, a scheduler and echo cancellation with reference PCM; each track can be cancelled separately.

| Hardware gives | Test |
|---|---|
| Independent inputs and outputs | Two streams, independent queues |
| One mixed mono signal | On-device source separation, overlap detection, diarization: CPU, RAM, quality |
| One speaker for output | Play in turn; never play two voices over each other |

Correct separation of a mono signal cannot be promised. No cloud separation. On overlap without reliable separation, say so clearly and offer to repeat or switch to half duplex.

## Measurements

Record a capability matrix for specific iPhone, Android and headset combinations:

- automatic A/B scenarios, barge-in, echo rejection;
- overlap levels of 0%, 25% and 50%;
- latency and errors in each direction;
- independence of outputs;
- load of two engines.

Full-duplex feasibility is decided before the architecture is chosen, not at the end. If it is not confirmed, show the owner the results and agree on an acceptable MVP.

## What we must not promise

- Simultaneous translation in store texts or the guide until tests prove it.
- Separation of overlapping voices from one microphone.
- Routes 4–6 before hardware confirmation.
- Identification of who is speaking.

Related tasks: S1-04, S5-01, S5-02. Devices: D-04 in [decisions](/project/decisions).
