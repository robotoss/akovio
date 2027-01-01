---
name: task-lifecycle
description: Take one Akovio task from backlog to done - intake, mini-spec, test, implementation, review, evidence, status. Use when starting, continuing or closing any S-numbered task.
---

# Task lifecycle

1. **Intake.** Find the task in `docs/data/tasks.json`. Check dependencies, git status and accepted ADRs. Set `IN_PROGRESS`.
2. **Size.** XS text or style; S isolated behaviour; M several modules; L audio, encryption, licenses, critical meaning or release. Split L into vertical tasks.
3. **Mini-spec** for S and larger: scenario, scope and non-goals, edge cases, Given/When/Then acceptance, test plan, rollback.
4. **Test first** where behaviour is deterministic: see it fail for the expected reason. For audio, model quality and visuals, define the measurement instead.
5. **Implement** the smallest vertical change. No unrelated edits, no new dependency or network access without an ADR.
6. **Self-check.** Run the affected builds and tests and keep the output.
7. **Review.** `/code-review` for the diff, then the `skeptic` agent for M and L. Fix BLOCKER and MAJOR findings and repeat the affected checks.
8. **Close.** Add evidence paths to the task, set `DONE`, update the docs in both languages, run `npm run build` in `docs/`.

Statuses: `TODO`, `IN_PROGRESS`, `BLOCKED`, `DONE`, `NOT_RUN`. `NOT_RUN` is never presented as passed. Commit only when the owner asks, without co-author lines.
