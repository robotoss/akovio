# 0007. Translate clause by clause, remember the context

**Accepted** · 2027-01-01 · owner decisions D-11, D-12 and D-16 · requirements R01, R19, R21

## Context

Waiting for a full sentence is the largest delay we can avoid. Meta's on-device cascade cut the average lag from 4.39 to 2.74 s by not waiting, at a cost of 1.3–1.7 BLEU ([Reducing delay](/dev/research/latency)). But a clause translated alone loses what was said before. The owner wants a lag of 2–3 seconds, context of a few sentences, and mistakes that stay in one fragment.

## What research says about context

| Finding | Source |
|---|---|
| Two previous sentences gave the best result; more did not help | [Zhang et al., 2021](https://aclanthology.org/2021.acl-long.200), English → German |
| In conversations the best size was 2–3 previous utterances, counting both speakers | [Hussein et al., 2023](https://arxiv.org/abs/2309.15686) |
| About 20 words of history was the best balance of quality and lag in streaming | [StreamAtt, 2024](https://arxiv.org/abs/2406.06097) |
| Context improved pronouns and homophones, and reduced delay and flicker | Zhang et al., 2021 |
| Unrelated context made the result worse, by up to 0.7 BLEU | Hussein et al., 2023 |

None of these tests used Greek or a phone.

## Decision

- **Voice** speaks each finished clause. Target: median lag 2–3 s, p95 up to 5 s.
- **Memory** holds the last 2–3 phrases, about 20–40 words, in the source and in translation. It resets when a new session starts or the language or direction changes.
- **Mistakes stay local.** One bad fragment never forces a retranslation of everything already spoken. A doubtful fragment is not used as trusted context for the next one.
- **Correction aloud** happens only for numbers and negations: “correction: not five, four”. Everything else is corrected on screen.
- **Sync** is a separate switch for fast speakers. On: the voice speeds up, at most to 1.25x. Off: normal tempo, and the screen shows the lag. Content is never dropped in either mode. Keeping it off by default is our proposal.

## Consequences

- TinyTranslate accepts no context today. S1 compares three ways to add it: joining the previous phrase to the input, fine-tuning, and another engine. The first [has been tested](/dev/research/earlier-phrases): it helps, and we suggest one earlier phrase.
- If context gives no gain for our languages in S1, it is used only for checks, not for translation.
- Every spoken clause keeps its ID, so a correction can point to it.

## Revisit when

If S1 shows that speaking by clause causes extra wrong numbers or lost negations, or that the median lag stays above 3 s.
