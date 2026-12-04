---
name: playtest-report
description: Make the playtest report page for Chimera Wing from the play journal a build wrote, or answer a question about a playtest from the journal (what hit him, where a flight failed, what happened at an F flag). Use when the owner asks for a playtest report, a report on a build, or asks what the journal says about a flight.
---

# The playtest report

A build from `develop` writes one JSON line per play event into `play/build/journal/`, one file a run. The owner
presses F to flag a moment. The report shows what those files say and nothing else.

## Steps

1. Re-read `Playtest Notes.md` whole: his notes on the build go with the numbers.
2. See what there is: `python tools/journal/read.py --all` lists every flight (stage, guns, boss, result, time,
   hits, F flags). Pick what the report covers:
   - the newest run: no argument;
   - one build: `--build <commit>` (the number under PAUSE and in the notes' heading);
   - everything: `--all`.
3. Build the page: `python tools/review/build_report.py [--build <commit> | --all | <files>]`. It writes
   `tools/out/pages/playtest-report/index.html`.
4. Publish that file as a private artifact (title "Chimera Wing: playtest report, build <commit>") and give him
   the link in one line.
5. In chat, say in a few lines what stands out, and tie each of his notes to what the journal shows (for "the F
   near the second boss": the flag's tick, and the events around it from `read.py --json`).

## Rules

- Every number comes from the journal. Never estimate, and never fill a gap from memory: a flight the game was
  closed in is "unfinished".
- Time is flight time (ticks / 60). Pauses and menus are not in the journal.
- A hit on the Battloid's plate is counted apart from hits that cost a shield.
- Bot runs and tests write no journal, so everything in the report is his own flying.
- Do not read the journal to judge feel: feel is his. The report is for what happened, not whether it was fun.
- A question about one moment needs no page: read the events round the tick and answer in chat.
- The journal's fields are `SimEvents.FIELDS` (`scripts/sim/sim_events.gd`) plus `start`, `quit` and `flag`; its
  version is in `data/play/journal_version.json`. Older files lack newer fields; the reader copes.
