# Street and noise on a Mac, 2027-01-02

Explained in `docs/dev/research/noise.md`; clips and thanks in `docs/dev/quality/corpus.md`.

## Street clips

Three Easy Languages interviews, one playback each, heard by all models. Sound went through `benchmarks/tap.swift` into memory and was discarded together with the subtitles and the recognized text. The reference is the subtitles in the picture, read from the frames by an AI assistant; readings such as "(40)" next to the spelled number were kept once, hesitations are left out on both sides in every language. In the earlier report (2027-01-02-live-speech) only English hesitations were left out.

| lang | clip | model | seconds | words | WER % | numbers lost | negations lost | negations added |
|---|---|---|---|---|---|---|---|---|
| el | el-street | cohere-nano | 174.0 | 459 | 11.3 | 0/6 | 1/10 | 0 |
| el | el-street | tinyasr-live | 174.0 | 459 | 11.5 | 0/6 | 1/10 | 0 |
| el | el-street | tinyasr | 174.0 | 459 | 12.6 | 1/6 | 1/10 | 0 |
| el | el-street | whisper-turbo-q5 | 174.0 | 459 | 19.0 | 1/6 | 1/10 | 0 |
| es | es-street | cohere-nano | 147.9 | 377 | 5.8 | 0/0 | 0/11 | 1 |
| es | es-street | whisper-turbo-q5 | 147.9 | 377 | 7.2 | 0/0 | 1/11 | 0 |
| es | es-street | tinyasr-live | 147.9 | 377 | 10.1 | 0/0 | 2/11 | 0 |
| es | es-street | tinyasr | 147.9 | 377 | 12.7 | 0/0 | 2/11 | 0 |
| ru | ru-street | gigaam-v4 | 144.0 | 349 | 9.5 | 0/2 | 0/7 | 0 |
| ru | ru-street | whisper-turbo-q5 | 144.0 | 349 | 12.6 | 0/2 | 0/7 | 0 |
| ru | ru-street | tinyasr-live | 144.0 | 349 | 16.9 | 0/2 | 0/7 | 0 |
| ru | ru-street | tinyasr | 144.0 | 349 | 17.2 | 0/2 | 0/7 | 0 |

## Added noise

`benchmarks/noise_bench.py`, the first 150 shared FLEURS test sentences per language. Every model hears the same noise. `babble20`, `babble10`, `babble5`: eight voices 20, 10 or 5 dB below the speaker. `far`: 3 m away, echo of 0.5 s.

misheard words, % / numbers lost / negations lost / empty answers
| lang | model | clean | babble20 | babble10 | babble5 | far | far+babble10 |
|---|---|---|---|---|---|---|---|
| el | cohere-nano | 7.9 / 4 of 49 / 0 of 31 / 1 | 8.3 / 4 of 49 / 0 of 31 / 0 | 12.4 / 4 of 49 / 1 of 31 / 0 | 21.0 / 6 of 49 / 3 of 31 / 1 | 10.3 / 4 of 49 / 0 of 31 / 1 | 31.1 / 10 of 49 / 4 of 31 / 1 |
| el | tinyasr | 10.0 / 6 of 49 / 0 of 31 / 0 | 10.3 / 6 of 49 / 0 of 31 / 0 | 16.1 / 6 of 49 / 3 of 31 / 3 | 31.3 / 13 of 49 / 7 of 31 / 10 | 15.3 / 7 of 49 / 3 of 31 / 0 | 41.1 / 16 of 49 / 10 of 31 / 11 |
| en | cohere-nano | 4.6 / 2 of 48 / 0 of 24 / 0 | 4.8 / 1 of 48 / 0 of 24 / 0 | 6.1 / 3 of 48 / 0 of 24 / 0 | 9.9 / 4 of 48 / 0 of 24 / 0 | 5.4 / 1 of 48 / 0 of 24 / 0 | 11.3 / 3 of 48 / 1 of 24 / 0 |
| en | gigaam-v4 | 6.0 / 0 of 48 / 0 of 24 / 0 | 6.3 / 0 of 48 / 0 of 24 / 0 | 8.4 / 0 of 48 / 0 of 24 / 0 | 17.3 / 8 of 48 / 2 of 24 / 1 | 7.8 / 1 of 48 / 0 of 24 / 0 | 25.9 / 11 of 48 / 4 of 24 / 10 |
| en | tinyasr | 7.1 / 2 of 48 / 0 of 24 / 0 | 7.6 / 2 of 48 / 0 of 24 / 0 | 11.5 / 4 of 48 / 0 of 24 / 0 | 25.6 / 7 of 48 / 1 of 24 / 0 | 11.8 / 1 of 48 / 0 of 24 / 0 | 35.5 / 13 of 48 / 3 of 24 / 2 |
| es | cohere-nano | 2.9 / 2 of 45 / 1 of 34 / 0 | 3.0 / 2 of 45 / 1 of 34 / 0 | 3.7 / 2 of 45 / 2 of 34 / 0 | 6.2 / 4 of 45 / 2 of 34 / 0 | 3.5 / 2 of 45 / 0 of 34 / 0 | 8.4 / 3 of 45 / 0 of 34 / 0 |
| es | tinyasr | 5.6 / 7 of 45 / 2 of 34 / 0 | 5.9 / 9 of 45 / 2 of 34 / 0 | 7.9 / 6 of 45 / 2 of 34 / 0 | 15.6 / 12 of 45 / 3 of 34 / 0 | 7.9 / 9 of 45 / 2 of 34 / 0 | 26.8 / 18 of 45 / 3 of 34 / 1 |
| ru | gigaam-v4 | 3.9 / 2 of 46 / 0 of 32 / 0 | 4.4 / 2 of 46 / 0 of 32 / 0 | 5.9 / 1 of 46 / 0 of 32 / 0 | 12.9 / 10 of 46 / 1 of 32 / 0 | 5.0 / 2 of 46 / 0 of 32 / 0 | 23.8 / 10 of 46 / 6 of 32 / 5 |
| ru | tinyasr | 6.3 / 3 of 46 / 0 of 32 / 0 | 7.2 / 2 of 46 / 0 of 32 / 0 | 13.2 / 2 of 46 / 2 of 32 / 0 | 28.1 / 11 of 46 / 5 of 32 / 0 | 10.2 / 1 of 46 / 0 of 32 / 0 | 40.2 / 19 of 46 / 10 of 32 / 2 |
