# Phase E plan: the ship

Written 2026-12-04, before building, after reading the design's Phase E section, `docs/tech-design.md` section 6,
`docs/designs/phase-d.md`, `legacy/js/weapons.js` (`GUNS`, `fireWeapon`, `steerBullet`, `bulletEnd`,
`bulletHits`), `legacy/js/pilots.js` (`HULLS`, `gunPower`, `battMax`), `legacy/js/specials.js`, and the
Battloid's armor in `legacy/js/game.js` (`hitPlayer`). The goal and the exit check are the design's, unchanged:

- **Goal.** All three forms, a second gun for each chosen by the owner, and the special.
- **Exit check.** The owner has picked the second gun for each form and settled the special on a page; all
  three forms, all six guns and the special work in the fixture stage; unit tests pass.

**The owner's calls in this phase:** the second gun of each form, and everything about the special. They go to
him on one page before those are built (section 6). Shots and effects stay plain blocks drawn by code; no art
is made or picked; nothing costs money. `Playtest Notes.md` held no note on the Phase D build when this was
written.

## 1. The forms (top-down; side-view numbers come with Phase G)

| Form | Speed (pixels a tick) | Hit box (half sizes) | Job | First gun |
|---|---|---|---|---|
| Fighter | 2.4 | 4 x 5 | Fast, small target, strong forward-only gun: dodging and single targets ahead | Twin cannon |
| Guardian | 1.8 | 5 x 6 | A wide spread, much weaker per hit; the only form whose shots reach ground targets: clearing groups | 3-way spread |
| Battloid | 1.3 | 6 x 7 | Slow, armored, very strong focused fire: boss parts and heavy targets | Piercing laser |

Speeds and hit sizes are the browser game's (`FORMS`), as the Fighter's already are (tech design D4).

**Changing form.** Select steps Fighter, Guardian, Battloid, Fighter. The change is at once (Phase D's rule). The
gun's wait is the ship's, not the form's, so changing form never lets a second gun fire early. The browser game
slowed the ship for 14 ticks and held its fire; that is left out until he has flown the plain rule.

**Damage scale.** Hit points and damage stay whole numbers (D2), and the scale is doubled so that a Guardian
pellet can be weaker than a Fighter bolt: the twin cannon's bolt does 2 (was 1) and the `fighter` enemy has 4
hit points (was 2). Per hit: Guardian 1, Fighter 2, Battloid 8.

## 2. What "armored" means

In the browser game the Battloid's armor took one hit with no shield lost, threw the ship out of the form and
locked the form for 600 ticks. Being thrown out of a form is the silencing mechanic, which the owner has put off
to Phase L for a redesign, so it is not copied.

**The rule built here:** the Battloid carries **one armor plate**. A hit taken as a Battloid while the plate is
whole breaks the plate in place of a shield; the ship stays a Battloid and gets the usual invulnerable ticks. A
broken plate is whole again **600 ticks** (10 seconds) later, whatever form the ship is in. A hit in any other
form, or as a Battloid with the plate broken, costs a shield as always. Nothing is earned: the plate is part of
the hull and mends by time alone. Data: `hulls.json` `"armor": { "form": "battloid", "plates": 1, "mend_ticks":
600 }`. Event: `armor <what hit it> <the form> <plates left>`. A hit a plate takes is not counted in the `hits`
of `sum` and `stage_end`.

It is shown on the owner's page with the role table; he may change it there.

## 3. Every gun the browser game has

The gun table there holds a name, a wait (`cd`) and a cap; everything else is read from `fireWeapon` at gun
level 1. Damage is given as the browser game's number (the twin cannon's bolt is 1); here it is doubled.

**Fighter**

| Gun | Wait, cap | What it does |
|---|---|---|
| Twin cannon (`twin`) | 9, 5 | Two bolts side by side, 3 pixels either side, speed 6, damage 1 each |
| Vulcan | 4, 14 | One weak round (0.7) at speed 7 with a small random scatter: a stream |
| Ripple laser | 14, 6 | A ring (damage 2) at speed 4 that widens to 14 pixels and goes through two planes |
| Gun pod | 18, 9 | Three heavy rounds (1.5 each) in a line, one behind another, speed 8 |
| Tail vulcan | 8, 12 | Twin bolts ahead (1.1) and one behind (0.6) |
| Needle gun | 10, 6 | One thin shot (2.8) at speed 12 that goes through two planes |
| Rocket salvo | 26, 9 | Three rockets (1.9) that speed up and burst (radius 12) |
| Afterburner | 3, 24 | A short cone of flame, 10 ticks long: strongest close to the nose |
| Free way | 7, 12 | Two streams (1.4) that lean the way the ship is steering |

**Guardian**

| Gun | Wait, cap | What it does |
|---|---|---|
| 3-way spread (`spread`) | 15, 10 | Three pellets in a fan, 12.6 degrees apart, speed 5, damage 1 each |
| Helix wave | 12, 8 | Two shots twisting round each other, speed 4.5, swaying 2.2 pixels a tick either side |
| Bomb shot | 24, 3 | One bomb (2.4) at speed 3.2 that bursts on a hit or after 70 ticks: radius 22, 60% damage to all inside. In side view it falls to the ground |
| Swivel vulcan | 5, 16 | Two weak streams (0.5) splayed out to the sides that swing in while fire is held |
| Flak field | 20, 6 | A shell that bursts into a cloud hanging 45 ticks; the cloud hurts planes and stops seeking shots |
| Diagonal laser | 20, 15 | A shot that splits into four diagonal lasers, each through three planes |
| Mortar | 22, 3 | A shell lobbed over planes that bursts where it lands (6, radius 20) |
| Orbit ring | 8, 8 | Shots that circle the ship, stop bullets, then fly off ahead (4.5) |
| Chain arc | 18, 1 | Lightning to the nearest target ahead that jumps to three more |

**Battloid**

| Gun | Wait, cap | What it does |
|---|---|---|
| Piercing laser (`laser`) | 14, 4 | One bolt at speed 9, damage 1.2, through three planes |
| Grenade launcher | 26, 14 | Thrown left and right by turns; bursts (radius 14) and leaves a fire burning 60 ticks |
| Charge shot | 14, 4 | A tap fires a bolt; holding charges a ball in three steps (3, 6, 11) fired on release |
| Rear rail gun | 22, 8 | A slug out of the back, strongest close in |
| Hyper beam | 4, 14 | Hold 40 ticks to charge, then heavy twin bolts (1.6) for 60 ticks, then 90 ticks to cool |
| Thunder sword | 24, 1 | Charges while fire is not held; then one swing of a long blade (36) |
| Canister shot | 20, 24 | Eight pellets (1 each) in a wide random fan that fly only 16 ticks: a shotgun |
| Homing missiles | 26, 5 | Two missiles (2.8) that turn toward the nearest target |
| Lightning lock | 6, 4 | While held, locks onto the two nearest targets and hurts them more the longer it holds |

## 4. The second gun proposed for each form

The test for a second gun: it keeps the form's job, it plays differently enough from the first that the hangar's
choice means something, it fires by holding the button (`docs/rules.md`), and it needs no other button.

| Form | Proposed | Why | Passed over first | Why not the rest |
|---|---|---|---|---|
| Fighter | **Gun pod**: three heavy rounds in a line, a long reload | The twin cannon is a steady stream; the gun pod is the same damage in bursts, so each burst must be aimed. Forward only. It is the VF gun pod of the art direction | **Vulcan** (a fast weak stream, easy to hit with) and **needle gun** (through a row of planes, but the Battloid's laser already does that) | Tail vulcan and free way are not forward only; ripple laser, rocket salvo and afterburner are area guns, the Guardian's job |
| Guardian | **Bomb shot**: a slow bomb that bursts over a radius | The spread covers width at once; the bomb covers a patch, late. It is the browser game's ground-attack gun, which is the Guardian's side-view job | **Helix wave** (the double helix of the theme; a swaying column, narrower than either) and **flak field** | Swivel vulcan needs fire let go to aim; mortar and chain arc aim themselves; orbit ring and diagonal laser are defenses and puzzles more than a spread |
| Battloid | **Canister shot**: a shotgun, very strong at short range only | The laser reaches the whole screen; the canister asks the slow form to close in on a boss part for about twice the damage | **Hyper beam** (charge, burst, cool: strong in windows) and **lightning lock** (aims itself) | Charge shot and thunder sword do not fire by holding the button; the rear rail gun fires backward; grenade and homing missiles are not focused fire |

The canister's fan is fixed, not random, so the same press always gives the same pattern.

**Starting numbers** (top-down; damage on the new scale, where the `fighter` enemy has 4 hit points):

| Gun | Wait | Cap | A volley | Damage |
|---|---|---|---|---|
| Twin cannon | 9 | 5 | 2 bolts, 3 pixels either side, speed 6 | 2 each |
| Gun pod (proposed) | 22 | 9 | 3 rounds in a line 7 pixels apart, speed 8 | 3 each |
| 3-way spread | 15 | 10 | 3 pellets, 12.6 degrees apart, speed 5; reaches the ground | 1 each |
| Bomb shot (proposed) | 24 | 3 | 1 bomb, speed 3.2, bursts on a hit or after 70 ticks; reaches the ground | 5 on a hit, then 3 to all within 22 pixels |
| Piercing laser | 14 | 4 | 1 bolt, speed 9, through 3 targets | 8 |
| Canister shot (proposed) | 20 | 24 | 8 pellets over 52 degrees, speed 6.5, gone after 16 ticks (104 pixels) | 2 each |

The laser is far stronger than the browser game's (1.2 against the twin's 1), because there it was weaker than
the Fighter's gun and the owner's rule says the Battloid is very strong.

## 5. The gun format

`data/ship/guns.json`: a gun has `name` (as shown), `form`, and a block per mode with `every`, `cap` and
`bullets`, as in Phase D. A bullet has `from`, `velocity`, `damage` and `hit`, and now any of these:

| Field | Behavior | Meaning | Built |
|---|---|---|---|
| (several bullets with different `velocity`) | spread | A fan is written out as its bullets; no angle arithmetic at play time | Phase D |
| `ground: true` | ground attack | The bullet can hit a ground target in top-down; without it, it passes over | now |
| `pierce: N` | piercing (the laser) | Ends on its Nth target; each target is hurt once | now |
| `life: N` | short range, fuse | The bullet ends N ticks after firing | now |
| `blast: { "radius": R, "damage": D }` | blast | When the bullet ends on a target or by its `life`, every target whose box is within R of it takes D. Leaving the field is no blast | now |
| `sway: [pixels, ticks, start]` | wave | Added across its flight: `pixels` times the sine of a full turn every `ticks`, starting `start` of a turn in. Two bullets half a turn apart are a helix | now |
| `homing: { "turn": radians a tick, "speed": [start, top], "gain": a tick }` | homing | Turns toward the nearest target that can be hurt, asking the one target list; needs `life` | only if a homing gun is picked |
| gun block `beam: { "half_width": W, "damage": D, "every": N }` in place of `bullets` | beam | While fire is held, every N ticks each target in the column ahead of the ship takes D | only if a beam is picked |

A blast reaches ground targets only if its bullet has `ground`. Every fault in a gun's data is a sentence from
`SimData.problems`, as before, and one more check is added from the design: every enemy in a stage's timeline
can be hurt by some gun the hull carries in that mode (a ground enemy needs a `ground` bullet).

**Which gun is flown.** `hulls.json` lists each form's guns, first gun first. A flight has a **loadout**: one
gun per form. It is given to the simulation when it is built, written in `stage_start` (already three fields) and
kept in a recording as a fifth header line, `guns twin spread laser`. The journal version becomes 2.

## 6. The special, as it goes to the owner

Proposed (the design's): **a bomb**. On the press: every enemy bullet on the field is removed; every target on
the field that can be hurt takes 24 (six times a `fighter`'s hit points; a boss part that is still protected
takes none); the ship is invulnerable for 45 ticks; 45 ticks must pass before the next. **Two uses a mission**,
refilled at takeoff, none earned in flight. A press with none left plays the approved `denied` sound.

The browser game had thirteen specials. The CHIMERA's own were the cluster bomb (three bombs, each bursting
into eight fragments) and the gene shield (a five-second barrier); the bomb above is its Mega Crush. Passed
over for the first special: the cluster bomb (it can miss, which a last resort should not), the gene shield (it
saves the ship but clears nothing) and the thunder laser (a second gun more than an escape). More specials are
Phase L.

His page asks: this bomb or another; how many uses (1, 2 or 3); the damage; whether it makes the ship
invulnerable and for how long. Nothing of the special is built before he answers.

## 7. What is built, and in what order

**Not waiting on him:**

1. The damage scale; the Guardian and the Battloid with their first guns; `pierce`, `life`, `blast`, `sway`,
   `ground`; the armor plate; the loadout; the `armor` event; the fault checks.
2. A second proving stage, `fixture_ship`: a group to spread into, a line for the laser, one ground gun only the
   Guardian can reach, and one heavy target for the Battloid. Placeholder pictures the import already brought
   (`heavy`, `sam`). `fixture_min` stays as it is for the fast tests.
3. The drawing: the three forms' placeholder pictures; shots as blocks sized by their hit box and colored by
   form; a blast as a square ring; the form, its gun and the armor plate on the HUD; the approved `spread`,
   `laser` and `transform` sounds.
4. **Choosing guns with no hangar:** a plain loadout screen before the stage (up and down pick a form, left and
   right its gun, fire starts). It is scaffolding: Phase F's stage list replaces it. `--guns a,b,c` does the same
   for a bot flight.
5. The policy bot changes form by the role table: Guardian for a ground target or three or more targets,
   Battloid for a target of 16 hit points or more, otherwise Fighter.

**After his picks:** the three second guns (and `homing` or `beam` if picked), the special with its `special`
event and the bot's use of it at one shield, their sounds (a second gun borrows its form's first gun's sound
until he has chosen one on a sound page), the re-made recordings, the build.

## 8. Tests

- `test/unit/sim/`: each new bullet field (a pierced target is hurt once and the bolt ends on its Nth; `life`
  ends a bullet; a blast hurts everything in its radius and only there; a ground target ignores a bullet without
  `ground`; the sway curve); the plate (taken only as a Battloid, mends on its tick, a second hit costs a
  shield); the loadout; every new data fault; each shipped gun fired once gives the bullets its data says.
- `test/unit/test_game_data.gd`: the shipped data has no faults for every loadout; both stages' asset lists.
- `test/replays/`: `fixture_min` and `fixture_ship` on seeds 1 to 3 with the first guns, and after his picks
  `fixture_ship` with the second guns, so all six guns and the special are in a stored event list.
- `test/bots/`: the bot on `fixture_ship`, seeds 1 to 20; it must use all three forms.
- `test/unit/`: the loadout screen's choices; the recording's fifth line; HUD texts fit the font.

## 9. What this plan changes in the design's starting notes

- The design's "switch per form on the proving-ground list" arrives in Phase F with that list; until then the
  loadout screen is the switch.
- Damage numbers are doubled (section 1). The Phase D recordings change for that reason alone.
- "Armored" is one mending plate, not the browser game's rule (section 2).
- `beam` and `homing` are fixed as formats and built only if a picked gun uses them.

Nothing in the design's technical plan is changed.

## 10. The owner's answers (2026-12-04) and what they changed

His words are in `docs/decisions.md`. Gun pod for the Fighter; the canister shot for the Battloid, named the
shotgun; the bomb as proposed (2 uses, 24, safe for 45 ticks); the armor plate stands.

Changed from this plan:

- **The Guardian.** Not the bomb shot: every Guardian gun is a spread from the nose (straight) and each arm
  (diagonal, the angle the gun's). The second gun is the helix wave in that layout: three twisting pairs, the
  arms at 20 degrees, 6 shots of damage 1 at speed 6.5, wait 20, cap 12. The spread now fires from the same
  three places.
- **No ground targets in top-down** (his note on build 0B56BB6): the `ground` field of section 5 and the ground
  guns of `fixture_ship` are removed, and a top-down stage with a ground enemy is a data fault.
- **A hit shows and sounds; a change of form is animated** (his notes): tech design E17 and E18.
- **After build 1B680DD** (his notes): the gun pod is out and the vulcan is the Fighter's second gun (one round of
  damage 1 every 3 ticks, speed 7, `scatter` 0.07, cap 16); the spread's wait is 10; a shotgun pellet does 3 and
  lasts 20 ticks; the helix wave's wait is 16.
