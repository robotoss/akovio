# Street and noise

In the street, models get 6–19% of words wrong, and our main one, TinyASR, is weaker than the big models almost everywhere. With the phone far away and people talking around it, TinyASR mishears from a quarter to 40% of words. Text like that can't be relied on.

::: warning What these numbers don't tell you
- This is a Mac. A phone microphone and headphones in the street are `NOT_RUN`.
- People in the street spoke into an interviewer's microphone held close to them. A phone in the hand or on a table will have a harder time.
- One street clip of 2–3 minutes per language. A difference of a few words means nothing.
- The EL, RU and ES street subtitles were read off the picture by an AI assistant. No Greek speaker has checked them (D-28).
:::

## A real street

Easy Languages interviews with passers-by in Athens, Moscow and Barcelona: cars, scooters, people talking over each other. The English clip comes from the [first test](/dev/research/live-speech). Share of wrong, missing and extra words, %.

| Model | EL | RU | ES | EN |
|---|---|---|---|---|
| TinyASR, in pieces | 12.6 | 17.2 | 12.7 | 13.0 |
| TinyASR, streaming | 11.5 | 16.9 | 10.1 | 11.3 |
| Cohere Nano | **11.3** | – | **5.8** | **6.4** |
| GigaAM v4 | – | **9.5** | – | 9.3 |
| Whisper turbo | 19.0 | 12.6 | 7.2 | 9.3 |

- **In Greek, TinyASR is almost level** with Cohere Nano: 6 words apart out of 459.
- **In the other languages the best of the big models makes about half as many errors.** In Russian, for example, TinyASR turned “went on foot” into “went to school”, and GigaAM got it right.
- **Negations.** In Greek, TinyASR and Cohere Nano each lost one of 10, in Russian nobody lost any of 7. In Spanish, TinyASR lost 2 of 11; Cohere Nano lost none but added one of its own.

Clips and thanks are on the [Test speech](/dev/quality/corpus#clips) page. We kept no sound: the models heard it straight from the browser.

## Noise we added ourselves

To change one condition at a time, we took 150 [clean recordings](/dev/research/first-run) per language, mixed in the hum of eight voices and computed a room echo, as if the phone lay three metres away. “Hum” in the table is 10 dB quieter than the speaker. Word errors, %:

| Language and model | Quiet | Hum | 3 metres | 3 metres and hum |
|---|---|---|---|---|
| EL, TinyASR | 10.0 | 16.1 | 15.3 | **41.1** |
| EL, Cohere Nano | 7.9 | 12.4 | 10.3 | 31.1 |
| RU, TinyASR | 6.3 | 13.2 | 10.2 | **40.2** |
| RU, GigaAM v4 | 3.9 | 5.9 | 5.0 | 23.8 |
| RU, GigaAM Multilingual v2 | 3.4 | 4.8 | 4.4 | 16.4 |
| EN, TinyASR | 7.1 | 11.5 | 11.8 | **35.5** |
| EN, Cohere Nano | 4.6 | 6.1 | 5.4 | 11.3 |
| EN, GigaAM v4 | 6.0 | 8.4 | 7.8 | 25.9 |
| EN, GigaAM Multilingual v2 | 4.8 | 7.9 | 6.0 | 13.7 |
| ES, TinyASR | 5.6 | 7.9 | 7.9 | **26.8** |
| ES, Cohere Nano | 2.9 | 3.7 | 3.5 | 8.4 |
| ES, GigaAM Multilingual v2 | 2.8 | 3.3 | 3.2 | 7.4 |

- **A faint hum hardly matters.** At 20 dB below the speech it adds no more than 1 point.
- **A loud hum hurts everyone.** At only 5 dB below the speech TinyASR gets 16–31% of words wrong, Cohere Nano 6–21%, GigaAM v4 13–17%, GigaAM Multilingual v2 4–12%.
- **Numbers and negations go missing along with the words.** At three metres with hum, TinyASR lost 66 numbers of 188 and 26 negations of 121.
- **Cohere Nano and GigaAM Multilingual v2 in English and Spanish** hold up even in the hardest case. In Russian GigaAM Multilingual v2 makes clearly fewer errors than GigaAM v4. It was not tried on the street clips: it arrived later.

This is not a real street: there is no wind, traffic or music, and nobody raises their voice because of the noise.

## What it means for the choice

This is a proposal, not a decision.

1. On strong phones the big models should be the default, not just an option. First we need to know that they have enough speed and memory there: [phone test](/dev/research/phone-test).
2. TinyASR stays for weak phones, and for Greek while the microphone is close to the speaker.
3. When it is noisy and far away, the app should say honestly that it hears badly instead of voicing guesses ([ADR 0002](/dev/adr/0002-hedged-output)).

All counts: [`benchmarks/reports/2027-01-02-noise`](https://github.com/robotoss/akovio/tree/main/benchmarks/reports/2027-01-02-noise). Scripts: [`noise_bench.py`](https://github.com/robotoss/akovio/blob/main/benchmarks/noise_bench.py) and [`live_bench.py`](https://github.com/robotoss/akovio/blob/main/benchmarks/live_bench.py).
