# tools

- `docs-check.mjs` - checks EN/RU page parity and the project data in `docs/data/`. Runs as part of `npm run build` in `docs/`.
- `docs-layout.js` - checks every docs page for cut text, overflow, broken diagrams and low contrast in both themes. Start `npm run dev` and paste the file into the browser console; the result is in `window.layout`.
- `commit-check.mjs` - checks commit messages against `CONTRIBUTING.md`. Runs on every pull request. To check locally before each commit: `git config core.hooksPath tools/hooks`.
