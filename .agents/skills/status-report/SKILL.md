---
name: status-report
description: Write an Akovio progress report or refresh project statuses. Use when the owner asks how the project is going, at the end of a step, and after a batch of tasks.
---

# Status report

1. Gather facts: `docs/data/*.json`, git log since the last report, check and build output. Run the checks, do not quote old results.
2. Correct statuses in the data files first. The site tables follow.
3. Write `docs/project/reports/<name>.md` and its Russian twin, add both to the menu in `docs/.vitepress/config.mts`:
   - where we are, in one or two sentences;
   - what was done, with evidence;
   - what was not done or not verified;
   - what is blocked and by whom;
   - decisions needed from the owner;
   - the next step.
4. Counts, not percentages of completion. No dates without a basis. Keep old reports unchanged.
5. Run `npm run build` in `docs/`.

Reply to the owner in Russian with the short version and a link.
