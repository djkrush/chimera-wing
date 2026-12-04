# Phase C plan: the art test

Written 2026-12-03, before building, after reading `legacy/js/sprites.js`, `legacy/js/snes.js`,
`legacy/js/nes.js` and `docs/art-audio.md`. The goal and the exit check are the design's and are not changed:

- **Goal.** Choose the art route for ships and enemies by a small test, and bring the starting art across.
- **Exit check.** The owner has picked, on one page, between the CHIMERA Fighter from Blender, the existing
  sprite and a Retro Diffusion take, and has approved or rejected the font; both are recorded.

Every picture, the route and the font are the owner's calls. Everything below is engineering.

## 1. What the browser game's art is

- **A sprite is rows of letters.** `SNES.bake(rows, mats)` turns them into a picture when the page loads: each
  letter is a material with a 5-shade ramp (`SNES.ramp`: shadows drift toward blue, highlights toward warm
  white), each region of one material is beveled and lit from the top left, a lowercase letter is the same
  material in shadow, and `SNES.outline` adds a one-pixel dark outline tinted by the color beside it. The baked
  picture is one pixel larger on every side than its rows.
- **The CHIMERA** is `SPR.hulls[0]`: `.top.normal[form]` (Fighter 33 x 33, Guardian 33 x 32, Battloid 29 x 28),
  `.top.bankR[form][0..1]` and `.top.bankL[form][0..1]` (half and full bank), `.side.normal[form]`. Five
  materials: white (ramped from a cool gray), light gray, gray, sky blue, red.
- **Enemies** are `SPR.enemy.<type>.normal[0..1]` and `.side.normal[0..1]`; the two frames differ only in the
  engine color (orange, yellow). Earth's types: fighter, bomber, methyl, gunship, sniper, heavy, sam. The sam is
  a ground launcher with one drawing, used for both views.
- **The font** is `NES.FONT`: 54 characters (A to Z, 0 to 9, and `. , ! ? : - ' / ( ) + = > < " % [ ]`), each 5 x 7
  dots. `NES.text` draws a glyph as a 7 x 9 picture (the dots, shaded light at the top and dark at the bottom,
  inside a near-black outline) and advances 8 pixels. Uppercase only.
- **A banking frame is not within the rules as it stands.** `bankFrame` squeezes each wing by scaling and then
  tints it with a partly transparent fill, so its colors are no longer 15-bit. The importer snaps them back
  (section 3, step 2). The design did not know this.

## 2. Bringing the starting art across

`python tools/legacy_export/import.py`

- A local web server serves `legacy/` unchanged, with two scripts added to its page in memory only (nothing in
  `legacy/` is edited): a prelude that replaces `Math.random` with the play xorshift32 (seed 1) and stops the
  game's own frame loop, and `tools/legacy_export/export.js`. Headless Chrome or Edge opens
  `index.html?stage=1` (the same way `tools/audio/legacy_capture.py` works; `CHIMERA_BROWSER` overrides the
  browser).
- `export.js` posts each picture to the server as PNG bytes:
  - the 18 CHIMERA pictures and the 28 enemy pictures (seven types, two views, two frames);
  - the font sheet: every character of `NES.FONT` drawn by `NES.text` in `NES.C.white`, one per 8 x 10 cell, 16
    to a row, in the order of the table;
  - one screenshot: the game stepped by hand (`Input.update(); Game.update();`) to a fixed tick of Earth's first
    stage, drawn once with the ship's drawing switched off, with the ship's position sent beside it.
- `import.py` passes every sprite through the converter's alpha and 15-bit steps (a no-op for all but the
  banking frames), refuses any picture the converter's check still faults, writes the files, and registers each
  as `placeholder` in `data/art/registry.json`.

| What | Where |
|---|---|
| CHIMERA, from above | `assets/placeholder/ships/chimera_<fighter\|guardian\|battloid>_top.png` |
| Banking frames | `assets/placeholder/ships/chimera_<form>_top_bank_<l\|r><1\|2>.png` (1 half, 2 full) |
| CHIMERA, from the side | `assets/placeholder/ships/chimera_<form>_side.png` |
| Enemies | `assets/placeholder/enemies/<type>_<top\|side>_<0\|1>.png` |
| Font sheet | `assets/placeholder/font/legacy_font.png` until approved, then `assets/font/font.png` (approved 2026-12-04) |
| Font layout | `data/art/font.json`: `{ "image": "...", "cell": [8, 10], "columns": 16, "advance": 8, "chars": "AB..." }` |
| Screenshot (tool output, not in git) | `tools/out/art/legacy/screenshot.png`, `screenshot.json`: `{ "ship": [x, y], "tick": n }` |

The other four enemy types (splitter, drone, armored, tank) and the other eight hulls are not brought across:
Earth does not use them, and the same command brings them when a planet does (`--enemies`).

## 3. The converter: `tools/art/snes_convert.py`

`python tools/art/snes_convert.py <in.png> <out.png> [--to WxH] [--ramps N] [--outline]`, and
`--check <png>...` which only reports.

Steps, in order. All arithmetic is whole numbers or sorted, so the same picture always gives the same result.

1. **Size** (`--to`): the picture is reduced by averaging whole blocks of pixels (color weighted by alpha); the
   source must be a whole multiple of the target.
2. **Alpha:** a pixel with alpha under 128 is removed (all four numbers 0); every other pixel gets alpha 255.
3. **15-bit:** each color channel `v` becomes `round(round(v * 31 / 255) * 255 / 31)`, the browser game's own
   rounding, so its sprites pass through unchanged.
4. **Ramps** (skipped when the picture already has no more than `5 x N` colors):
   - **The main colors.** Each solid pixel has a tint: its color with the strength divided out (`Cb` and `Cr` as they
     would be with the strongest channel at 255; changed 2026-12-04 from dividing by brightness, which put a
     dark navy with the grays). Main colors are found among the pixels whose strongest channel is 48 or more;
     the rest then join the nearest. The
     pixels are split into at most `N` families by tint: the first family's center is the most common tint; each
     next center is the tint farthest from all centers so far, and no more are added once the farthest is closer
     than 40 (on the 0 to 255 scale); then centers are moved to the mean of their pixels and pixels re-assigned,
     ten times. A family is one main color.
   - **A ramp** is built for each family from its own pixels: they are sorted by brightness and cut into five
     groups by brightness (five-center clustering on one number, starting at the 10th, 30th, 50th, 70th and 90th
     percentiles); a step is the mean color of its group, rounded to 15-bit.
   - **Snapping.** Every pixel takes the step of its family's ramp nearest to it in color.
   - **How many ramps:** `N` is 4 unless given, and may be 1 to 6. A sprite is therefore at most 20 colors (30 at
     the limit), plus one outline color per ramp if `--outline` is used.
5. **Outline** (`--outline`): the picture grows by one pixel on each side; every empty pixel touching a solid
   one (left, right, above, below) becomes the darkest step of that neighbor's ramp multiplied by
   (0.22, 0.20, 0.30) with 12 added to blue, rounded to 15-bit: the browser game's outline rule.

**The check** (`check(image)` and `--check`) faults a picture that has any alpha other than 0 and 255, any color
that is not 15-bit, or a removed pixel whose color numbers are not 0. A test runs it on every PNG under
`assets/`.

A picture that has been converted converts to itself (a test).

## 4. The three takes

All three are the CHIMERA Fighter from above, nose up, to fit the existing sprite's 33 x 33.

- **Existing:** `assets/placeholder/ships/chimera_fighter_top.png`, as imported.
- **Blender:** `python tools/art/blender_chimera_test.py` finds Blender (`tools/art/blender_find.py`:
  `CHIMERA_BLENDER`, then `PATH`, then the newest `%LOCALAPPDATA%\Programs\blender-*`, then
  `Program Files\Blender Foundation`), runs it with no window on the same file as a script, which builds the
  fighter from simple shapes (fuselage, nose, canopy, swept wings, twin canted tails, two engine nacelles; the
  browser sprite's five colors), lights it from the top left, and renders it straight down with a transparent
  background at eight times sprite size, no smoothing of edges beyond that. The converter then reduces it to
  31 x 31, snaps it to four ramps and outlines it. Output: `tools/out/art/takes/blender.png`.
- **Retro Diffusion:** `tools/art/rd.py`. The key is read from the environment variable `RD_API_KEY` and from
  nowhere else. `balance` and `estimate` cost nothing; `make` spends, and refuses without `--yes` (which a
  session passes only after the owner's yes). It writes the picture and a record beside it (prompt, style,
  size, seed, cost, balance after). RD Lite first. The take then goes through the same converter.
  **Nothing is requested until the owner has seen the cost and the balance on the page and agreed.**

## 5. The page: `tools/review/build_art_takes.py`

`python tools/review/build_art_takes.py tools/review/pages/phase-c-art.json`

The description names the takes and the page's words; the tool makes the pictures and hands a normal
description to `build_page.py`:

```json
{ "title": "...", "intro": "...",
  "screenshot": "tools/out/art/legacy/screenshot.png",
  "takes": [ { "id": "T1", "heading": "...", "text": "...", "image": "path.png" },
             { "id": "T3", "heading": "...", "text": "...", "image": null, "choices": ["..."] } ],
  "font": { "id": "F", "heading": "...", "text": "...", "layout": "data/art/font.json",
            "sample": ["LINE ONE", "LINE TWO"], "choices": ["..."] },
  "cards": [ ...cards passed to build_page.py as they are... ] }
```

- For a take with an image: the sprite alone, and the screenshot cut to 256 x 224 around the ship (the new
  game's screen; the browser game's is 424 x 240) with the sprite pasted where the ship was. `build_page.py`
  shows both at x1 and x4.
- A take with no image yet (Retro Diffusion before the owner's yes) is a card of text and choices.
- The font card shows the sheet and the sample lines set from the sheet on the game's dark blue panel color.
- The page is published as a private artifact; the owner's picks and words go into `docs/decisions.md`.

## 6. Files

| File | What |
|---|---|
| `tools/legacy_export/export.js` | Runs in the browser game's page; posts the pictures |
| `tools/legacy_export/import.py` | The server, the browser, the files, the registry entries |
| `tools/art/snes_convert.py` | The converter and its check |
| `tools/art/blender_find.py` | Where Blender is |
| `tools/art/blender_chimera_test.py` | The Blender take (outside Blender: runs it; inside: builds and renders) |
| `tools/art/rd.py` | Retro Diffusion: balance, estimate, make |
| `tools/review/build_art_takes.py`, `tools/review/pages/phase-c-art.json` | The page |
| `assets/placeholder/` (47 PNG files and Godot's `.import` files), `data/art/font.json` | The starting art |
| `data/art/registry.json` | 47 new entries, all `placeholder` |

## 7. Tests

| Test | Holds |
|---|---|
| `test/tools/test_snes_convert.py` | Alpha cut at 128; 15-bit rounding and that the browser game's colors pass unchanged; reduction by blocks; at most `5 x N` colors; a two-color-family picture gets two ramps of five; converting twice changes nothing; the outline rule; the check's three faults; the command line |
| `test/tools/test_legacy_import.py` | The file names for every picture; a posted name outside the list is refused; the page served is the legacy page plus the two scripts and `legacy/` is untouched; registry entries are added as `placeholder` and an `approved` entry is never downgraded; the font layout matches `NES.FONT` in `legacy/js/nes.js` |
| `test/tools/test_art_assets.py` | Every PNG under `assets/` passes the converter's check and is in the registry; every registered picture exists; the font sheet is as large as its layout says and every cell holds a glyph |
| `test/tools/test_blender_find.py` | The order of places searched, with made-up folders; newest version wins |
| `test/tools/test_rd.py` | No key: a clear refusal; the key is taken only from the environment; `make` without `--yes` sends nothing; requests carry the key in the header and never in the record written; a made-up answer is turned into a picture and a record |
| `test/tools/test_build_art_takes.py` | The paste lands at the ship's position and the cut is 256 x 224 and stays inside the screenshot; a take with no image becomes a text card; the sample text is set from the sheet; the description handed on builds with `build_page.py` |
| `test/unit/test_art_assets.gd` | Every registered picture loads in Godot as a texture of the size on disk |

The Blender render and the live Retro Diffusion service are not run by the tests (one needs minutes, the other
money); their plain parts are tested and the takes themselves are judged by the owner.

`tools/test_fast.py --changed` learns that a change under `assets/` calls for `test/unit` and `test/tools`.

## 8. Order of work

1. This plan. 2. The converter and its tests. 3. The export and import, the placeholders, the registry.
4. The Blender take. 5. `rd.py` (no request made). 6. The page builder and the page; publish; stop for the
owner. 7. On his yes: the Retro Diffusion take, the page again. 8. His picks into `docs/decisions.md`.

## 9. What the code proved wrong or missing in the design's notes

- Banking frames are not 15-bit as the browser game makes them (section 1); the importer fixes them.
- "A script run in its page writes them out as PNG files; the session drives the page through the browser
  tools or asks the owner to run it": neither is needed. One command runs a hidden browser, as Phase B's capture
  does, and can be re-run by any session.
- The design's file list has `tools/review/build_art_takes.py` and no description file; the page's words live in
  `tools/review/pages/phase-c-art.json`, as every other page's do.
- The sam has one drawing, not a top and a side; both files are written so every type has the same four.
- The existing Fighter has 33 colors, more than the converter's four ramps allow, so starting art is not
  ramp-snapped: it passes the alpha and 15-bit steps only. Each of its materials is a 5-step ramp already.
- Godot's texture import writes neighbor colors into absent pixels by default; that default is now off for the
  project (`process/fix_alpha_border`), so a loaded picture is exactly the file.
- (Overtaken on 2026-12-04: the key was found in `~/.config/retrodiffusion/api_key`, the pictures were made, and
  the service turned out to answer with a job to poll, not with pictures: tech design C16 to C18.) The Retro
  Diffusion balance cannot be read in this session: `RD_API_KEY` is not set on this PC. The page says
  so, states the published RD Lite price (5 cents a picture), and the take waits for the key, the balance on the
  page, and the owner's yes.
