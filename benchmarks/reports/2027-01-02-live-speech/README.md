# Live speech on a Mac, 2027-01-02

Four YouTube clips, one playback each, heard by all models. Explained in `docs/dev/research/live-speech.md`; clips and thanks in `docs/dev/quality/corpus.md`.

Stretch: from 0:56 to about 3:55 of each clip. Reference: the clip's own subtitle track, not marked as automatic. Sound went through `benchmarks/tap.swift` into memory and was discarded together with the subtitles and the recognized text.

Known limits:

- One clip per language; three of four are prepared talks.
- Words heard before and after the referenced stretch are cut off by alignment.
- English hesitations (er, erm, um, uh) are left out on both sides.
- chrF is one score for the whole stretch; boundaries of the English subtitles differ slightly.

| lang | clip | model | seconds | words | WER % | numbers lost | negations lost | negations added |
|---|---|---|---|---|---|---|---|---|
| el | el | tinyasr-live | 192.0 | 388 | 8.0 | 0/1 | 0/4 | 0 |
| el | el | tinyasr | 192.0 | 388 | 8.0 | 0/1 | 0/4 | 0 |
| el | el | cohere-nano | 192.0 | 388 | 11.1 | 0/1 | 0/4 | 0 |
| el | el | whisper-turbo-q5 | 192.0 | 388 | 12.9 | 0/1 | 0/4 | 0 |
| en | en | cohere-nano | 192.0 | 408 | 6.4 | 0/1 | 1/14 | 0 |
| en | en | gigaam-v4 | 192.0 | 408 | 9.3 | 0/1 | 3/14 | 0 |
| en | en | whisper-turbo-q5 | 192.0 | 408 | 9.3 | 0/1 | 3/14 | 0 |
| en | en | tinyasr-live | 192.0 | 408 | 11.3 | 0/1 | 5/14 | 0 |
| en | en | tinyasr | 192.0 | 408 | 13.0 | 0/1 | 5/14 | 0 |
| es | es | whisper-turbo-q5 | 192.0 | 402 | 1.2 | 0/3 | 0/3 | 0 |
| es | es | cohere-nano | 192.0 | 402 | 2.2 | 0/3 | 0/3 | 0 |
| es | es | tinyasr-live | 192.0 | 402 | 3.0 | 0/3 | 0/3 | 0 |
| es | es | tinyasr | 192.0 | 402 | 3.0 | 0/3 | 0/3 | 0 |
| ru | ru | whisper-turbo-q5 | 192.0 | 350 | 1.1 | 0/0 | 0/6 | 0 |
| ru | ru | gigaam-v4 | 192.0 | 350 | 1.4 | 0/0 | 0/6 | 0 |
| ru | ru | tinyasr-live | 192.0 | 350 | 2.6 | 0/0 | 0/6 | 0 |
| ru | ru | tinyasr | 192.0 | 350 | 3.7 | 0/0 | 0/6 | 0 |

| clip | translator | input | chrF |
|---|---|---|---|
| es | firefox | subtitles | 71.7 |
| es | firefox | cohere-nano | 70.9 |
| es | firefox | tinyasr-live | 71.3 |
| es | firefox | tinyasr | 70.8 |
| es | firefox | whisper-turbo-q5 | 71.8 |
| es | tinytranslate | subtitles | 67.9 |
| es | tinytranslate | cohere-nano | 68.3 |
| es | tinytranslate | tinyasr-live | 67.3 |
| es | tinytranslate | tinyasr | 67.8 |
| es | tinytranslate | whisper-turbo-q5 | 68.4 |
| ru | firefox | subtitles | 57.4 |
| ru | firefox | gigaam-v4 | 55.7 |
| ru | firefox | tinyasr-live | 55.7 |
| ru | firefox | tinyasr | 55.7 |
| ru | firefox | whisper-turbo-q5 | 55.8 |
| ru | tinytranslate | subtitles | 58.1 |
| ru | tinytranslate | gigaam-v4 | 57.1 |
| ru | tinytranslate | tinyasr-live | 56.7 |
| ru | tinytranslate | tinyasr | 56.6 |
| ru | tinytranslate | whisper-turbo-q5 | 56.4 |
