# Changelog

Newest first. One entry a phase or a sign-off; small fixes are in the git log.

## 2026-12-03: Phase A, foundations

The restart in Godot 4.7 begins. Nothing is playable yet.

- **The browser game is closed out.** `major-gameplay-improvement` merged into `main` (a fast-forward), both
  pushed, tagged `js-final`. `develop` is cut from that tag.
- **The browser game is in `legacy/`**, unchanged, and still runs from `legacy/index.html`.
- **The Godot project** opens at 256 x 224 to a blank screen: Compatibility renderer, 60 ticks a second, whole
  number scaling, nearest filtering, pixel snap. GUT 9.7.1 is the test runner.
- **Tests from the first commit:** `python tools/test_fast.py --changed` and `tools/test.sh`, each ending in one
  line, `RESULT: PASS|FAIL|HUNG`.
- **A Windows build:** `python tools/export_build.py`, run by `Play Chimera Wing.cmd`.
- **Approval pages:** `tools/review/build_page.py` builds one self-contained page from a short description.
- **The art registry** (`data/art/registry.json`) starts empty.
- **Documents:** `CLAUDE.md` (opens with the first tenet), `README.md`, `docs/process.md`, `docs/roadmap.md`,
  `docs/decisions.md`, `docs/rules.md`, `docs/tech-design.md`, `docs/GDD.md`, `docs/art-audio.md`,
  `docs/research/shooters.md`, `Playtest Notes.md`.
- **The design documents and the two reviews** are in `docs/designs/`.
- **Idea placement confirmed by Matt** the same day: where every idea from `legacy/FUTURE.md` and the playtest
  notes stands (`docs/roadmap.md` "Ideas"), agreed as proposed on the page "Chimera Wing Idea Placement" (https://claude.ai/artifact/MnZScMKzwdWTzsmbA7oVTT).
  Phase A's exit check is complete.
- Engineering decisions made on the way: `docs/tech-design.md` section 16.
