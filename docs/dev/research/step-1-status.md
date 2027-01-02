# What we picked and what is left

Step 1 as of 2027-01-02. Recognition, translation and the way to cut speech have a preliminary pick, and so do the Russian and Greek voices. Still to do: try voices on phones, test difficult sound and run everything together.

::: info These picks are preliminary
This is what we carry forward, not the final decision. The owner makes that at the end of the step, after the sets have run for 60 minutes.
:::

## What we picked so far

| Part | Pick | Why | Still unknown |
|---|---|---|---|
| Recognition | TinyASR, in finished pieces | The only one with a small lag on an [old Xiaomi](/dev/research/phone-test) too | Noise, a far microphone |
| Recognition on strong phones | Optional: Cohere Nano (EL, ES, EN), GigaAM (RU) | [More accurate on clean speech](/dev/research/first-run), but the packs are bigger | How much memory is left for the other parts |
| Translation | Firefox through English | Clearly better than TinyTranslate into Greek, and faster on phones | Connected live conversation |
| Memory of earlier phrases | One earlier phrase | [Helps when the meaning depends on it](/dev/research/earlier-phrases), almost no harm | Connected conversation, speed on a phone |
| Cutting speech | At a pause; after 6 s without one, by the finished part of the phrase | [Hardly hurts recognition](/dev/research/short-pieces) | Live conversation, 4 or 6 seconds |
| AI that corrects mistakes | Not used | [More often does harm](/dev/adr/0009-no-ai-repair) | Whether methods without AI help |

### Voices

The owner's ratings, given without knowing the names, except for Greek. [Listen to all the voices](/dev/research/listen).

| Language | Ahead | What stops us from choosing |
|---|---|---|
| Russian | Silero ekaterina, 5 of 5 | Our own code has to prepare numbers and stress |
| English | Supertonic 3 and Pokka Mini, 4 each | A tie; speed on a phone will decide |
| Spanish | Supertonic 3 and Pokka Mini (male), 4 each | A tie; speed on a phone will decide |
| Greek | Supertonic 3: voice 8 (male) or 4 (female) | Chosen by an [automatic check](/dev/research/voices-and-audio#the-greek-voice). Slow, and no native speaker has listened |

## What is left in step 1

| # | To do | Needed from the owner | Task |
|---|---|---|---|
| 1 | Run the best voices on the iPhone and the Xiaomi: speed, memory, time to first sound | Phones and a cable | S1-03, S1-10 |
| 2 | Check noise, a far microphone and street talk in Greek, Russian and Spanish | – | S1-02 |
| 3 | Reduce errors without AI: second pass, voting among variants | – | S1-09 |
| 4 | Check sound in headphones while the microphone works | Phones and headphones | S1-04 |
| 5 | Check that folding the phone does not break a session | Galaxy Z Fold5 | S1-05 |
| 6 | Check store delivery, the database, Kotlin with Swift, and mutation testing | Possibly store access | S1-06 |
| 7 | Compare the closest existing apps | Approval to install them | S1-08 |
| 8 | Run 2–3 whole sets: first on a Mac, then the best two on phones for 60 minutes without a charger | Agree on limits, listen to the result | S1-07 |

The other candidates have not run on phones yet (S1-10). We return to them if the current pick does not work out or the owner wants to try them all.

## When the step is done

Recognition, translation and voices are measured, and the best set is chosen. Or we say plainly that none is good enough. Until then we write no app code.

The main risk is delay. The goal is a lag of 2–3 seconds, and by our estimate recognition alone now takes almost that long, without translation and voice.
