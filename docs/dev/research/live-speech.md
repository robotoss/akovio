# First test on live speech

We played four YouTube clips and let the leading models hear the same playback. Talks on a stage turned out to be easy. On the street, models lose whole short replies when people talk over each other.

::: warning What these numbers don't tell you
- One clip and about three minutes per language. This is a first look, not a ranking.
- Three of the four clips are prepared talks with a stage microphone. Only the English one was recorded in the street, so the languages can't be compared with each other.
- The sound came straight from the browser on a Mac. A phone microphone is `NOT_RUN`. Streets in other languages, a distant speaker and strong noise have a [test of their own](/dev/research/noise).
- The reference is the clip's own subtitles. We know who wrote them only for the Spanish clip, and nobody checked the Greek ones for us (D-28).
:::

## What we ran

- **Clips:** links, time codes and thanks are on the [Test speech](/dev/quality/corpus#clips) page. All four have a subtitle track that YouTube does not mark as automatic.
- **Sound:** each clip was played once in a browser, a small program passed the sound to memory, and all models got the same pieces of 15–25 s. The project keeps no sound, subtitles or recognized text, only counts.
- **Check of the method:** we played 47 s of an ordinary test recording the same way. TinyASR made 11.4% errors both on the captured sound and on the original file.
- Script: [`live_bench.py`](https://github.com/robotoss/akovio/blob/main/benchmarks/live_bench.py).

## Recognition

Share of wrong, missing and extra words, %. Lower is better. All numbers are measured by us.

| Model | EL, talk | RU, talk | ES, talk | EN, street |
|---|---|---|---|---|
| TinyASR | **8.0** | 3.7 | 3.0 | 13.0 |
| TinyASR, streaming | **8.0** | 2.6 | 3.0 | 11.3 |
| Cohere Nano | 11.1 | – | 2.2 | **6.4** |
| GigaAM v4 | – | 1.4 | – | 9.3 |
| Whisper turbo | 12.9 | **1.1** | **1.2** | 9.3 |
| Words in the reference | 388 | 350 | 402 | 408 |

- **Greek: TinyASR came first**, although Cohere Nano won on clean sentences. The gap is 12 words, so a second clip could change it.
- **English street: Cohere Nano is clearly ahead** of every other model.
- **Russian and Spanish talks:** the models differ by a few words. Many of the “errors” are spelling, such as «двенадцать» and 12.
- We left out hesitations such as “erm”, because a translation doesn't need them.

### Lost replies

In the English clip two people sometimes speak at once or answer with one word. Cohere Nano kept almost all of these replies. The others dropped some of them completely, and the “not” inside went with them: TinyASR lost 5 negations of 14, GigaAM and Whisper 3, Cohere Nano 1. The other three clips had 13 negations, and no model lost any.

There were only five numbers in all the clips. None was lost, but that is too few to draw a conclusion.

## Translation of what was heard

Into English, chrF from 0 to 100, higher is better. The clips had English subtitles only for Russian and Spanish.

| Input | RU→EN, Firefox | RU→EN, TinyTranslate | ES→EN, Firefox | ES→EN, TinyTranslate |
|---|---|---|---|---|
| Correct subtitles | 57.4 | 58.1 | 71.7 | 67.9 |
| Heard by TinyASR | 55.7 | 56.6 | 70.8 | 67.8 |
| Heard by TinyASR, streaming | 55.7 | 56.7 | 71.3 | 67.3 |
| Heard by GigaAM | 55.7 | 57.1 | – | – |
| Heard by Cohere Nano | – | – | 70.9 | 68.3 |
| Heard by Whisper turbo | 55.8 | 56.4 | 71.8 | 68.4 |

On these talks the choice of recognition model hardly changes the translation: the difference is at most 1.1 points. Translation of the street clip and from Greek is `NOT_RUN`, because there was nothing to compare with.

## What it means for the choice

This is a suggestion, not a decision.

1. TinyASR with Firefox stays a good small chain. In Greek it did not get worse on live speech.
2. Cohere Nano is worth its size where people interrupt each other. Check it on phones.
3. Street clips in Greek, Russian and Spanish are done: [Street and noise](/dev/research/noise). Clips with many numbers are still missing.

Raw counts are in [`benchmarks/reports/2027-01-02-live-speech`](https://github.com/robotoss/akovio/tree/main/benchmarks/reports/2027-01-02-live-speech). Clean speech is on the page [First results on a Mac](/dev/research/first-run).
