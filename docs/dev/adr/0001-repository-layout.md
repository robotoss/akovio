# 0001. Repository layout

**Accepted** · 2027-01-01 · owner decisions D-02 and D-08

## Context

The project starts from an empty repository and will hold documentation, model metadata, mobile code and measurements. These parts have different readers, tools and release cycles. The owner asked for clearly separate folders from the start.

## Options

| Option | For | Against |
|---|---|---|
| `shared/`, `iosApp/`, `androidApp/` at the root | Common Kotlin Multiplatform template | App code mixes with docs, models and tools |
| One folder per part of the project | Every folder has one owner and one purpose | One more level in Gradle and Xcode paths |
| Several repositories | Full isolation | Changes across parts cannot be reviewed together |

## Decision

One repository, with one top-level folder for each part of the project.

```text
docs/          this site: pages in English, Russian in docs/ru, project data in docs/data
app/           product code: shared (Kotlin), ios, android, native
models/        manifests, licenses, checksums, conversion recipes; never weights
benchmarks/    replay harness, public fixtures, result schemas, reports
tools/         repository scripts and checks
.agents/       project skills, one source for every coding agent
.claude/       Claude Code adapters: agents and a symlink to the skills
.github/       CI and templates
```

Folders inside `app/` appear together with their first real code in step 3. No empty modules are created to show progress.

Tasks, steps, metrics, decisions, questions, risks and requirements are JSON files in `docs/data/`. The site builds its tables from them in both languages, so a status is changed in exactly one place.

## Consequences

- CI can skip mobile builds for changes that touch only `docs/`.
- A page that exists in one language only fails the check.
- GitHub Issues collect reports from outside contributors, but are not the task list.

## Revisit when

If Gradle, Xcode or a store tool cannot work with the nested `app/` folder, or outside contributors need to manage tasks themselves.
