---
name: targeted-testing
description: Choose and check tests for an Akovio change, including mutation testing limited to changed behaviour. Use when planning tests, reviewing new tests or reporting mutation results.
---

# Targeted testing

1. Name the invariant or user scenario at risk. No invariant, no test.
2. Prefer table-driven cases, replay fixtures and contract suites over many mock tests. Use a virtual clock for session logic.
3. Watch the new test fail for the right reason before the fix.
4. Mutate **production code** in changed functions only: boundaries, negation, missing guard, wrong revision, cancellation, number protection. The plain suite must be green first. Work in a temporary copy.
5. For a test-only change, break the code the test protects and show that it fails.
6. Report generated, killed, survived, no coverage, invalid, timeout, excluded. Score = killed / (killed + survived + no coverage). A timeout is not a kill, and zero mutants is not 100%.
7. Every surviving critical mutant gets a stronger test or a proof that it is equivalent.

Full rules: `docs/dev/quality/`.
