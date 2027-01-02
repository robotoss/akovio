# How to join in

There is no app code yet, but you can already help. First, what you can do today; then, how a change gets accepted.

## What you can do today

| How to help | Where to start |
|---|---|
| Check a fact or a number | Open any [research](/dev/research/) page: the source is next to the claim |
| Improve the text or translation of this site | Edit the English and Russian pages together |
| Check Greek, especially Cypriot Greek | Write in the [issues](https://github.com/robotoss/akovio/issues); we really need a native speaker (Q-05) |
| Work with models | Step 1 is done: [what we picked and what is weak](/dev/research/step-1-status) |

There are no free tasks until step 2 starts. Then they will be in the [list](/project/backlog): the status is "To do", and everything under "Waits for" is done. Before taking one, say so in an issue so that two people don't do the same work.

## What you can run

Only this site so far. You need Node.js 22 or newer:

```bash
cd docs && npm ci && npm run dev
```

Run `npm run build` before a pull request. It finds dead links, pages without a translation and errors in the project data. The rules for branches and commits are in `CONTRIBUTING.md`.

## Where things are

| Folder | Contents | Now |
|---|---|---|
| `docs/` | This site and the project data | Exists |
| `app/` | App code: shared core, iOS, Android | Only a README so far, code comes in step 3 |
| `models/` | Model descriptions, licences, checksums; never the models | Only a README so far |
| `benchmarks/` | Measurement bench and test recordings | Only a README so far |
| `tools/` | Checking scripts | Exists |
| `.agents/`, `.claude/` | Instructions for AI agents, not part of the app | Exists |

## The path of every change

The bigger the risk, the more checks are mandatory.

```mermaid Path of a task from backlog to done
flowchart TB
  B[Backlog] --> R[Ready: facts, mini-spec, acceptance]:::shared
  R --> P[In progress: test, code, self-check]:::shared
  P --> C[Code review, then skeptic]:::guard
  C --> V[CI, mutation, manual check]:::guard
  V --> D[Done: evidence and docs updated]:::shared
  C -->|findings| P
  V -->|failure| P
  R -->|something is missing| X[Blocked]:::stop
  X --> R
```

## How deep to go

| Size | Example | Required |
|---|---|---|
| XS | Text, style | Source check, docs build, diff review |
| S | One isolated behaviour | Mini-spec, test first, targeted mutation, code review |
| M | Several modules or a feature | Everything in S plus ADR impact, contract and integration tests, both platforms, skeptic |
| L | Audio, encryption, licenses, critical meaning, release | Everything in M plus a short experiment, a device check and an explicit decision; split into smaller tasks |

## Steps

| Step | What to do | Result |
|---|---|---|
| 1. Intake | Read the rules, requirements and ADRs; check dependencies and git status | Base commit, known blockers |
| 2. Research | Fresh primary sources, similar code, license, security and speed impact | Short dated note, unknowns named |
| 3. Mini-spec | Scope and non-goals, behaviour, errors, acceptance, test and rollback plan | Task is ready |
| 4. Test design | One invariant and one test that fails for the right reason, or a way to measure | Evidence of the failure |
| 5. Implementation | The smallest vertical change, nothing unrelated, no hidden dependency or network | Readable diff |
| 6. Self-check | Build, lint, affected tests, licenses, secrets | Commands and real output |
| 7. Code review | A different context checks correctness, races, errors, tests, readability | Findings fixed and rechecked |
| 8. Skeptical review | An independent role tries to disprove the claims | PASS, BLOCK or CONDITIONAL |
| 9. CI and mutation | Required checks and mutants in changed code | Report, survivors explained |
| 10. Manual check | Simulator for layout, real devices for audio, folding, energy | Device, OS, result or NOT RUN |
| 11. Acceptance | Compare evidence with the criteria, update docs and statuses | Merged change, rollback known |
| 12. Follow-up | Note new risks and debt without widening the task | New task or none |

Test-first suits deterministic logic. Model quality, timing, native audio and visual work need replay, experiments and manual evidence instead; do not fake a red test for them.

## Check statuses

Each mandatory check ends as `PASS`, `FAIL`, `NOT_APPLICABLE` with a reason, `NOT_RUN` or `BLOCKED`. `NOT_RUN` never counts as a pass. A task with a failed check or a critical `NOT_RUN` cannot be done.

## Rules that protect the work

- Do not change a test's expectation to make CI green. If acceptance changes, agree on it first.
- A wrong merged change is reverted or corrected with a small follow-up. Database migrations need their own forward fix, so people do not lose data.
- No force push, no deletion of others' branches, no `reset --hard` over the owner's changes.
- Commit and push only when the owner asks. Messages follow [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/): `docs(models): add sources for Greek voices`. The rules are in `CONTRIBUTING.md`, and CI checks them.
- Two people or agents do not edit the same core module at once without agreeing first.

## Step rhythm

A step starts with a measurable goal, explicit non-goals and the devices it needs. It ends with a demo: what works, how to repeat it, findings of the skeptic, measurements before and after, known gaps and one to three process improvements. If new evidence breaks the plan, a new ADR replaces the old one and the affected tasks go back to an earlier checkpoint. Old measurements are never deleted.

## Review and templates {#review}

Two different reviews protect a change. The code review asks “is this right?”. The skeptical review asks “how could this be wrong?”.

### Skeptical review

The skeptic gets the task, requirements, diff, test commands and raw reports, and forms an opinion before reading the author's summary. Ideally it is a separate agent with read-only access. If the same agent plays both roles, the report says so, because that check is weaker.

| Area | Questions |
|---|---|
| Local by design | What happens without a model or a connection? Did a permission or network call appear? Is speech text in logs or CI? |
| Meaning | Are words lost at boundaries? Invented numbers or negations? False confidence? Anything spoken twice? |
| Concurrency | Stop, cancel, route change, lock and fold together? Late callbacks? Two captures from two windows? |
| Storage | Plaintext in WAL, export or cache? Backup policy changed? Could a download contain executable code? |
| Tests | Does a mock replace the real contract? Was the red step meaningful? Does a retry hide instability? |
| Evidence | Are runtime, weights and voice licenses compatible? Is size or speed measured, or taken from marketing? |
| Design | Still native and accessible? Dependency direction kept? Needless abstraction or dependency? |

#### Severity

| Level | Meaning | Effect |
|---|---|---|
| BLOCKER | Privacy, data loss, broken build, false critical facts, security, license | Merge is blocked |
| MAJOR | Broken function, race, unsupported capability, failing tests | Merge is blocked |
| MINOR | Maintainability, UX | Fix now or record an accepted follow-up |
| NOTE | Suggestion | Optional |

A finding needs evidence and a way to reproduce it. `CONDITIONAL` is allowed only with a checkable condition and a residual risk accepted by the owner. If evidence does not settle an argument, it goes to the owner or an ADR.

### Task template

The short form of a task lives in `docs/data/tasks.json`. A task of size S or larger also gets a mini-spec:

```markdown
# Sx-yy: title
- Requirements, priority, size, dependencies
- Problem and user scenario
- Evidence and alternatives (date, links, version)
- Scope, non-goals, behaviour, edge cases
- Impact: architecture, privacy, permissions, license, UX
- Acceptance: Given / When / Then
- Tests: new, affected, mutation scope, manual matrix
- Rollback, migration, risks
- Checks: build, tests, mutation, review, skeptic, manual
- Evidence paths, open issues, owner decision
```

### Pull request

The template is in `.github/pull_request_template.md`. A pull request never contains signing keys or private audio. A task is not done just because the text says so: links to evidence are required.
