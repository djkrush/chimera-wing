# Playtest notes

Matt's notes on builds of the new game. Write anything here, in any form, under the build you played. A
session re-reads this file whole at the start of every round and answers each note in `docs/roadmap.md` or
`docs/decisions.md`.

Notes on the browser game from September and October 2026 are in `docs/designs/playtest-notes-2026-10.md`.

## How to add a note

1. Find the heading of the build you played: every new build adds its own below, newest first. The number is
   the one the game shows under PAUSE and at the foot of the STAGE LIST.
2. Write what you saw. Pressing F in the game flags that moment in the play journal, so "the F near the second
   boss" is enough for a session to find it.

## Notes

### Build E584607, 2026-12-04 22:59

### Build 6FDC96E, 2026-12-04 22:23

### Build 3F732DC, 2026-12-04 22:00

### Build 8B82FFC, 2026-12-04 21:31

### Build 1139CA9, 2026-12-04 20:40

* Enemies should animate when turning
* Use blender to create the shot animation for the weapons and specials. The current animation looks like it is drawn by the game pixel by pixel and it makes the twin gun and laser the same width line. They should have more detail.

Claude, 2026-12-04:
- Turning: agreed. Each enemy gets banking frames by Blender, like the ship's, and the game shows them as a plane
  moves across. They come to you moving, on the enemies' page.
- Shots: agreed, and you are right about why: every shot is still a block drawn by code. Each gun's shot and the
  bomb are being made in Blender, each with its own shape, and come to you moving on a page.

### Build A2943FE, 2026-12-04 11:26

* When an enemy dies it shows a red square. It should be an explosion animation.
* I don't like the battleoid graphic. The ships look very cool and modern but the battleoid looks cartoonish, childish and silly.

Claude, 2026-12-04:
- Explosion: agreed, and it is art, so takes of an explosion animation come to you moving on an approval page; the
  block stays only until you pick one.
- Battloid: recorded as turned down (docs/decisions.md). The Fighter and Guardian stay. A new Battloid, drawn to
  look like the same hard-edged machine as the other two, comes to you on a page.

### Build 98FB9DE, 2026-12-04 10:43

### Build 40C13CD, 2026-12-04 09:54

### Build 1B680DD, 2026-12-04 06:29

* I don't like the gun pod. Try the vulcan instead.
* The spread shot is too weak.
* The shotgun is too weak.

### Build 0B56BB6, 2026-12-04 06:05

* There shouldn't be tanks in space because or top-down views because they cannot be shot-down with the fighter.
* The spread shot and laser seemed to go through one of the stronger enemies and then they died. Enemies need a sound and visual indicator when they get hit so the player knows they are making progress to defeating them
* When the player changes forms it should animate from the original form to the new form
