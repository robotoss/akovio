# Do earlier phrases help translation?

A phrase translated on its own loses what was said before. Russian needs to know that “It is on the table” is about a book to pick the right “it”. On 2027-01-02 we checked whether giving the translator 1–3 earlier phrases makes it better.

**Result:** they help when the meaning depends on the earlier phrase. On ordinary speech the average score hardly changes, and we saw no clear harm. We suggest one earlier phrase: a second adds little and takes more time.

::: warning What these numbers are
Runs on a Mac. We made up the short examples ourselves, and native speakers of Greek and Spanish have not checked them. In the read-aloud recordings neighbouring sentences are unrelated, so connected conversation and phones are `NOT_RUN`.
:::

## How we pass the earlier phrase

Neither Firefox nor TinyTranslate accepts context. So we glue the text together: earlier phrase, mark, new phrase. From the translation we keep only what follows the mark. If the mark is lost, we translate the phrase on its own. That happens in 1–3% of cases with Firefox and 2–5% with TinyTranslate.

The mark `[1]` worked best for Firefox and `<e0>` for TinyTranslate. Full stops in the earlier phrase become commas, otherwise Firefox translates every sentence separately.

## Short examples

60 phrases, each with two different earlier phrases and two different right translations, 120 answers in all. Without the earlier phrase no more than half can be right. Each step was checked separately, from English and into English.

| Earlier phrases it remembers | Firefox | TinyTranslate |
|---|---|---|
| None | 56 of 120 | 53 of 120 |
| **One** | **97** | **101** |
| Two | 99 | 103 |
| Three | 87 | 104 |

If the key word came not in the last phrase but in the one before it, one phrase doesn't help (53 and 51 of 120), and two do (94 and 99).

## Ordinary speech

Pieces of speech up to 6 seconds as TinyASR heard them, 220 sentences per language. The table shows how many points the chrF score changed when the translator sees one earlier phrase. “Foreign” is a phrase from another recording: it shows what the gluing alone does, without meaning.

| Direction | Firefox: own | Firefox: foreign | TinyTranslate: own | TinyTranslate: foreign |
|---|---|---|---|---|
| EL→RU | +0.8 | +0.6 | +1.8 | 0.0 |
| RU→EL | +0.3 | 0.0 | +0.3 | −0.4 |
| EN→RU | +1.6 | +0.9 | +0.1 | −0.3 |
| EN→EL | 0.0 | +0.1 | +0.2 | −0.5 |
| ES→EN | +0.2 | −0.2 | +0.5 | −0.2 |
| RU→EN | +0.4 | +0.4 | +1.2 | +0.1 |

- **TinyTranslate really uses the earlier phrase.** In five directions of six its own phrase beats a foreign one, and that is not chance. But a foreign phrase can do slight harm, up to 0.5 points, so memory is unwanted when the topic changes.
- **Firefox gains less.** Its own phrase clearly beats a foreign one only for ES→EN and, on the edge of chance, EN→RU. The rest comes from the gluing itself.
- **Numbers don't suffer.** With one own phrase at most one more is lost, out of about 50 per direction. This run cannot check each “not” separately, so we only compared the total count of negations: it stayed close to the human translation.
- **Sometimes the start of a phrase disappears.** The translation became much shorter in 3 cases of 1087 with Firefox and in 5 with TinyTranslate. The product needs a length check.
- **It takes longer:** Firefox on a Mac needs 12–14 ms per phrase without memory, 22–29 ms with one earlier phrase and 32–40 ms with two (with English on one side; into Greek it is twice as fast). On the Xiaomi it took 56–143 ms without memory, so we expect about twice that with one phrase. This is an **estimate**.

## What we suggest

1. Remember **one** earlier phrase. Try a second only if live conversation shows it is missing.
2. Firefox stays for now: it still translates into Greek better. But TinyTranslate understands the link between phrases better, so we will compare both when we run whole sets.
3. Clear the memory when the language or the speaker changes, or after a long pause.
4. Check connected conversation: the earlier phrase should help there more often than in our recordings.

Script: `benchmarks/context_bench.py`, examples: `benchmarks/fixtures/context-pairs.json`.
