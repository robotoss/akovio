---
name: docs-writing
description: Write or change a page on the Akovio documentation site (docs/, VitePress, EN and RU). Use for any edit under docs/ - audience sections, EN/RU parity, diagrams, tables, callouts, status wording and the final check.
---

# Writing Akovio docs

## Where a page lives

| Reader | Folder | Language level |
|---|---|---|
| Person who uses the app: what is it, how does it work, can I trust it | `docs/guide/` | Everyday words. No ASR, MT, TTS, KMP, step, ADR or requirement IDs |
| Developer: how is it built, what is used and why, how do I join in | `docs/dev/` | Technical, precise, links to ADRs and requirement IDs |
| Owner and anyone following progress: why, what is decided, what is needed from me | `docs/project/` | Plain words. Tables come from `docs/data/*.json` |

English lives at `docs/<path>.md`, Russian at `docs/ru/<path>.md`. Both change together. Russian is written as natural Russian, not word for word. New pages are added once in `docs/.vitepress/config.mts`.

## Rules

1. Start with a one- or two-sentence answer to "what is this page for". Then the most useful thing first.
2. One `#` title per page, then `##` and `###` without skipping levels. Headings say what the section contains.
3. Short paragraphs. Use a table for comparing things by the same attributes, a numbered list only for ordered steps, prose for reasoning.
4. Say what is known and how: **measured**, **upstream claim**, **estimate**, **untested**. Never turn a target or a claim into a fact. Never invent results, versions, links or dates.
5. Do not repeat data that lives in `docs/data/`. Use `<ProjectTable of="sprints|tasks|metrics|decisions|questions|risks|requirements" />` or link to the page that does.
6. Owner decisions in `docs/data/decisions.json` and accepted ADRs win over older text.
7. The line above every title says who the page is for and how far to trust it. It comes from the folder, see `PageKind.vue`. `<Planned />` stays only on the first user page until the app ships.
8. The first page of each section answers what, why and what next in a minute, with one picture: `<PhraseJourney />`, `<SystemMap />`, `<StepsLine />`. Detail goes to child pages, which the menu shows only when opened.
9. Explain an abbreviation or an ID at first use or link to `/dev/glossary`.

## Plain language

The owner rejected the first Russian texts as machine-like. Write each language from the meaning, never from the other language's sentence.

- Read the sentence aloud. If a person would not say it to a friend or colleague, rewrite it.
- Say who does what, with a verb: «приложение ждёт конца фразы», not «осуществляется ожидание завершения фразы».
- Do not open every page with «Здесь описано…» or "This page explains…". Open with the answer itself.
- Headings are normal phrases, not translated labels: «Сколько места нужно», not «Бюджет размера».
- No chains of nouns in the genitive, no rows of clipped fragments instead of sentences, no English word where Russian has an ordinary one. Terms developers really use stay: API, CI, commit, pull request, Kotlin names.
- English follows the same rules: short, idiomatic, active, contractions are fine in the guide.
- Rewriting changes the wording only. Facts, numbers, links, statuses, hedges such as "not measured" and explicit anchors `{#…}` stay.

Names used everywhere, in the app, menus and docs:

| English | Russian | Not |
|---|---|---|
| Live translation (mode) | Живой перевод | Слушать вживую, прослушивание вживую |
| Conversation (mode) | Разговор вдвоём | Двусторонняя речь |
| Shared screen (two people, one phone) | Экран на двоих | Лицом к лицу |
| taking turns | по очереди | поочерёдный режим |
| draft / final text | черновой / окончательный текст | подтверждённый текст |
| Skip to live (button) | Пропустить отставание | Перейти к текущему моменту |
| ready to work offline | готово к работе без интернета | готовность без интернета |
| language pack | языковой пакет | пакет модели (only in developer docs) |
| hedge | оговорка | хедж |
| the voice / the translation | голос / перевод | голос перевода |
| checkpoint (gate) | контрольная точка | гейт, ворота |
| short experiment (spike) | короткий эксперимент | спайк |
| size limit | лимит размера | бюджет размера |

## Formatting

- Callouts: `::: tip`, `::: info`, `::: warning`, `::: danger`, with a specific title (`::: warning Numbers can be wrong`). At most two or three per page, only for what a skimming reader must not miss.
- Blockquote `>` only for real quotations or an example of spoken output. Bold for the key term in a paragraph, not whole sentences. Backticks for code, paths and identifiers.
- Code fences always name a language (`kotlin`, `json`, `bash`, `text`).
- Table cells stay short: a phrase, not a paragraph. Five columns at most.
- Links inside the site are absolute and language-specific: `/dev/adr/` in English, `/ru/dev/adr/` in Russian. No `.md`, no trailing file name for index pages.
- Vue parses Markdown: outside code, never write raw `<something>` or double curly braces.

## Diagrams

Use a diagram only when order, branching, ownership or state is hard to follow in text. No diagram that restates a list. Text after the fence name is the caption and is required:

````markdown
```mermaid How speech becomes translated audio
flowchart LR
  Mic[Microphone]:::native --> Asr[Speech recognition]:::model --> Guard{Sure enough?}:::guard
```
````

- Node classes, always with the same meaning: `native` (platform code), `shared` (KMP core), `model` (ML engine), `guard` (check or decision), `stop` (refusal or error). Do not define colours yourself; the legend under the diagram appears automatically.
- Up to about 12 nodes. Prefer `flowchart TB` for more than five steps in a row, since the column is about 700 px wide. For longer chains, stack two or three `subgraph` rows with `direction LR` and link the subgraphs. Use a diamond only for very short questions: long text makes it huge.
- Quote labels that contain brackets, colons or slashes: `A["PCM / 16 kHz"]`. Translate labels and caption on the Russian page.
- `sequenceDiagram` for messages between parts, `stateDiagram-v2` for states.

## Before finishing

After a change of structure or of a first page, give it to a `skeptic` who has not seen the docs and reads as a user, a developer or the owner. If they cannot say what this is, who it is for and what to do next, rewrite it.

Run `npm run build` in `docs/`: it checks EN/RU parity, project data and dead links. Then open changed pages with diagrams in the browser, in dark and light themes: a diagram that fails to render shows its error on the page.
