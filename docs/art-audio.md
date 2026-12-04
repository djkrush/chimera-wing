# Art and sound direction

The owner's standing direction, carried over from the browser game (`legacy/CLAUDE.md` "Conventions") and the
restart design. Nothing here is a final asset: every sprite, backdrop, effect, font, song and sound is chosen by
the owner on an approval page before it goes in.

## The look

- **The screen is 256 x 224** with square pixels, scaled by whole numbers, nearest filtering.
- **Colors are 15-bit.** Shade with 5-step ramps and banded glows. No smooth gradients, no anti-aliasing, no
  partly transparent pixels: a pixel is solid or absent.
- Rotation, scaling and color math (adding and halving colors) are fine, as on the SNES.
- Whole-pixel positions on screen.

## References

| For | Reference |
|---|---|
| Our ships, the enemies, portraits (anime cel style) | Robotech |
| Mechanical detail of ships, turrets and tanks | Truxton |
| Capital ships (the top-down bosses) | Space Battleship Yamato, Star Destroyers |
| Side-view bosses | Ground fortresses: walls, bunkers, domes dug into hills. Never ships |
| Every enemy | A machine. No animals, fish or bugs |

- Top-down sprites point up. Side-view art is a separate side profile (ours points right, enemies' point left);
  a top-down sprite is never rotated to stand in for one.
- In the browser game each form kept a color family for its shots: Fighter white and yellow, Guardian aqua and
  green, Battloid orange and red. Enemy bullet colors said what a bullet does (red aimed, orange straight back,
  yellow splits, violet seeks). Whether the restart keeps these is settled when shots are made (Phases E and F).
- Playtest note 21: the carrier's art was far better than the bosses'. Boss art is held to the carrier's standard.

## How art is made

- **Ships and enemies are made in Blender** (the owner's pick, 2026-12-04, from the Phase C test): a model built
  by script, rendered from above or from the side, and taken to the rules by the converter
  (`tools/art/blender_chimera_test.py` is the pattern).
- **Effects** (explosions, shots, shield and special effects) are made in Blender whatever the route.
- **Backdrops** (starfield, banded sky, scrolling ground) are drawn by the game.
- **Every picture goes through the converter** (`tools/art/snes_convert.py`): colors to 15-bit, shades snapped
  to a 5-step ramp built from the picture's own main colors (four ramps a picture unless told, six at most),
  pixels under half transparent removed, the rest made solid.
- **Starting art** comes from the browser game: the CHIMERA in three forms from above (with banking frames) and
  from the side, and every enemy from above and from the side. It is in `assets/placeholder/` (2026-12-03) and is placeholder until approved. Shots,
  explosions, engine flames and bosses were drawn by that game as it ran and are made new.
- **Paid art:** cost and balance on the page before any request; RD Lite first. A Retro Diffusion picture
  is one of a kind: another view or form of the same ship is a new request that may not match.

## The sound

- **Music is Acen-derived:** the tempo, keys and harmony of 1992 breakbeat hardcore (the browser game took them
  from "Trip II The Moon" and "Obsessed II"), with our own melodies. Not The Last Shogunate's styles.
- **The target is the browser game's sound:** the same instruments, voices that slide, bend, waver and swell,
  through the same echo. Phase B lists exactly what the offline tool must reproduce, from `legacy/js/audio.js`.
- Looping songs loop from their start; clear and fail jingles play once.
- Songs are chosen on a page of takes; sound effects on a page, each beside the browser game's own sound.
