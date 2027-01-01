---
name: privacy-release
description: Check permissions, network access, storage, licenses and store readiness of Akovio. Use when a change touches any of them and before every release candidate.
---

# Privacy and release check

- **Network:** the only allowed uses are a pack download the user started, a link the user opened and a report the user shared. Capture traffic on a release build, online and in airplane mode.
- **Permissions:** compare the final Info.plist, entitlements, privacy manifest and merged Android manifest with `docs/dev/privacy/index.md`. An unexplained entry blocks the release.
- **Storage:** history off means no rows, files or logs. History on means encrypted on disk, a wrong key fails, deletion leaves no index, backups exclude it.
- **Packs:** signature and hash verified, data only, no executable code.
- **Licenses:** code, weights, tokenizer, voice and dataset checked separately, notices and SBOM up to date.
- **Store texts:** every claimed capability has evidence. Accuracy wording follows ADR 0005.

Check current store rules on the day of submission. Publishing always needs the owner's explicit approval. Report each line as PASS, FAIL, NOT_RUN or N/A with a reason.
