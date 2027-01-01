# Agents and skills

A skill is a short written procedure. An agent is a role with its own context, tools and model. Together they keep the work consistent no matter who does it. They are used only for development and are not part of the app.

## Who does what

Hard thinking goes to a strong model, routine work to a lighter one. The main agent keeps the plan, hands out tasks and checks the results.

| Agent | Model | Work |
|---|---|---|
| `architect` | opus | ADRs, boundaries, session and streaming design |
| `skeptic` | opus | Independent review; has no tools for editing files |
| `researcher` | sonnet | Sources, comparisons, licenses |
| `docs-writer` | sonnet | Pages and translations from settled facts |

Agents for iOS, Android and the shared core will be added in S3, when there is code for them.

## Project skills

| Skill | When | Result |
|---|---|---|
| `grill-owner` | At the start of every step, before an irreversible choice, at a checkpoint | Recorded decisions and questions |
| `research-evidence` | Choosing models, libraries, checking rules | Dated comparison with sources |
| `task-lifecycle` | Starting or closing a task | Mini-spec, evidence, status |
| `skeptical-review` | After review of M and L tasks, before a checkpoint | Findings and a verdict |
| `targeted-testing` | Planning and judging tests | Test set, mutation report |
| `speech-quality` | Recognition, translation, voice, session | Meaning and delay compared with the baseline |
| `native-adaptive-ui` | Any screen | Checked states and screenshots |
| `privacy-release` | Permissions, network, storage, release | Checklist with statuses |
| `docs-writing` | Any page in `docs/` | Page in both languages, green build |
| `status-report` | End of step, a question about progress | Report and correct statuses |

The files are in `.agents/skills/`. `.claude/skills` is a symlink, so every coding agent reads the same source. Saying “the skill was followed” is not enough: the result from the table must exist.

## Registry of external skills

We looked at [Matt Pocock Skills](https://github.com/mattpocock/skills) ([engineering set](https://github.com/mattpocock/skills/blob/main/skills/engineering/README.md), [releases](https://github.com/mattpocock/skills/releases)) on 2027-01-01: MIT license, commit `558baad362af1352fb24c7998d758ba15ed8d581`. Nothing from it is installed, copied or executed. The project skills are written from scratch for Akovio; `grill-owner` borrows the idea of asking in rounds where only settled questions come next.

| External skill | What we use instead |
|---|---|
| `grilling`, `grill-me`, `grill-with-docs` | `grill-owner` |
| `tdd` | `targeted-testing` |
| `codebase-design`, `improve-codebase-architecture` | `architect` |
| `to-tickets`, `implement`, `retro` | `task-lifecycle` |
| `code-review` | `/code-review`, `skeptical-review` |
| `diagnosing-bugs` | Nothing yet, reconsider when there is code |

**Before installing any external skill.** Read every file at a fixed commit, check its license and scripts, and record the source, commit, license, changes, security review and date here. Never give private audio, secrets or real conversations to an external agent.
