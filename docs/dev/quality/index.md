# How we test

Each kind of test protects something specific, and there are rules Akovio must never break. We want a few strong tests, not a large number of them or 100% coverage on paper.

::: info No tests yet
No test has been written or run. Everything here is a requirement for the code that will come.
:::

## What makes a test worth keeping

Each test protects a real invariant, use case or security guarantee, or keeps a past regression from coming back.

- Prefer parameterized tables, replay fixtures and contract suites over dozens of similar mocks.
- Do not test getters, implementation details or identical snapshots of every screen.
- Tests are deterministic and fast.
- Fixtures are licensed, minimal and reproducible. Private speech data is never used.
- AI may generate counterexamples or help review the interface. Expected results for critical translations are confirmed by a native speaker or ground truth. An AI judge is never the only source of truth.

## Which test protects what

| Kind | Protects |
|---|---|
| Unit tests with a virtual clock | Pure domain and session logic |
| Contract tests | Engine and platform adapters |
| Integration tests | Native audio, model loading, storage |
| A few UI smoke tests | Critical user journeys |
| Property tests | Ledger uniqueness and order, state transitions, protected entities, normalization |
| Model evaluation | Speech and translation quality, measured statistically |
| Manual device checks | Behaviour that only real hardware shows |

Property tests are added only where they find a class of bugs. Model evaluation is a separate suite that does not expect every output string to match exactly, see [Test speech](/dev/quality/corpus). Device checks are listed in the [device matrix](/dev/quality/benchmarks#devices).

## Critical invariants

::: danger Never voiced twice
No final text span is spoken a second time without an explicit correction event.
:::

### Session logic

Unit tests of the shared layer cover:

- a changing prefix, duplicate revisions and out-of-order events;
- races between commit and cancel, and stale PCM;
- silence, a wrong number in the draft text, a negative rewritten as a positive;
- switching language or direction during a session;
- disconnect, the queue and a monotonic clock.

Uncertain speech follows [ADR 0002](/dev/adr/0002-hedged-output): nothing is invented, two competing numbers are both spoken with a hedge, and a missing confidence signal means “unknown”. Folding, resizing or rotating never starts a new session or duplicates a span.

### Adapters and engines

- Shared state does not depend on iOS or Android UI.
- The app never offers an audio route that the device does not have.
- Engines never download anything during a session.
- Cancellation leaves audio in a consistent state.
- Every model is a local file with a verifiable manifest. Download and import are separate from inference.

### History

- With history off there are no new rows, temporary files, logs containing text or delayed flushes.
- When recording is turned off, the app explains clearly that earlier records are kept.
- Deleting a session leaves no search index behind.
- **Proposal, needs an ADR:** when the screen locks, history pauses by default for security while live audio keeps working. The user must always be told.

### Privacy

- Capture network traffic of a release build with models loaded, both online and in airplane mode.
- Check the app process and any system requests caused by SDKs. Keep them apart from the background requests of the OS.
- On Android, ship a separate offline or manual-import flavour without the `INTERNET` permission if distribution allows it, and check that no transitive manifest adds it back (**proposal**).
- On iOS, audit calls and network libraries and capture traffic on a physical device.
- A network error leads to local processing or a clear “unavailable”, never to a cloud fallback.

More in [Privacy and permissions](/dev/privacy/).

## Checks before publishing

- Two separate clean installs on a physical device.
- The model is missing, downloaded, deleted or updated; the download conditions are correct.
- Russian and Greek voice samples.
- The app in the background and with the screen locked.
- Documents for store review; history can be opened.
- No in-app purchase, analytics or ad SDK.
- Real builds for both stores have been checked, not only debug builds.

Any capability that is not confirmed stays out of the marketing text and the interface until it is proven. See [Definition of done](/dev/release/#definition-of-done).

## Flaky tests

A flaky test is fixed, or explicitly quarantined with an issue and a deadline. A test of a critical invariant is never quarantined just to turn CI green.

## Related pages

[Measurements and devices](/dev/quality/benchmarks), [Mutation testing](/dev/quality/#mutation) and [CI](/dev/quality/ci).

## Mutation testing {#mutation}

Mutation testing checks whether tests notice a defect planted in **production code**. Akovio applies it only to new and changed code, not to the whole repository.

::: info Not set up
No tool has been tried and no mutation run has been made. Budgets and thresholds below are proposals.
:::

New and changed tests must catch planted defects in new and changed behaviour. Unchanged tests still run as normal regression, and a defect may well be caught by an existing strong test.

### What runs for each type of change

| Change | What runs |
|---|---|
| Every PR | Unit tests, affected contracts, required builds; mutation of changed symbols or lines with relevant tests |
| Tests only | A minimal production function or branch the new test must catch; show that it fails on a typical fault |
| Docs or formatting only | Mutation is N/A with a reason; docs checks and review |
| Nightly or weekly (optional) | Wider risk-based sampling, only by explicit decision and within a budget |
| Release | Full regression plus targeted mutation of accumulated high-risk changes |

A full mutation sweep needs its own justification and approval. A tests-only change must be tied to an old invariant through a minimal seam or manual fault injection, otherwise a diff-only runner finds zero mutants and proves nothing.

### Tools to try

Each one is first tried in a short experiment on 2–3 functions. Compatibility is **untested**. No paid CI plugin is required.

| Code | Candidate | Watch out for |
|---|---|---|
| Kotlin/JVM | [PIT](https://pitest.org/) | Does not check Kotlin/Native by itself |
| Swift | [Muter](https://github.com/muter-mutation-testing/muter) or an open alternative | File filtering is not line filtering |
| Rust, if used | [cargo-mutants in-diff](https://docs.rs/crate/cargo-mutants/latest/source/book/src/in-diff.md) | Tests-only changes need explicit scope |
| C/C++, if needed | Mull or a current alternative | Research only when needed |

- **PIT:** check free support for Kotlin bytecode, the Gradle KMP JVM target and filters. [ArcMutate](https://www.arcmutate.com/) sells Kotlin and Git diff extensions; we try the free route first. If free PIT cannot target changed lines, scope changed classes or functions and filter the report by diff. Never present class-level results as line-exact. If synthetic bytecode mutants are noisy, use source-based or manual fault injection on critical pure functions.
- **Swift:** check Xcode and Swift compatibility and `files-to-mutate`. Limit the changed source files and test plan. Without a reliable tool, inject documented faults in a temporary copy.
- **Neural network weights** are not mutated. Instead, distort the audio, noise and meaning and evaluate the result on recordings.

### Algorithm

1. Find the merge base of the base branch and HEAD; collect changed source paths and hunks and new or changed tests. CI needs enough git history.
2. Save a scope manifest: base SHA, head SHA, files and functions, requirement, tests, exclusions. Exclude generated and vendor code, pure DTOs, lockfiles and model binaries, never inconvenient real branches.
3. Map production changes to tests by module, package, contract and coverage; map tests-only changes by hand.
4. Run the normal suite first. With a failing baseline the mutation result is invalid.
5. Run only scoped mutants in a temporary worktree or build directory. No mutant may remain in the production diff.
6. Note which mutants the new or changed tests killed and which only older tests did. If the tool cannot tell, inject a few typical faults against a specific test.
7. Strengthen a test or prove equivalence for every surviving critical mutant.
8. After a fix, rerun only the changed scope. Reuse a cached result only if source, tests, toolchain, options and base hashes are unchanged.

Domain bugs come first: comparison boundary, negation, returned value, missing guard, removed condition, wrong state or revision, cancellation, stale route, number protection.

### Report

The output is `mutation-report.json` plus a readable summary in the PR, using public fixtures only.

| Field | In the score |
|---|---|
| generated | No |
| killed | Numerator and denominator |
| survived | Denominator |
| no coverage | Denominator |
| invalid or unbuildable | Reported separately |
| timeout | Reported separately, not counted as killed |
| equivalent or excluded | Excluded, with explanation |
| skipped or not run | Reported with a reason |

```text
score = killed / (killed + survived + no coverage)
```

Only valid, runnable mutants enter the score. With zero mutants the result is N/A, not 100%. N/A and NOT_RUN always carry a reason. Survivors are never hidden by lowering a threshold.

### Budget and thresholds

All values are **proposals**, to be set after a short experiment and once a baseline is agreed.

| Item | Proposal |
|---|---|
| JVM, per PR | 5–10 minutes |
| Swift or native risk jobs | 10–15 minutes |
| Workers | Limited by runner memory |
| Scoped valid mutants killed | At least 80%, as a reference point |
| Typical critical faults caught | 100% |

If time runs out, do not let the run go on endlessly: keep the partial report, narrow to critical changes and create a follow-up task.

::: danger What blocks a merge
A changed critical guard with no proof that it works blocks the merge. A survivor with critical impact is never ignored, whatever the overall score.
:::
