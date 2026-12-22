# Agent guide

For agents working on this repo (not on a research project that uses it).

- BigAuto's own logic lives in `skills/` (`bigauto` + `ba-*`). Requirements come from `docs/problems.md`; every rule in a ba-* skill should trace back to it. Do not add rules that are not in the requirements without saying so to the user.
- `third_party/` holds upstream snapshots. Do not edit them; change `third_party/SOURCES.json` and run `python tools/vendor.py --only <name>` to refresh. Adaptations go in `skills/`.
- A ba-* skill routes to upstream skills (`aris:<name>` = `third_party/aris/skills/<name>/SKILL.md`, `ccfa:<name>` = `third_party/ccfa/<name>/`). If you reference a new ARIS skill, add it to `profiles/default.sh`.
- After editing skills or docs, run `python tools/check_refs.py` (all referenced paths and skill names must exist).
- Test installation in a scratch directory: `bash tools/install.sh <tmp_project> --init`, never in the user's real projects without being asked.
- `README.md` and its figures are English. Other user-facing text in this repo is Chinese; skill descriptions mix Chinese triggers with English.
