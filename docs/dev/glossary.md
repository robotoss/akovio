# Terms and numbers

Terms used in the developer and project sections. The user guide avoids them.

| Term | Meaning |
|---|---|
| **ASR** | Automatic speech recognition: speech into text |
| **MT** | Machine translation: text into text in another language |
| **TTS** | Text to speech: text into voice |
| **LID** | Language identification: which language is being spoken |
| **VAD** | Voice activity detection: speech or silence |
| **Hypothesis** | Draft text: recognized, but may still change |
| **Commit** | The moment a fragment's text becomes final and may be spoken |
| **Hedge** | A word such as “roughly” that tells the listener the app is unsure |
| **Code-switching** | Several languages inside one conversation or phrase |
| **Pivot** | Translation through a third language, usually English |
| **Full duplex** | Both people speak and hear a translation at the same time |
| **Barge-in** | New speech interrupts the voice that is playing |
| **AEC** | Echo cancellation: the phone ignores its own voice |
| **RTF** | Real-time factor: processing time divided by audio length. Below 1 keeps up |
| **WER / CER** | Share of wrong words / characters in recognition |
| **KMP** | Kotlin Multiplatform: one Kotlin code base for iOS and Android logic |
| **UDF** | One-way state changes: intent, state, interface |
| **ADR** | A record of one important architecture decision |
| **Gate** | A checkpoint: a check that must pass before work continues |
| **Spike** | A short experiment that answers one question |
| **Mutation testing** | Breaking the code on purpose to see whether tests notice |
| **Model pack** | Downloadable files for one language or voice. Users see it as a “language pack” |
| **NOT RUN** | The check has not been performed, so the result is unknown |

## What the numbers mean {#ids}

| Number | What it is | Where to look |
|---|---|---|
| S0…S10, S1-02 | A project step, and a task inside a step | [Roadmap](/project/roadmap), [tasks](/project/backlog) |
| R08 | A product requirement | [Requirements](/project/backlog) |
| D-05 | A decision by the owner | [Decisions](/project/decisions) |
| Q-05 | A question without an answer yet | [Questions](/project/decisions#open-questions) |
| RK-09 | A risk | [Risks](/project/roadmap#risks) |
| ADR 0007 | A record of an architecture decision | [ADRs](/dev/adr/) |
| P0, P1, P2 | Importance: P0 means no product without it, P2 can wait | |
