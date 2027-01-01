# Automatic checks (CI)

We plan to check the code with GitHub Actions. Below are the checks and their security rules. CI is development infrastructure, not a backend for the app.

::: info Current state
Only `.github/workflows/docs.yml` exists, and it has not yet run on GitHub. Everything under “Planned jobs” is still a plan.
:::

## Documentation

| Job | When | What it does |
|---|---|---|
| `commits` | Pull request | Checks commit messages |
| `build` | Pull request, and docs changes in `main` | Compares English and Russian, checks project data and links, builds the site |
| `deploy` | Docs changes in `main` only | Publishes the site to GitHub Pages |

The built site never goes into git: `docs/.vitepress/dist`, its cache and `node_modules` are ignored, and GitHub builds everything from the sources and `package-lock.json`. Once, before the first publication, the owner selects **GitHub Actions** as the source in Settings → Pages. After that the site updates itself.

## Planned jobs

| Job | When | Runner | Checks |
|---|---|---|---|
| `validate` | Every PR | Linux | Docs, lint, manifests, licenses, secrets |
| `shared-test` | Every PR | Linux | Common and JVM tests, fake engine contracts |
| `android-build-test` | App code PR, main, release | Linux | Build, unit, lint |
| `ios-build-test` | App code PR, main, release | macOS | Build and tests |
| `mutation-scope` | PR | Linux or macOS | Selected mutants, within a time budget |
| `replay-smoke` | Speech logic PR | Linux or macOS | Small public fixtures |
| `adaptive-ui-smoke` | Relevant PR | macOS or Linux | Layout and session state |
| `scheduled-bench` | Schedule, optional | As needed | How model results on recordings change over time |
| `release-check` | Manual or tag, after approval | Both | Release candidate audit |

### What the jobs include

- `validate`: Markdown and link checks that do not fail because of someone else's site, formatting, manifest and schema, license policy, dependency graph, secret scan, no unnoticed changes in network use or permissions.
- `shared-test`: Gradle wrapper, pinned JDK and Kotlin, test reports.
- `android-build-test`: debug and relevant release compilation, an emulator smoke test when feasible, ABI and link checks.
- `ios-build-test`: a pinned available Xcode, the KMP iOS framework, Swift compilation, simulator tests with XCTest or Swift Testing.
- `replay-smoke`: deterministic fixtures or a fake engine, model contract, meaning checks. No huge downloads in every run.
- `adaptive-ui-smoke`: minimal screenshots, rotation and window resize. Hardware checks stay `NOT_RUN` without a real device.
- `scheduled-bench`: selected real models, dependency and license scan. A run on a desktop says nothing about heat or latency on a phone.
- `release-check`: full regression, signed release candidate where keys exist, SBOM and notices, privacy and manifest audit, package integrity, store documents. Upload to the store is a separate job that needs authorization.

### Which changes build what

- Shared or native code changes build both platforms.
- Workflow or build tool changes build both platforms.
- Docs-only changes skip builds only by an explicit rule.

## One required check

Branch protection requires a single umbrella check, `ci-gate`. It passes only if every required job passed or is legitimately N/A, so path filters can neither leave a check pending forever nor hide a failure.

```mermaid How the umbrella check decides
flowchart TB
  PR[Pull request] --> Scope{Which paths changed?}:::guard
  Scope --> Jobs[Required jobs run]
  Scope --> NA["Others marked N/A by an explicit rule"]
  Jobs --> Gate{"ci-gate: all passed or N/A?"}:::guard
  NA --> Gate
  Gate -->|yes| Merge[Merge allowed after review]
  Gate -->|no| Block[Merge blocked]:::stop
```

## Security rules for workflows

- Pin actions to vetted commit SHAs. Pin dependencies, toolchains and runner images where practical.
- Use the Gradle wrapper checksum, lockfiles and reproducible model manifests.
- Give `GITHUB_TOKEN` the minimum permissions.
- A PR from an untrusted fork never receives signing secrets. Its code is never checked out and built through an unsafe `pull_request_target`.
- PR builds use no signing secrets and no distribution signing.
- Releases are gated by environment approval; nothing is released from a failed CI.
- The main branch is protected where possible, with required checks and review.
- New PR runs cancel superseded ones. Release jobs are not cancelled indiscriminately.
- Cache by hash (Gradle, SwiftPM, model fixtures), never secrets or plain-text speech.
- Keep uploaded reports for a limited time: JUnit and xcresult summaries, lint and mutation reports, benchmark manifests.

## Cost

Standard GitHub-hosted runners are described as free for public repositories (**upstream claim**, see [GitHub-hosted runners](https://docs.github.com/en/actions/reference/runners/github-hosted-runners)). Check the current terms, quotas, artifact storage and limits when we start. We use no large paid runners by default, and we watch the quota while the repository is private.

## Before saying CI is ready

- CI commands are documented and run locally: `./gradlew`, `xcodebuild`, and `cargo` if present, with task names taken from the repository, never made up.
- Workflow YAML is validated.
- Real clean builds have run on both platforms.
