# 0004. Conversation in turns

**Accepted** · 2027-01-01 · owner decision D-03 · requirements R02, R03, R04

## Context

People want to talk naturally, without pressing a button for every phrase. Real conversations overlap, but one phone microphone records both voices as a single signal. Nobody has yet proven that a phone can separate them reliably.

## Options

| Option | For | Against |
|---|---|---|
| Turn by turn with manual A/B | Direction is always known, can be made reliable | Needs a tap to switch |
| Automatic direction | No taps | Depends on language identification for short phrases |
| Full duplex, both at once | The ideal experience | May be impossible on some devices |

## Decision

1. Reliable turn-by-turn A/B is required for the first public release.
2. Automatic direction ships in the same release if it passes its tests. Manual control always stays available.
3. Overlapping speech is studied in S1, before the architecture is fixed. It does not block the release.
4. If speech overlaps and cannot be separated, the app says so and asks people to repeat.

## Consequences

- The session model keeps independent tracks for each direction from the start, so full duplex can be added without a rewrite.
- Store texts and the user guide never call the mode simultaneous until tests prove it.

## Revisit when

If the S1 experiments show that overlap can be separated on the test devices with acceptable quality.
