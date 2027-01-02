# Listen to the voices

Here you can compare the voices we chose from. [The choice is made](/dev/research/step-1-status#voices), but the ratings below come from one person, the project owner, and you may prefer something else.

::: warning A computer generated all of this speech
Models made these samples on a Mac on 2027-01-02. No real person said these words, so don't present them as real speech. How pleasant a voice is depends on taste. Native speakers have not checked the Greek and Spanish phrases yet.
:::

## Who is ahead now

| Language | Best rating | Worth knowing |
|---|---|---|
| Russian | Silero, ekaterina: 5 | We turned numbers into words ourselves and took the stress from another project's dictionary. The app will need this too |
| English | Supertonic 3 and Pokka Mini: 4 each | No clear leader |
| Spanish | Supertonic 3 and Pokka Mini (male): 4 each | No clear leader |
| Greek | Supertonic 3, voice 8 (male) and 4 (female) | The owner does not speak Greek, so an [automatic check](/dev/research/voices-and-audio#the-greek-voice) chose them. The owner gave Piper 1 |

The owner listened without knowing the names. Ratings go from 1 (“can't listen to it”) to 5 (“could listen for an hour”). Three of these engines have run on [two phones](/dev/research/phone-test#voices). For size, speed and licenses see [Voices and audio](/dev/research/voices-and-audio).

## Russian

<VoiceSamples lang="ru" />

## English

<VoiceSamples lang="en" />

## Greek

<VoiceSamples lang="el" />

## Spanish

<VoiceSamples lang="es" />

## How the samples were made

Every voice reads the same phrases at the same loudness, saved as mp3. Under each name are the authors and the license: they cover the model and the recordings it was trained on or takes the voice from. Thank you to everyone who opened them.

Script: `benchmarks/voice_bench.py`, list of voices and ratings: `docs/data/voices.json`.
