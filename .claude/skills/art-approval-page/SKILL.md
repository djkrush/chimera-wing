---
name: art-approval-page
description: Build and publish an approval page for Chimera Wing art (a ship, enemy, boss, effect, backdrop, HUD mark, font) so the owner can pick or reject it. Use whenever art is about to go to the owner, when he asks to see a sprite or model, or when an art page is revised after his notes. Anything that moves in the game is shown moving on the page.
---

# An art approval page

The owner picks every final picture, on a page (`CLAUDE.md`, "Approval before inclusion"). His rules for these
pages, in his words, are in `docs/decisions.md` (2026-12-04, the CHIMERA's first Blender take).

## Rules

- **Show it moving.** Anything that moves, turns, banks, changes form, fires, flashes, breaks up or loops in the
  game goes on the page as a moving picture (a GIF at the game's size), at the game's speed, and slowed as well
  when the motion is quicker than the eye can follow. A row of still frames is not a substitute. Only a thing that
  never moves (a backdrop tile, a HUD mark, a font) is shown still.
- **One package, one answer.** A thing and all its frames (forms, banking, in-between frames, damage states) are
  one card with one set of choices. Never ask him to approve single frames.
- **Parts must carry over.** A thing with several forms or states is one model, and its forms are poses of the
  same parts, so he can follow each part through the change.
- Show it at the game's size and four times larger (the page builder does both), and once in a frame of the game
  (`python tools/capture.py <stage> --ticks <n>` gives the frame; never a screenshot of his desktop).
- Say plainly on the page anything Claude chose that is his to overrule, and give it a choice.
- State the cost and the balance on the page before any paid take. Blender costs nothing: say so.
- Nothing on the page is installed until he picks it.

## Steps

1. Read his earlier words on this art: `grep` `docs/decisions.md`, and `docs/art-audio.md`.
2. Make the frames into `tools/out/art/<thing>/` (the ship: `python tools/art/blender_ship.py`).
3. Make the moving pictures from the frames. The ship's tool is the pattern: `python tools/art/ship_anim.py`
   (frames on the dark of space, because a GIF cannot hold clear pixels cleanly; times in milliseconds from ticks
   at 60 a second). For a new kind of thing, write its tool beside it with a test; do not make GIFs by hand.
4. Look at the result yourself before he does (Read the PNGs, or a contact sheet in the scratchpad) and fix what
   is plainly wrong.
5. Describe the page in `tools/review/pages/<name>.json` and build it: `python tools/review/build_page.py
   <description.json>`. A `.gif` in `images` works as a `.png` does.
6. Publish `tools/out/pages/<name>/index.html` as a private artifact (a revised page goes to the same artifact as
   a new version) and give him the link in one line.
7. Write his answer, his words and the date in `docs/decisions.md`; install only what he picked and mark it
   `approved` in `data/art/registry.json`. A check-in page after the third revise round.
