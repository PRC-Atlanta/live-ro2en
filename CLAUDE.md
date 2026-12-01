# Live RO2EN

## Per-machine files

- `.claude/launch.json` (preview servers) is git-ignored since db3ea6c: its paths differ per
  machine, so each machine keeps its own. If it is missing at the start of a session, restore
  it without asking and say so in one line:
  `git show db3ea6c~1:.claude/launch.json > .claude/launch.json`
  Then drop the entries whose paths don't exist on this machine (e.g. `ui-mock` points at
  `/Users/prctranslation/Documents/RO2EN`, the church Mac).
- `CLAUDE.local.md` and `local/`, when present, are this machine's own additions (excluded in
  `.git/info/exclude`); follow them too.
