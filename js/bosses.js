'use strict';
// Side-mission bosses: ground fortresses. At the end of an assault the scroll slows and a fortress
// several screens long rolls in with the ground: walls, towers, missile silos and elevator pits built
// into the earth. Fly its length and destroy every target on it: gun turrets, missile launchers, ship
// elevators (they lift planes up to take off), radar masts and reactor cores. Reach its far end with
// targets left and the ship loops around while the fortress comes round again, for as many passes as it
// takes. Each system's base adds a twist through its shield rule, and some rebuild a turret. Vertical
// boss fights are capital-ship flyovers (capital.js).
//
// The fortress is painted once by the shipyard (shipyard.js): FORT_H tall above the ground plus a
// FORT_DEEP footing (taller for FORT_TALL styles), as long as its galaxy's FORT_SIZE says. It lives in scroll coordinates (B.wx), so
// it stays locked to the terrain. It is scenery: shots and the ship pass over it, and only the targets
// on it take hits. The painter returns one slot per target (canvas coordinates; the ground is
// y = FORT_H). Turrets, launchers, elevators, radars and cores are drawn live on top.

const FORT_H = 120, FORT_DEEP = 6, FORT_BERM = 64;
const FORT_TALL = { helix: 214 };   // styles taller than FORT_H (the helix towers rise off the top of the screen)
const TURN_T = 72;   // the come-about: frames for the ship's 180-degree turn

// Size by galaxy (row 3 is the finale): length in px and how many targets of each kind.
const FORT_SIZE = [
  { len: 1272, turret: 6, launcher: 2, elevator: 1, radar: 1, core: 1 },
  { len: 1696, turret: 9, launcher: 3, elevator: 2, radar: 2, core: 1 },
  { len: 2120, turret: 12, launcher: 4, elevator: 3, radar: 2, core: 2 },
  { len: 2544, turret: 14, launcher: 5, elevator: 4, radar: 3, core: 2 },
];
// A layout's flavor reshapes the counts.
const BASE_LAYOUTS = {
  std: c => c,
  hive: c => ({ ...c, turret: c.turret - 2, elevator: c.elevator + 2 }),   // drone elevators, a core it shields itself
  twinCore: c => ({ ...c, turret: c.turret - 1, core: 2 }),                // two cores, one shielded at a time
};
const BASE_PART = {   // hit radius, base hp, points
  turret: { r: 8, hp: 12, pts: 1000 }, launcher: { r: 8, hp: 14, pts: 1000 }, elevator: { r: 10, hp: 16, pts: 1500 },
  radar: { r: 7, hp: 8, pts: 800 }, core: { r: 11, hp: 40, pts: 3000 },
};
const FORT_KINDS = ['turret', 'launcher', 'elevator', 'radar', 'core'];

// Reactions: parts whose loss changes the fight (Darius Twin, Strikers 1945). All pay points only.
// weak  = destroying a radar opens a sealed hatch under it for 8 seconds: one hit pops it (5,000)
// loose = a destroyed turret's gun breaks free and drifts at you; guns within 120 px of where it broke
//         off hold fire until it's shot down (1,500) or crashes
// Every boss with a radar also hides a bonus: destroy every turret before a radar, and that radar's
// wreck spills five gold chips (1,000 each) that hang in the air for 5 seconds.
const REACTIONS = {
  citadel: ['loose'], foundry: ['weak'], nest: ['weak'], helix: ['weak', 'loose'],      // fortress styles
  battleship: ['loose'], twin: ['loose'], destroyer: ['weak'], carrier: ['weak'],         // capital-ship styles
};
const HATCH_T = 480, LOOSE_T = 360;

// Second forms (Magellanic Cloud on, and the finale): the cores and a few inner guns stay sealed under
// armor until every other target is down; then the armor blows off and they open. Inner guns sit at
// these offsets from a core (fortress styles in canvas px; capital ships in the hull's frame).
const INNER_GUNS = {
  citadel: [[-26, -34], [26, -34], [0, -40]], foundry: [[-22, -24], [22, -24], [0, -32]],
  nest: [[-24, -16], [24, -16], [0, -26]], helix: [[0, -26], [0, 26], [0, -50]], capital: [[-22, 0], [22, 0], [0, -26]],
};

// Turret programs: fixed volleys on a cycle instead of random cooldowns, so a fight can be learned.
// T = cycle length in frames; steps = [frame in the cycle, action, argument]. Every part runs its cycle
// off its boss's clock, 8 frames later than the part before it along the hull, so a row of guns fires
// in a ripple. Difficulty (lvl) shortens the cycle and adds a round to aimed volleys, never randomness.
const PROGRAMS = {
  turret: { T: 300, steps: [[0, 'aim'], [120, 'fan']] },                     // an aimed pair, then a fixed fan
  launcher: { T: 240, steps: [[0, 'missile']] },
  core: { T: 220, steps: [[0, 'ring']] },                                    // each ring turned a step from the last
  spiral: { T: 240, steps: [0, 1, 2, 3, 4, 5].map(k => [k * 6, 'spiral', k]) },   // helix tower guns: a sweep down the left
  capBig: { T: 180, steps: [[0, 'aim', 3], [90, 'side']] },                  // capital ships: aimed, then a broadside
  capSmall: { T: 200, steps: [[0, 'aim', 1], [110, 'side']] },
};

// shield: 'turrets'    = cores shielded while any turret stands
//         'launch'     = core shielded while the elevators launch a swarm
//         'swapCore'   = one core shielded at a time, picked at random (like X-inactivation)
//         'swapTurret' = one turret on screen open at a time, in turn (like imprinting); cores as 'turrets'
const BOSSES = {
  bunker: { name: 'HISTONE BUNKER', style: 'citadel', layout: 'std', shield: 'turrets', launch: 'fighter', hp: 0.6,
    pal: { hull: '#6c7c5c', deck: '#4c5840', metal: '#a0ac90', trim: '#a83020' } },
  copier: { name: 'DNMT1 COPIER', style: 'foundry', layout: 'std', shield: 'turrets', launch: 'splitter', hp: 0.65,
    pal: { hull: '#4c8c8c', deck: '#2c5c64', metal: '#8cc4c0', trim: '#d8e0e8' },
    regrow: true, intro: 'MY COPIER REBUILDS WHAT YOU BREAK. DNMT1 NEVER FORGETS A PATTERN.' },
  queen: { name: 'HIVE NEST', style: 'nest', layout: 'hive', shield: 'launch', launch: 'drone', hp: 0.6,
    pal: { hull: '#8c7c40', deck: '#5c5030', metal: '#c0ac68', trim: '#e8c030' },
    intro: 'MY NEST. ITS DRONES WILL SWARM YOU WHILE THE CORE HIDES BEHIND THEM.' },
  xinact: { name: 'X-INACTIVATOR', style: 'citadel', layout: 'twinCore', shield: 'swapCore', launch: 'fighter', hp: 0.65,
    pal: { hull: '#9c5c3c', deck: '#6c3c2c', metal: '#c89c7c', trim: '#f0d0a0' },
    intro: 'TWO CORES, ONE SWITCHED OFF. WHICH ONE? EVEN I DO NOT KNOW.' },
  twins: { name: 'IMPRINT KEEP', style: 'foundry', layout: 'std', shield: 'swapTurret', launch: 'fighter', hp: 0.65,
    pal: { hull: '#4c64a8', deck: '#2c3c70', metal: '#98a8d8', trim: '#80d0f8' },
    intro: 'ONLY ONE PARENT GETS TO SPEAK AT A TIME. GUESS WHICH.' },
  // ---- Magellanic Cloud and Andromeda (tougher through hpMul in campaign.js) ----
  hdac: { name: 'HDAC FORTRESS', style: 'citadel', layout: 'std', shield: 'turrets', launch: 'fighter', hp: 0.7,
    pal: { hull: '#a08038', deck: '#6c5424', metal: '#d8c080', trim: '#f0e0a0' },
    intro: 'MY FORTRESS STRIPS ACETYL MARKS. CLOSED CHROMATIN, CLOSED SKIES.' },
  dnmt3: { name: 'DNMT3 FOUNDRY', style: 'foundry', layout: 'std', shield: 'turrets', launch: 'splitter', hp: 0.7,
    pal: { hull: '#3c7c9c', deck: '#24506c', metal: '#88c0d8', trim: '#f8f0c0' },
    regrow: true, intro: 'DNMT1 ONLY COPIES. MY FOUNDRY WRITES NEW MARKS FROM SCRATCH.' },
  remodeler: { name: 'THE REMODELER', style: 'nest', layout: 'hive', shield: 'launch', launch: 'drone', hp: 0.7,
    pal: { hull: '#4c8c4c', deck: '#2c5c34', metal: '#98c890', trim: '#d8f080' },
    intro: 'MY REMODELER SLIDES ITS ARMOR LIKE NUCLEOSOMES. NOTHING STAYS OPEN.' },
  ctcf: { name: 'CTCF BARRIER', style: 'citadel', layout: 'twinCore', shield: 'swapCore', launch: 'fighter', hp: 0.75,
    pal: { hull: '#5c6cb0', deck: '#384478', metal: '#a8b4e0', trim: '#f8d878' },
    intro: 'CTCF KEEPS ENHANCERS FROM THE WRONG GENES. MINE KEEPS YOU OUT.' },
  hp1: { name: 'HP1 BASTION', style: 'foundry', layout: 'std', shield: 'swapTurret', launch: 'splitter', hp: 0.75,
    pal: { hull: '#7c6c5c', deck: '#4c4038', metal: '#c0b098', trim: '#e84830' },
    intro: 'HP1 HOLDS HETEROCHROMATIN SHUT. MY BASTION HOLDS THIS WORLD THE SAME WAY.' },
  sirtuin: { name: 'SIRTUIN SPIRE', style: 'nest', layout: 'hive', shield: 'launch', launch: 'drone', hp: 0.75,
    pal: { hull: '#a0506c', deck: '#6c3048', metal: '#e098b0', trim: '#fce0a8' },
    regrow: true, intro: 'SIRTUINS RUN ON NAD+. MY SPIRE RUNS ON YOUR PATIENCE.' },
  citadel: { name: "VOSS'S CITADEL", style: 'helix', layout: 'std', shield: 'turrets', launch: 'methyl', hp: 1.1,
    pal: { hull: '#6c58a0', deck: '#403468', metal: '#a898d0', trim: '#e070d0' },
    regrow: true, fast: true, intro: 'MY CITADEL. EVERY WEAPON YOU HAVE SEEN, ALL AT ONCE.' },
};
const baseArt = {};   // baked once per boss, size and planet

// Hazard stripes (yellow and black diagonals) over a strip that is already built.
function fortStripes(S, M, x, y, w, h) {
  for (let yy = 0; yy < h; yy++) for (let xx = 0; xx < w; xx++) S.px(x + xx, y + yy, ((xx + yy) >> 2) & 1 ? M.black : M.yellow);
}
// A heap of broken concrete, armor and a bent girder on `base`, w wide: what a bay leaves when it falls.
function fortRubble(S, M, x0, w, base) {
  const r = YARD.rng(Math.round(x0) * 13 + 5);
  for (let k = 0; k < w / 3; k++) {
    const cw = 3 + Math.floor(r() * 7), ch = 2 + Math.floor(r() * 4), cx = x0 + Math.floor(r() * (w - cw));
    S.rect(cx, base - ch - Math.floor(r() * (10 - ch)) * (1 - Math.abs(cx + cw / 2 - x0 - w / 2) / w), cw, ch + 2,
      [M.wallL, M.wall, M.dark, M.armor][k % 4], 3 + (k & 1));
  }
  S.poly([[x0 + w * 0.25, base - 1], [x0 + w * 0.25 + 2, base - 1], [x0 + w * 0.65, base - 11], [x0 + w * 0.65 - 2, base - 11]], M.metal, 5);
  for (let k = 0; k < w / 4; k++) S.px(x0 + r() * w, base - r() * 9, M.scorch);
}
// The upper half of an ellipse standing on `base` (domes and cupolas: no bulge below the line).
function fortDome(S, x, base, rx, ry, m, l) {
  for (let y = 0; y <= ry; y++) { const w = Math.round(rx * Math.sqrt(1 - (y / (ry + 0.3)) ** 2)); S.rect(x - w, base - y, w * 2 + 1, 1, m, l); }
}
// A lattice radar mast on `base`, `h` tall.
function fortMast(S, M, x, base, h) {
  for (const s of [-1, 1]) S.poly([[x + s * 8, base], [x + s * 6, base], [x + s, base - h], [x, base - h]], M.metal, 3);
  for (let y = 8; y < h - 4; y += 8) { const k = 1 - y / h; S.rect(x - Math.round(7 * k), base - y, Math.round(14 * k) + 1, 1, M.metal, 3); }
}

// Fortress styles. Each paints the ground works along length L and returns, per bay, the target's slot
// [x, y] and the box [x, y, w, h] its structure stands in (canvas coordinates; bays = the target kind of
// each bay, left to right; bx(i) = the bay's center; R = seeded random). With `wreck` set, every bay's
// structure is painted as rubble instead (the same calls to R, so the rest comes out the same): the
// wreck sheet shows through a bay's box once its target falls. `stacks` are chimneys that smoke.
const BASE_STYLES = {
  // CITADEL: a curtain wall on an earth berm, buttresses and gun slits, towers for the turrets, silo
  // blocks for the launchers, elevator pits under gantries, lattice radar masts, and the keep with the
  // core behind armored glass.
  citadel(S, M, L, bays, bx, R, wreck) {
    const G = FORT_H, top = G - 40, x0 = FORT_BERM - 6, x1 = L - FORT_BERM + 6;
    S.rect(0, G, L, FORT_DEEP, M.dark, 1);                                                  // footing
    S.poly([[-2, G], [FORT_BERM + 2, top + 6], [FORT_BERM + 10, top + 6], [FORT_BERM + 10, G]], M.dirt, 1);
    S.poly([[L + 2, G], [L - FORT_BERM - 2, top + 6], [L - FORT_BERM - 10, top + 6], [L - FORT_BERM - 10, G]], M.dirt, 1);
    S.rect(x0, top, x1 - x0, G - top, M.wall, 2);                                           // the curtain wall
    for (let x = x0; x < x1 - 6; x += 12) S.rect(x, top - 5, 7, 5, M.wall, 2);               // crenels
    YARD.modules(S, x0 + 4, top + 12, x1 - x0 - 8, 16, M.wall, M.mod, 3, R.seed, 8, 0.2);
    YARD.plates(S, x0, top, x1 - x0, G - top, M.wall, M.wallL, M.seam, 24, 10, R.seed + 1);
    for (let x = x0 + 24; x < x1 - 20; x += 48) {                                           // buttresses
      S.poly([[x - 6, top + 10], [x + 6, top + 10], [x + 10, G], [x - 10, G]], M.wallL, 3);
      S.rect(x - 1, top + 16, 2, 6, M.black);
    }
    S.rect(x0, top + 4, x1 - x0, 2, M.trim);                                                // trim band
    YARD.windows(S, x0 + 8, top + 26, x1 - x0 - 16, 9, M.black, 2, 4);                      // gun slits
    S.rect(x0, G - 6, x1 - x0, 6, M.dark, 3);                                               // plinth
    fortStripes(S, M, x0, G - 6, x1 - x0, 2);
    const out = bays.map((kind, i) => {
      const x = bx(i);
      if (kind === 'turret') {   // a tower with the gun on its roof
        const h = 22 + Math.floor(R() * 4) * 8, box = [x - 16, top - h - 8, 32, h + 12];
        if (wreck) { fortRubble(S, M, x - 16, 32, top + 1); return { slot: [x, top - h - 8], box }; }
        S.rect(x - 15, top - h, 30, h + 4, M.wallL, 3);
        S.rect(x - 12, top - h - 6, 24, 7, M.armor, 4);
        S.rect(x - 1, top - h + 6, 2, 5, M.black);
        YARD.windows(S, x - 11, top - h + 14, 22, 6, M.lamp, 2, 1);
        S.rect(x - 15, top - h + 1, 30, 1, M.trim);
        return { slot: [x, top - h - 8], box };
      }
      if (kind === 'launcher') {   // a silo block with its hatches
        const box = [x - 19, top - 16, 38, 20];
        if (wreck) { fortRubble(S, M, x - 19, 38, top + 1); return { slot: [x, top - 14], box }; }
        S.rect(x - 18, top - 12, 36, 14, M.armor, 3);
        for (let k = -12; k <= 8; k += 10) S.rect(x + k, top - 9, 6, 6, M.black);
        fortStripes(S, M, x - 18, top - 12, 36, 2);
        return { slot: [x, top - 14], box };
      }
      if (kind === 'elevator') {   // a pit cut into the wall walk, under a lifting gantry
        const box = [x - 18, top - 30, 37, 34];
        S.rect(x - 15, top - 2, 30, 12, M.black, 2);
        if (wreck) { fortRubble(S, M, x - 18, 37, top + 2); return { slot: [x, top - 2], box }; }
        for (const s of [-1, 1]) S.rect(x + s * 16 - 1, top - 26, 3, 28, M.metal, 4);
        S.rect(x - 17, top - 28, 35, 3, M.metal, 4);
        fortStripes(S, M, x - 17, top - 28, 35, 1);
        return { slot: [x, top - 2], box };
      }
      if (kind === 'radar') {   // a lattice mast
        const box = [x - 10, top - 44, 21, 48];
        if (wreck) fortRubble(S, M, x - 10, 21, top + 1); else fortMast(S, M, x, top, 40);
        return { slot: [x, top - 44], box };
      }
      // core: the keep, the core behind armored glass
      const box = [x - 35, top - 53, 70, 57];
      if (wreck) { fortRubble(S, M, x - 35, 70, top + 1); S.disc(x, top - 6, 8, M.black, 4); return { slot: [x, top - 22], box }; }
      S.rect(x - 30, top - 44, 60, 48, M.wallL, 4);
      S.rect(x - 34, top - 50, 14, 54, M.armor, 5); S.rect(x + 20, top - 50, 14, 54, M.armor, 5);
      S.rect(x - 22, top - 52, 44, 8, M.armor, 5);
      S.disc(x, top - 22, 15, M.armor, 5); S.disc(x, top - 22, 13, M.black);
      YARD.windows(S, x - 32, top - 40, 10, 4, M.lamp, 2, 1); YARD.windows(S, x + 22, top - 40, 10, 4, M.lamp, 2, 1);
      S.rect(x - 34, top - 50, 68, 1, M.trim);
      return { slot: [x, top - 22], box };
    });
    for (let x = x0 + 30; x < x1; x += 50 + Math.floor(R() * 40)) S.disc(x, top + 10 + R() * 20, 1 + R() * 1.5, M.scorch);   // scorch marks
    return { out, stacks: [] };
  },

  // FOUNDRY: a long low works half-buried behind an earth bank: sawtooth roofs, gun slits, a conveyor
  // gantry, smokestacks; pillboxes for the turrets, the core in a reactor hall by a cooling tower.
  foundry(S, M, L, bays, bx, R, wreck) {
    const G = FORT_H, top = G - 30, x0 = FORT_BERM - 6, x1 = L - FORT_BERM + 6;
    S.rect(0, G, L, FORT_DEEP, M.dark, 1);
    S.poly([[-2, G], [FORT_BERM + 4, top + 8], [FORT_BERM + 12, top + 8], [FORT_BERM + 12, G]], M.dirt, 1);
    S.poly([[L + 2, G], [L - FORT_BERM - 4, top + 8], [L - FORT_BERM - 12, top + 8], [L - FORT_BERM - 12, G]], M.dirt, 1);
    S.rect(x0, top, x1 - x0, G - top, M.wall, 2);                                           // the works
    for (let x = x0; x < x1 - 24; x += 24) {                                                // sawtooth roof lights
      S.poly([[x, top], [x + 18, top - 9], [x + 18, top]], M.wall, 2);
      S.rect(x + 18, top - 9, 2, 9, M.lamp, 2);
    }
    YARD.modules(S, x0 + 4, top + 4, x1 - x0 - 8, 12, M.wall, M.mod, 3, R.seed, 8, 0.25);
    YARD.plates(S, x0, top, x1 - x0, G - top, M.wall, M.wallL, M.seam, 20, 8, R.seed + 1);
    S.rect(x0, top + 1, x1 - x0, 1, M.trim);
    YARD.windows(S, x0 + 6, top + 18, x1 - x0 - 12, 7, M.black, 3, 2);                      // gun slits
    for (let x = x0; x < x1; x += 2) S.rect(x, G - 10 - Math.round(3 + 2 * Math.sin(x * 0.09) + 2 * Math.sin(x * 0.023)), 2, 12, M.dirt, 3);   // the earth bank
    for (let x = x0 + 40; x < x1 - 40; x += 70) S.rect(x - 1, top - 34, 2, 34, M.metal, 3);  // gantry legs
    S.rect(x0 + 40, top - 36, x1 - x0 - 80, 2, M.metal, 3);                                 // conveyor gantry
    S.rect(x0 + 40, top - 30, x1 - x0 - 80, 1, M.metal, 3);
    for (let x = x0 + 44; x < x1 - 44; x += 8) S.poly([[x, top - 30], [x + 1, top - 30], [x + 5, top - 34], [x + 4, top - 34]], M.metal, 3);
    const stacks = [];
    const out = bays.map((kind, i) => {
      const x = bx(i);
      if (kind === 'turret') {   // a pillbox dome on the roof
        const box = [x - 16, top - 22, 32, 24];
        if (wreck) { fortRubble(S, M, x - 16, 32, top + 1); return { slot: [x, top - 16], box }; }
        fortDome(S, x, top, 15, 14, M.armor, 4); S.rect(x - 15, top, 31, 3, M.dark, 4);
        S.rect(x - 8, top - 6, 16, 2, M.black);
        return { slot: [x, top - 16], box };
      }
      if (kind === 'launcher') {   // a missile shed with its roof hatches
        const box = [x - 19, top - 16, 38, 18];
        if (wreck) { fortRubble(S, M, x - 19, 38, top + 1); return { slot: [x, top - 14], box }; }
        S.rect(x - 18, top - 12, 36, 14, M.armor, 3);
        for (let k = -12; k <= 8; k += 10) S.rect(x + k, top - 9, 6, 6, M.black);
        fortStripes(S, M, x - 18, top - 12, 36, 2);
        return { slot: [x, top - 14], box };
      }
      if (kind === 'elevator') {   // a lift pit under a crane
        const box = [x - 18, top - 32, 40, 34];
        S.rect(x - 15, top - 2, 30, 12, M.black, 2);
        fortStripes(S, M, x - 17, top - 4, 34, 2);
        if (wreck) { fortRubble(S, M, x - 18, 40, top - 3); return { slot: [x, top - 2], box }; }
        S.rect(x + 14, top - 30, 3, 28, M.metal, 4); S.rect(x - 12, top - 30, 32, 3, M.metal, 4);
        S.rect(x - 11, top - 27, 1, 8, M.dark, 4);
        return { slot: [x, top - 2], box };
      }
      if (kind === 'radar') {
        const box = [x - 10, top - 40, 21, 42];
        if (wreck) fortRubble(S, M, x - 10, 21, top + 1); else fortMast(S, M, x, top, 36);
        return { slot: [x, top - 40], box };
      }
      // core: the reactor hall and its cooling tower
      const box = [x - 36, top - 52, 92, 54];
      if (wreck) { fortRubble(S, M, x - 36, 92, top + 1); return { slot: [x, top - 18], box }; }
      S.rect(x - 32, top - 36, 64, 38, M.wallL, 4);
      S.poly([[x - 34, top - 36], [x, top - 46], [x + 34, top - 36]], M.armor, 4);
      S.disc(x, top - 18, 14, M.armor, 5); S.disc(x, top - 18, 12, M.black);
      YARD.windows(S, x - 30, top - 32, 60, 6, M.lamp, 2, 1);
      const cx = x + 44, pts = [];                                                           // the cooling tower
      for (let k = 0; k <= 10; k++) { const y = top - k * 5; pts.push([cx - 12 + 4 * Math.sin(k / 10 * Math.PI), y]); }
      S.poly([...pts, ...pts.slice().reverse().map(([px, py]) => [2 * cx - px, py])], M.wallL, 3);
      S.rect(cx - 9, top - 50, 18, 2, M.trim);
      stacks.push([cx, top - 52]);
      return { slot: [x, top - 18], box };
    });
    for (let i = 0; i + 1 < bays.length; i += 3) {                                          // smokestacks between bays
      const x = Math.round((bx(i) + bx(i + 1)) / 2), h = 46 + Math.floor(R() * 3) * 6;
      if (wreck) continue;
      S.rect(x - 3, top - h, 7, h, M.wallL, 3);
      for (let y = top - h + 4; y < top - 6; y += 10) S.rect(x - 3, y, 7, 2, M.trim);
      stacks.push([x, top - h]);
    }
    for (let x = x0 + 30; x < x1; x += 50 + Math.floor(R() * 40)) S.disc(x, top + 8 + R() * 10, 1 + R() * 1.5, M.scorch);
    return { out, stacks };
  },

  // NEST: hangar domes dug into a long hillside, armored cupolas for the turrets, launch rails for the
  // launchers, elevators inside domes with blast doors, and the reactor dome buried in the hill.
  nest(S, M, L, bays, bx, R, wreck) {
    const G = FORT_H, x0 = FORT_BERM - 20, x1 = L - FORT_BERM + 20;
    const edge = x => Math.min(1, (x - x0) / 70, (x1 - x) / 70);
    const hill = x => Math.round(Math.max(0, edge(x)) * (34 + 10 * Math.sin(x * 0.011) + 6 * Math.sin(x * 0.037)));
    S.rect(0, G, L, FORT_DEEP, M.dark, 1);
    for (let x = x0; x < x1; x++) { const h = hill(x); if (h > 0) S.rect(x, G - h, 1, h, M.dirt, 2); }   // the hill
    for (let x = x0; x < x1; x += 3) S.px(x, G - hill(x) + 3 + ((x >> 2) % 3), M.dirtD);    // strata
    for (let x = x0; x < x1; x += 5) S.px(x, G - hill(x) + 9 + ((x >> 3) % 4), M.dirtD);
    for (let x = x0 + 100; x < x1 - 100; x += 140) {                                        // concrete revetments in the slope
      const h = hill(x) - 10;
      S.rect(x - 14, G - h, 28, h, M.wall, 3); S.rect(x - 10, G - h + 6, 20, 6, M.black);
    }
    const out = bays.map((kind, i) => {
      const x = bx(i), g = G - hill(x);
      if (kind === 'turret') {   // an armored cupola on a concrete collar
        const box = [x - 15, g - 22, 30, 24];
        if (wreck) { fortRubble(S, M, x - 15, 30, g + 1); return { slot: [x, g - 16], box }; }
        S.rect(x - 14, g - 6, 28, 8, M.wall, 3);
        fortDome(S, x, g - 6, 11, 10, M.armor, 4); S.rect(x - 11, g - 6, 23, 1, M.trim);
        return { slot: [x, g - 16], box };
      }
      if (kind === 'launcher') {   // a launch rail on a pad
        const box = [x - 19, g - 30, 40, 32];
        if (wreck) { fortRubble(S, M, x - 19, 40, g + 1); return { slot: [x, g - 10], box }; }
        S.rect(x - 18, g - 6, 36, 8, M.wall, 3);
        for (const d of [0, 4]) S.poly([[x - 10, g - 6 - d], [x - 8, g - 6 - d], [x + 18, g - 28 - d], [x + 16, g - 28 - d]], M.metal, 4);
        fortStripes(S, M, x - 18, g - 6, 36, 2);
        return { slot: [x, g - 10], box };
      }
      if (kind === 'elevator') {   // a hangar dome with blast doors, its lift on the roof
        const box = [x - 24, g - 30, 48, 32];
        if (wreck) { fortRubble(S, M, x - 24, 48, g + 1); S.rect(x - 10, g - 8, 20, 8, M.black, 4); return { slot: [x, g - 26], box }; }
        fortDome(S, x, g, 23, 26, M.wall, 3);
        S.rect(x - 10, g - 14, 20, 14, M.black, 3);
        for (let k = -8; k <= 6; k += 4) S.rect(x + k, g - 14, 1, 14, M.dark, 3);            // the blast door's ribs
        fortStripes(S, M, x - 12, g - 16, 24, 2);
        S.rect(x - 14, g - 26, 28, 2, M.black, 3);
        return { slot: [x, g - 26], box };
      }
      if (kind === 'radar') {
        const box = [x - 10, g - 40, 21, 42];
        if (wreck) fortRubble(S, M, x - 10, 21, g + 1); else fortMast(S, M, x, g, 36);
        return { slot: [x, g - 40], box };
      }
      // core: the reactor dome, half buried in the hill
      const box = [x - 42, g - 42, 84, 44];
      if (wreck) { fortRubble(S, M, x - 42, 84, g + 1); S.disc(x, g - 4, 10, M.black, 4); return { slot: [x, g - 20], box }; }
      fortDome(S, x, g, 40, 40, M.armor, 3);
      fortDome(S, x, g, 34, 34, M.wallL, 4);
      for (let k = -30; k <= 30; k += 10) S.rect(x + k, g - Math.round(Math.sqrt(Math.max(0, 34 * 34 - k * k))), 1, 6, M.trim);
      S.disc(x, g - 20, 14, M.armor, 5); S.disc(x, g - 20, 12, M.black);
      return { slot: [x, g - 20], box };
    });
    for (let x = x0 + 40; x < x1 - 40; x += 40 + Math.floor(R() * 40)) S.disc(x, G - hill(x) + 6 + R() * 8, 1 + R(), M.scorch);
    return { out, stacks: [] };
  },

  // HELIX (Voss's Citadel): a low armored base with four double-helix towers rising off the top of the
  // screen. The two sugar-phosphate strands twist round each other (the front one drawn higher), joined by
  // base-pair rungs in the four base colors; turrets ride the rungs and the cores are histone spools with
  // the DNA wound round them. The rest of the guns, the silos, elevators and masts stand on the base.
  helix(S, M, L, bays, bx, R, wreck) {
    const G = S.h - FORT_DEEP, top = G - 26, x0 = FORT_BERM - 6, x1 = L - FORT_BERM + 6;
    S.rect(0, G, L, FORT_DEEP, M.dark, 1);
    S.poly([[-2, G], [FORT_BERM + 2, top + 4], [FORT_BERM + 10, top + 4], [FORT_BERM + 10, G]], M.dirt, 1);
    S.poly([[L + 2, G], [L - FORT_BERM - 2, top + 4], [L - FORT_BERM - 10, top + 4], [L - FORT_BERM - 10, G]], M.dirt, 1);
    S.rect(x0, top, x1 - x0, G - top, M.wall, 2);
    YARD.modules(S, x0 + 4, top + 6, x1 - x0 - 8, 12, M.wall, M.mod, 3, R.seed, 8, 0.25);
    YARD.plates(S, x0, top, x1 - x0, G - top, M.wall, M.wallL, M.seam, 22, 8, R.seed + 1);
    S.rect(x0, top + 2, x1 - x0, 2, M.trim);
    YARD.windows(S, x0 + 6, top + 14, x1 - x0 - 12, 8, M.lamp, 3, 2);
    S.rect(x0, G - 5, x1 - x0, 5, M.dark, 3);
    fortStripes(S, M, x0, G - 5, x1 - x0, 2);
    const towers = [0.16, 0.39, 0.61, 0.84].map(f => Math.round(L * f)), A = 18, k = 0.055;
    const pair = [M.lamp, M.trim, M.yellow, M.armor];   // the four bases, as rung colors
    for (const cx of towers) {
      S.rect(cx - 30, top - 14, 60, 16, M.armor, 3);                                          // the tower's footing
      fortStripes(S, M, cx - 30, top - 14, 60, 2);
      S.rect(cx - 2, 0, 5, top - 14, M.dark, 2);                                              // the support mast behind
      for (let y = 0; y < top - 14; y++) {
        const a = y * k + cx, s1 = Math.sin(a), s2 = Math.sin(a + Math.PI);
        if (y % 8 === 4) S.rect(cx + Math.min(s1, s2) * A, y, Math.abs(s1 - s2) * A + 1, 2, pair[(y >> 3) % 4], 4);   // base pairs
        for (const [s, front] of [[s1, Math.cos(a) > 0], [s2, Math.cos(a) < 0]]) S.rect(cx + s * A - 2, y, 5, 1, front ? M.metal : M.wall, front ? 6 : 3);
      }
    }
    const near = x => towers.some(t => Math.abs(t - x) < 40), place = x => { while (near(x)) x += 12; return Math.min(x, x1 - 24); };
    let ti = 0, ci = 0;
    const out = bays.map((kind, i) => {
      if (kind === 'turret' && ti < 8) {   // two turrets on each tower's rungs
        const cx = towers[ti >> 1], y = (ti & 1 ? 120 : 58) + (ti >> 1) * 6, box = [cx - 16, y - 12, 32, 24];
        ti++;
        if (wreck) { S.disc(cx, y, 7, M.black, 5); for (let j = 0; j < 6; j++) S.px(cx + (j * 7) % 16 - 8, y + (j * 5) % 12 - 6, M.scorch); }
        else S.rect(cx - 12, y + 3, 24, 3, M.armor, 5);
        return { slot: [cx, y], box, fall: false };
      }
      if (kind === 'core') {   // a histone spool on the second and third towers
        const cx = towers[1 + (ci++ % 2)], y = 90, box = [cx - 20, y - 20, 40, 40];
        if (wreck) { S.disc(cx, y, 12, M.black, 5); S.disc(cx, y, 6, M.scorch, 5); }
        else { S.disc(cx, y, 17, M.armor, 5); S.disc(cx, y, 14, M.black, 5); }
        return { slot: [cx, y], box, fall: false };
      }
      const x = place(bx(i));
      if (kind === 'turret') {
        const h = 10 + Math.floor(R() * 3) * 6, box = [x - 14, top - h - 8, 28, h + 12];
        if (wreck) { fortRubble(S, M, x - 14, 28, top + 1); return { slot: [x, top - h - 8], box }; }
        S.rect(x - 13, top - h, 26, h + 2, M.wallL, 3); S.rect(x - 10, top - h - 6, 20, 7, M.armor, 4);
        S.rect(x - 13, top - h + 1, 26, 1, M.trim);
        return { slot: [x, top - h - 8], box };
      }
      if (kind === 'launcher') {
        const box = [x - 19, top - 16, 38, 20];
        if (wreck) { fortRubble(S, M, x - 19, 38, top + 1); return { slot: [x, top - 14], box }; }
        S.rect(x - 18, top - 12, 36, 14, M.armor, 3);
        for (let j = -12; j <= 8; j += 10) S.rect(x + j, top - 9, 6, 6, M.black);
        fortStripes(S, M, x - 18, top - 12, 36, 2);
        return { slot: [x, top - 14], box };
      }
      if (kind === 'elevator') {
        const box = [x - 18, top - 30, 37, 34];
        S.rect(x - 15, top - 2, 30, 12, M.black, 2);
        if (wreck) { fortRubble(S, M, x - 18, 37, top + 2); return { slot: [x, top - 2], box }; }
        for (const s of [-1, 1]) S.rect(x + s * 16 - 1, top - 26, 3, 28, M.metal, 4);
        S.rect(x - 17, top - 28, 35, 3, M.metal, 4);
        fortStripes(S, M, x - 17, top - 28, 35, 1);
        return { slot: [x, top - 2], box };
      }
      const box = [x - 10, top - 44, 21, 48];   // radar
      if (wreck) fortRubble(S, M, x - 10, 21, top + 1); else fortMast(S, M, x, top, 40);
      return { slot: [x, top - 44], box };
    });
    return { out, stacks: [], towers };
  },
};

Object.assign(Game, {
  // Which FORT_SIZE row: the galaxy, or the finale's own row.
  fortRow(def) { return def.style === 'helix' ? 3 : Math.min(2, this.systemDef().galIndex); },

  // The fortress's bays, left to right: each kind spread evenly over the length.
  fortBays(counts) {
    const items = [];
    FORT_KINDS.forEach((k, j) => { for (let i = 0; i < counts[k]; i++) items.push({ k, f: (i + 0.5) / counts[k] + j * 0.001 }); });
    return items.sort((a, b) => a.f - b.f).map(o => o.k);
  },

  bossArt(id) {
    const def = BOSSES[id], row = this.fortRow(def), dirt = this.planetSky()[2], key = id + '/' + row + '/' + dirt;
    if (baseArt[key]) return baseArt[key];
    const size = FORT_SIZE[row], L = size.len, bays = this.fortBays(BASE_LAYOUTS[def.layout](size));
    const pal = def.pal, FH = FORT_TALL[def.style] || FORT_H, S = YARD.sheet(L, FH + FORT_DEEP);
    const concrete = SNES.mix(pal.hull, '#8c8a80', 0.55);
    const M = {
      wall: S.mat(concrete), wallL: S.mat(SNES.mix(concrete, '#ffffff', 0.12)), seam: S.mat(concrete, { base: 1 }),
      armor: S.mat(pal.metal), metal: S.mat(SNES.mix(pal.metal, '#808080', 0.35)), trim: S.mat(pal.trim),
      dark: S.mat(SNES.mix(pal.deck, '#000000', 0.4)), dirt: S.mat(dirt),
      black: S.mat('#080810', { flat: true }), lamp: S.mat('#f8e070', { flat: true }),
      yellow: S.mat('#e8b820', { flat: true }), scorch: S.mat('#201810', { flat: true }), dirtD: S.mat(SNES.mix(dirt, '#000000', 0.3)),
    };
    M.mod = { metal: S.mat(SNES.mix(pal.metal, concrete, 0.5)), light: S.mat(pal.metal), dark: M.dark, black: M.black };
    const seed = [...id].reduce((s, c) => (s * 31 + c.charCodeAt(0)) >>> 0, 7);
    const gap = (L - 2 * FORT_BERM - 40) / bays.length, bx = i => Math.round(FORT_BERM + 20 + (i + 0.5) * gap);
    const paint = (sheet, wreck) => {   // the same seed twice: the wreck differs only inside the bays
      const R = YARD.rng(seed); R.seed = seed % 97;
      return (BASE_STYLES[def.style] || BASE_STYLES.citadel)(sheet, M, L, bays, bx, R, wreck);
    };
    const { out, stacks, towers = [] } = paint(S, false), hull = S.bake({ shadow: 3 });
    const S2 = YARD.sheet(L, FH + FORT_DEEP);
    S2.mats.push(...S.mats.slice(1));   // same materials, same ids
    paint(S2, true);
    const wreck = S2.bake({ shadow: 3 });
    // live parts: a gun housing, its barrels (pivoting on the image center, pointing left)
    const T = YARD.sheet(20, 10), tm = T.mat(pal.metal), td = T.mat(SNES.mix(pal.deck, '#000000', 0.3));
    T.poly([[2, 9], [4, 3], [8, 1], [14, 1], [18, 4], [19, 9]], tm, 1); T.rect(6, 4, 9, 1, td);
    const Bs = YARD.sheet(31, 5), bm = Bs.mat(SNES.mix(pal.deck, '#000000', 0.2));
    Bs.rect(1, 0, 15, 2, bm, 1); Bs.rect(3, 3, 13, 2, bm, 1);
    return (baseArt[key] = { hull, wreck, h: FH, len: L, bays, out, stacks, towers, housing: T.bake({ shadow: 1 }), barrels: Bs.bake({ shadow: 0 }) });
  },

  makeBoss(id) {
    const def = BOSSES[id], art = this.bossArt(id);
    const m = def.hp * (1 + Math.max(0, this.stage - 3) * 0.05) * this.hpMul();   // gentle growth with progress
    const parts = art.bays.map((kind, i) => {
      const [x, y] = art.out[i].slot, P = BASE_PART[kind], hp = Math.max(1, Math.round(P.hp * m));
      const prog = kind === 'turret' && art.out[i].fall === false ? 'spiral' : PROGRAMS[kind] ? kind : null;
      return { kind, prog, idx: i, sx: x, sy: y - art.h, box: art.out[i].box, fall: art.out[i].fall !== false, id: kind + i, r: P.r, hp, max: hp, dead: false, x: W + 99, y: 0,
        cd: randi(60, 140), flash: 0, shielded: false, aim: Math.PI, lift: 0, fallT: 0, fallDir: 1 };
    });
    this.lastBossName = def.name;
    const row = this.fortRow(def);
    if (row >= 1) this.sealForm2(parts, row === 1 ? 2 : 3, (c, [dx, dy]) => {   // inner guns, from the Magellanic Cloud on
      const P = BASE_PART.turret, hp = Math.max(1, Math.round(P.hp * m));
      return { kind: 'turret', prog: 'turret', idx: c.idx, sx: c.sx + dx, sy: c.sy + dy, box: null, fall: false, id: 'inner' + c.idx + dx,
        r: P.r, hp, max: hp, dead: false, x: W + 99, y: 0, cd: 0, flash: 0, shielded: false, aim: Math.PI, lift: 0, fallT: 0, fallDir: 1 };
    }, INNER_GUNS[def.style] || INNER_GUNS.citadel);
    const bonus = [];
    if (REACTIONS[def.style].includes('weak')) for (const q of parts) if (q.kind === 'radar') this.addHatch(bonus, q,
      () => [q.x, SIDE_GROUND - art.h + q.box[1] + q.box[3] + 6]);   // in the wall under the mast
    return {
      bonus, id, def, art, len: art.len, wx: this.scroll + W + 8, x: W + 8, pass: 1, phase: 'pass', pt: 0, t: 0, dying: 0,
      said: false, parts, beamCd: 150, beamT: 0, beamAng: 0, beamDir: 1, phase2: false,
      swapT: 300, open: 0, shieldT: 0, regrow: null, regrew: false, clock: 0,
      form: parts.some(q => q.sealed) ? 1 : 2, forkT: 0,
    };
  },

  // Run a part's program: does its cycle reach a step this frame? Then `act(step, cycle)`.
  runProgram(q, clock, lvl, act) {
    const P = PROGRAMS[q.prog], T = Math.round(P.T * (1 - 0.09 * lvl)), t = clock - q.idx * 8;
    if (t < 0) return;
    const at = t % T, cycle = Math.floor(t / T);
    for (const st of P.steps) if (Math.round(st[0] * T / P.T) === at) act(st, cycle);
  },

  // A fortress part's program step.
  fortAct(q, [, act, k], cycle, lvl) {
    const sp = 1.7 + lvl * 0.15;
    if (q.kind === 'turret' && this.heldFire(this.boss, q)) return;
    if (act === 'aim' && !q.shielded) this.spreadShot(q.x + Math.cos(q.aim) * 14, q.y + Math.sin(q.aim) * 14, lvl >= 2 ? 3 : 2, 0.3, sp);
    else if (act === 'fan' && !q.shielded) {   // a fixed 3-way fan: up and to the left, then straight up, by turns
      const a = cycle & 1 ? -Math.PI / 2 : -Math.PI * 0.75;
      for (let i = -1; i <= 1; i++) if (!(this.empT > 0)) this.eShot(q.x, q.y - 4, Math.cos(a + i * 0.35) * sp * 0.85, Math.sin(a + i * 0.35) * sp * 0.85);
    } else if (act === 'missile') { this.spreadShot(q.x, q.y - 6, 3, 0.35, 1.1 + lvl * 0.1); Sound.sfx('missile'); }
    else if (act === 'ring') this.ringShot(q.x, q.y, q.shielded ? 6 : 8, 1.2 + lvl * 0.1, cycle * 0.2);
    else if (act === 'spiral' && !q.shielded && !(this.empT > 0)) {   // one round of a sweep from up-left to down-left
      const a = Math.PI - 0.9 + k * 0.36;
      this.eShot(q.x - 6, q.y, Math.cos(a) * 1.5, Math.sin(a) * 1.5);
    }
  },

  // Seal the cores for a second form and add n inner guns round them (made by `gun(core, offset)`).
  sealForm2(parts, n, gun, offs) {
    const cores = parts.filter(q => q.kind === 'core');
    for (const q of cores) q.sealed = true;
    for (let i = 0; i < n; i++) {
      const g = gun(cores[i % cores.length], offs[Math.floor(i / cores.length) % offs.length]);
      g.sealed = true; g.inner = true;
      parts.push(g);
    }
  },
  // Everything but the sealed second form is down: the armor blows off and the form opens.
  openForm2(B, parts) {
    B.form = 2; B.forkT = 60;
    for (const q of parts) if (q.sealed) {
      q.sealed = false; q.rise = 40;
      this.explode(q.x, q.y, 12, [C.lgray, C.gray, C.white]);
      if (q.kind === 'core' && this.onScreen(q, -8)) this.ringShot(q.x, q.y, 16, 1.1, 0);   // scripted: the reveal volley
    }
    if (this.boss === B) for (let x = 0; x < W; x += 30) this.dust(x, SIDE_GROUND - 8, 30);   // the outer walls crumble
    this.punch(3);
    this.popup(CX, 70, 'SECOND FORM!', C.pink);
    Sound.sfx('boom'); Sound.sfx('charge');
  },

  bossTurrets() { return this.boss.parts.filter(q => q.kind === 'turret'); },
  bossLeft() { return this.boss.parts.filter(q => !q.dead).length; },
  onScreen(q, m = 0) { return q.x > -m && q.x < W + m; },
  // The targets that can be hit right now: alive and on screen, during a pass.
  bossLive() {
    const B = this.boss;
    return !B || B.dying || B.phase !== 'pass' ? [] : B.parts.filter(q => !q.dead && !q.sealed && this.onScreen(q, 8));
  },

  // The core the beam fires from: the first one on screen that is alive and open.
  beamCore() {
    const cores = this.bossCores().filter(q => !q.dead && !q.sealed && q.x > 60 && q.x < W - 8);
    return cores.find(q => !q.shielded) || cores[0];
  },

  // Beam origin and direction for the core's sweeping silencer beam (it fires left).
  bossBeamRay() {
    const B = this.boss, core = this.beamCore();
    return { x: core.x - 8, y: core.y, dx: -Math.cos(B.beamAng), dy: Math.sin(B.beamAng) };
  },

  // Which parts are shielded right now, following the base's shield rule.
  updateBossShields() {
    const B = this.boss, rule = B.def.shield;
    const turrets = this.bossTurrets(), cores = this.bossCores();
    const turretsUp = turrets.some(q => !q.dead);
    if (rule === 'swapCore') {
      const live = cores.filter(q => !q.dead);
      if (--B.swapT <= 0) { B.swapT = randi(200, 330); B.open = Math.random() < 0.5 ? 0 : 1; Sound.sfx('charge'); }
      cores.forEach((q, i) => { q.shielded = live.length > 1 && i !== B.open; });
      return;
    }
    const seen = turrets.filter(q => !q.dead && !q.sealed && this.onScreen(q));   // the turn passes among the guns you can see
    if (rule === 'swapTurret' && seen.length > 1) {
      if (--B.swapT <= 0) { B.swapT = 240; B.open = (B.open + 1) % seen.length; Sound.sfx('charge'); }
      turrets.forEach(q => { q.shielded = !q.dead && seen.indexOf(q) !== B.open % seen.length; });
    } else turrets.forEach(q => { q.shielded = false; });
    if (rule === 'launch') { for (const q of cores) q.shielded = B.shieldT > 0; return; }
    for (const q of cores) q.shielded = turretsUp;
  },

  updateBoss() {
    const B = this.boss, p = this.player, def = B.def;
    B.t++;
    B.x = Math.round(B.wx - this.scroll);
    for (const pt of B.parts) {
      if (pt.flash > 0) pt.flash--;
      if (pt.fallT > 0) pt.fallT--;
      if (pt.rise > 0) pt.rise--;
      pt.x = B.x + (B.flip ? B.len - pt.sx : pt.sx); pt.y = SIDE_GROUND + pt.sy;   // a return pass meets it from the other end
      if (pt.kind === 'turret' && p.alive) pt.aim += clamp(angDiff(pt.aim, Math.atan2(p.y - pt.y, p.x - pt.x)), -0.04, 0.04);
    }
    if (B.dying > 0) {
      if (B.dying % 5 === 0) {
        this.explode(rand(Math.max(0, B.x), Math.min(W, B.x + B.len)), SIDE_GROUND - rand(0, FORT_H * 0.7), 10);
        Sound.sfx('explode');
      }
      if (--B.dying === 0) this.bossDefeated();
      return;
    }
    if (B.phase === 'about') {   // the ship turns around; the fortress comes again from ahead
      if (++B.pt >= TURN_T) { B.phase = 'pass'; B.pt = 0; B.pass++; B.wx = this.scroll + W + 8; B.flip = this.mirror; }
      return;
    }
    if (!B.said && B.x < W - 120) {
      B.said = true;
      this.say(def.intro || VOSS.bossShield);
      this.hint('base');
    }
    if (B.x + B.len < -8) {   // flown its whole length with targets left: come about
      B.phase = 'about'; B.pt = 0; B.beamT = 0;
      this.eBul = [];
      this.startTurn();
      return;
    }
    if (B.shieldT > 0) B.shieldT--;
    if (B.forkT > 0) B.forkT--;
    if (B.form === 1 && B.parts.every(q => q.sealed || q.dead)) this.openForm2(B, B.parts);
    this.updateBossShields();
    this.updateBonus(B);

    // DNMT1 copies the pattern back: the first lost turret grows back once.
    if (B.regrow && --B.regrow.t <= 0) {
      const q = B.regrow.part;
      q.dead = false; q.hp = Math.round(q.max * 0.6); q.flash = 8; q.fallT = 0;
      B.regrow = null;
      this.spark(q.x, q.y, C.cyan, 12);
      this.say('PATTERN RESTORED. THANK YOU, DNMT1.');
      Sound.sfx('restore');
    }

    // Attacks follow each part's program (PROGRAMS); elevators launch on their own timer. Only what's on
    // screen fires.
    const lvl = Math.min(this.stage / 5, 3) + (def.fast ? 0.5 : 0);
    B.clock++;
    for (const q of B.parts) {
      if (q.dead || q.sealed || q.x < 8 || q.x > W - 8) continue;
      if (q.kind === 'core' && B.pass > 1 && q.salute !== B.pass && q.x < W - 20) {   // scripted: a core greets each new pass with a ring
        q.salute = B.pass;
        this.ringShot(q.x, q.y, 12, 1, 0);
        Sound.sfx('charge');
      }
      if (q.prog) this.runProgram(q, B.clock, lvl, (st, cycle) => this.fortAct(q, st, cycle, lvl));
      if (q.kind !== 'elevator') continue;
      if (q.lift > 0 && --q.lift === 0) this.bossLaunch(q);
      if (--q.cd <= 0) {
        q.cd = def.shield === 'launch' ? 300 : 420;
        if (this.enemies.length < 8) q.lift = 40;   // the platform rises, then the plane takes off
      }
    }
    const exposed = this.bossCores().some(q => !q.dead && !q.shielded && !q.sealed);
    if (!exposed && !B.phase2) return;
    if (!B.phase2) { B.phase2 = true; B.beamCd = 120; if (def.shield === 'turrets') this.say(VOSS.bossPhase2); }
    if (B.beamT > 0 && !this.beamCore()) B.beamT = 0;   // its core fell or left the screen mid-sweep: the beam dies with it
    if (B.beamT > 0) {
      B.beamT--;
      if (B.beamT < 140) {
        const k = 1 - B.beamT / 140;
        B.beamAng = B.beamDir * (-0.6 + 1.2 * k);
        if (B.beamT % 10 === 0) Sound.sfx('beam');
        this.checkBossBeam();
      }
    } else if (--B.beamCd <= 0 && this.beamCore()) {
      B.beamCd = def.fast ? 360 : 440;
      B.beamT = 180;
      // sweep starts away from the player and crosses them
      B.beamDir = p.y > this.beamCore().y ? -1 : 1;
      B.beamAng = -0.6 * B.beamDir;
      Sound.sfx('charge');
    }
  },

  // An elevator's platform reaches the top: escorts take off. The Hive shields its core while a swarm is out.
  bossLaunch(q) {
    const B = this.boss, type = B.def.launch, swarm = B.def.shield === 'launch';
    if (this.enemies.length >= 8) return;
    if (swarm) { B.shieldT = 120; this.popup(q.x, q.y - 16, 'SWARM!', C.gold); }
    const n = swarm ? 3 : 1;
    for (let i = 0; i < n; i++) {
      const kind = type === 'methyl' && i === 0 && this.enemies.every(e => e.type !== 'methyl') ? 'methyl'
        : type === 'methyl' ? 'fighter' : type;
      this.spawnSideEnemy(kind, kind === 'methyl' ? 'methyl' : 'swoop', q.x - i * 12, q.y - 14 - i * 10);
    }
  },

  // The come-about: the ship turns 180 degrees (controls locked, nothing can hit it) and the next pass is
  // flown the other way. The game keeps flying "right" and mirrors the playfield instead (this.mirror,
  // drawWorld): everything on screen is mirrored once so nothing jumps, and the ship swings across to the
  // back of the screen while it turns.
  startTurn() {
    const p = this.player, scr = x => (this.mirror ? W - x : x);
    p.turnT = TURN_T;
    p.turnS0 = scr(p.x); p.turnY = p.y; p.turnX = clamp(p.x, 40, 140);
    this.mirror = !this.mirror;
    p.turnS1 = scr(p.turnX); p.turnScale = -1;
    p.x = this.mirror ? W - p.turnS0 : p.turnS0;   // the same spot on screen, in the flipped playfield
    this.mirrorActors();
    Sound.sfx('whoosh');
  },
  updateTurn(p) {
    const k = 1 - p.turnT / TURN_T, e = k * k * (3 - 2 * k), s = p.turnS0 + (p.turnS1 - p.turnS0) * e;
    p.x = this.mirror ? W - s : s;
    p.y = Math.max(22, p.turnY - Math.sin(k * Math.PI) * 16);
    p.turnScale = -Math.cos(k * Math.PI);   // seen from the side, the turn squeezes the ship to a sliver and back
    p.tilt = 0;
    if (--p.turnT === 0) { p.x = p.turnX; p.y = p.turnY; }
    p.invuln = Math.max(p.invuln, 1);
  },
  // The playfield flips: put everything at its mirrored place, flying the mirrored way.
  mirrorActors() {
    const m = o => { o.x = W - o.x; if (o.vx !== undefined) o.vx = -o.vx; };
    for (const e of this.enemies) {
      m(e);
      if (e.hd !== undefined) e.hd = Math.PI - e.hd;
      if (e.px !== undefined) e.px = W - e.px;
      if (e.fireXs) e.fireXs = [];   // a gunship's firing marks don't survive the turn
    }
    for (const list of [this.pickups, this.parts, this.pops, this.booms]) for (const o of list) m(o);
    for (const w of this.warns) { w.x = W - w.x; w.dir = Math.PI - w.dir; }
    if (this.boss) for (const o of this.boss.bonus) if (o.kind === 'loose') m(o);
    if (this.grav) this.grav.x = W - this.grav.x;
    this.pBul = []; this.eBul = [];
  },
  // Text in the playfield reads the right way round even while it is mirrored.
  fieldText(ctx, text, x, y, col, opts) {
    if (!this.mirror) { NES.text(ctx, text, x, y, col, opts); return; }
    ctx.save(); ctx.translate(x * 2, 0); ctx.scale(-1, 1);
    NES.text(ctx, text, x, y, col, opts);
    ctx.restore();
  },

  checkBossBeam() {
    const p = this.player;
    if (!p.alive || p.invuln > 0) return;
    const r = this.bossBeamRay();
    const vx = p.x - r.x, vy = p.y - r.y;
    if (vx * r.dx + vy * r.dy <= 0) return;   // player is behind the emitter
    if (Math.abs(vx * r.dy - vy * r.dx) < 7) this.silenceForm('boss');
  },

  bossHitTest(b) {
    for (const pt of this.bossLive()) {
      if (Math.hypot(b.x - pt.x, b.y - pt.y) >= pt.r + 2) continue;
      b.dead = true;
      this.damageBossPart(pt, b.dmg, b.form, b.x, b.y);
      return;
    }
    this.bonusHitTest(b);
  },

  // ---- Reactions (both boss kinds: B is a fortress or a capital ship) ----------------------
  addHatch(list, from, pos) { list.push({ kind: 'hatch', from, pos, open: 0, r: 8, x: -99, y: -99, dead: false }); },
  // The hatches, loose guns and so on that can be hit right now.
  bonusLive() {
    const B = this.boss || this.capital;
    if (!B || B.dying || (this.capital && this.capital.phase !== 'pass') || (this.boss && this.boss.phase !== 'pass')) return [];
    return B.bonus.filter(o => !o.dead && (o.kind !== 'hatch' || o.open > 0) && this.onScreen(o, 8) && o.y > -8 && o.y < H + 8);
  },
  bonusHitTest(b) {
    for (const o of this.bonusLive()) {
      if (Math.hypot(b.x - o.x, b.y - o.y) >= o.r + 2) continue;
      b.dead = true;
      this.damageBonus(o, b.dmg);
      return true;
    }
    return false;
  },
  damageBonus(o, d) {
    if (o.dead) return;
    if (o.kind === 'hatch') {   // one hit pops it
      o.dead = true;
      this.explode(o.x, o.y, 20, [C.magenta, C.pink, C.white]);
      this.addScore(5000);
      this.popup(o.x, o.y - 10, 'WEAK POINT 5000', C.gold);
      Sound.sfx('boom');
      return;
    }
    o.hp -= d; o.flash = 4;
    Sound.sfx('bossHit');
    if (o.hp > 0) return;
    o.dead = true;
    this.explode(o.x, o.y, 14);
    this.addScore(1500);
    this.popup(o.x, o.y - 8, '1500', C.gold);
    Sound.sfx('explode');
  },
  // Do this gun's neighbors have a loose gun in the air? Then it holds its fire.
  heldFire(B, q) {
    return B.bonus.some(o => o.kind === 'loose' && !o.dead && Math.abs(o.from.x - q.x) < 120 && Math.abs(o.from.y - q.y) < 120);
  },
  // A part fell: maybe its gun breaks loose, a hatch opens, or a radar spills gold. style = the reactions' key.
  partReacts(B, q, style, parts) {
    const R = REACTIONS[style] || [];
    if (q.kind === 'turret' && R.includes('loose')) {
      B.bonus.push({ kind: 'loose', from: q, x: q.x, y: q.y, vx: rand(-0.6, 0.6), vy: -1.2, hp: Math.max(1, Math.round(q.max * 0.4)), r: 8, t: LOOSE_T, ang: 0, flash: 0, dead: false });
      this.popup(q.x, q.y - 16, 'LOOSE!', C.orange);
    }
    if (q.kind !== 'radar') return;
    const h = B.bonus.find(o => o.kind === 'hatch' && o.from === q);
    if (h) { h.open = HATCH_T; this.popup(clamp(q.x, 60, W - 60), q.y - 10, 'HATCH OPEN!', C.pink); Sound.sfx('charge'); }
    if (parts.every(o => o.kind !== 'turret' || o.dead || o.sealed)) {   // the guns went first: the control tower's gold
      for (let i = 0; i < 5; i++) this.pickups.push({ kind: 'chip', x: q.x, y: q.y, vx: rand(-1.4, 1.4), vy: rand(-1.8, -0.6), t: 0, life: 300 });
      this.popup(clamp(q.x, 60, W - 60), q.y - 18, 'BONUS!', C.gold);
      Sound.sfx('cash');
    }
  },
  updateBonus(B) {
    const p = this.player;
    for (const o of B.bonus) {
      if (o.dead) continue;
      if (o.flash > 0) o.flash--;
      if (o.kind === 'hatch') {
        [o.x, o.y] = o.pos();
        if (o.open > 0 && --o.open === 0) { o.dead = true; this.popup(o.x, o.y - 8, 'SEALED', C.lgray); }
        continue;
      }
      // a loose gun: tumbles free, then drifts at you until it crashes
      const d = Math.hypot(p.x - o.x, p.y - o.y) || 1;
      o.vx = o.vx * 0.97 + (p.x - o.x) / d * 0.02; o.vy = o.vy * 0.97 + (p.y - o.y) / d * 0.02 + 0.01;
      o.x += o.vx; o.y += o.vy; o.ang += 0.12;
      if (this.t % 4 === 0) this.spark(o.x, o.y, C.orange, 1);
      if (--o.t <= 0 || o.y > (this.isSide ? SIDE_GROUND : H)) { o.dead = true; this.explode(o.x, o.y, 10); Sound.sfx('explode'); }
    }
  },
  drawBonus(ctx, B, gun) {
    for (const o of B.bonus) {
      if (o.dead || !this.onScreen(o, 16)) continue;
      const x = Math.round(o.x), y = Math.round(o.y);
      if (o.kind === 'hatch') {
        if (!o.open) {   // sealed: an armored plate with rivets
          ctx.fillStyle = '#383848'; ctx.fillRect(x - 6, y - 4, 12, 8);
          ctx.fillStyle = C.gray; ctx.fillRect(x - 5, y - 3, 1, 1); ctx.fillRect(x + 4, y - 3, 1, 1); ctx.fillRect(x - 5, y + 2, 1, 1); ctx.fillRect(x + 4, y + 2, 1, 1);
          continue;
        }
        SNES.add(ctx, () => NES.draw(ctx, SNES.glow(9 + ((this.t >> 2) & 1) * 2, '#a02060'), x, y));
        NES.disc(ctx, x, y, 5, (this.t >> 2) & 1 ? C.pink : C.magenta);
        if (o.open < 120 && (this.t >> 3) & 1) this.fieldText(ctx, 'HIT!', x, y - 14, C.white, { align: 'center' });
        continue;
      }
      SNES.drawRot(ctx, gun, x, y, o.ang);
      if (o.flash) SNES.add(ctx, () => NES.draw(ctx, SNES.glow(8, '#a0a0a0'), x, y));
    }
  },

  bossCores() { return this.boss.parts.filter(q => q.kind === 'core'); },

  damageBossPart(pt, d, form, hx, hy) {
    const B = this.boss;
    if (form >= 0 && this.adapt === form) { d *= 0.5; this.spark(hx, hy, C.lgray); }
    this.hitsTotal++;
    if (pt.shielded) {
      // The shield soaks most of the damage, and a shielded part can't fall.
      this.spark(hx, hy, C.aqua);
      Sound.sfx('tink');
      pt.hp = Math.max(pt.max * 0.5, pt.hp - d * 0.4);
      pt.flash = 2;
      if (this.t - (B.hintT || -999) > 150) {
        B.hintT = this.t;
        const hint = { turrets: 'SHIELDED! TURRETS FIRST', launch: 'SHIELDED! WAIT FOR IT',
          swapCore: 'SHIELDED! HIT THE OPEN CORE', swapTurret: 'SHIELDED! HIT THE OPEN ONE' }[B.def.shield];
        this.popup(clamp(pt.x - 30, 104, W - 104), clamp(pt.y - 14, 20, 200), hint, C.aqua);
      }
      return;
    }
    pt.hp -= d;
    pt.flash = 4;
    Sound.sfx('bossHit');
    if (pt.hp <= 0) this.destroyPart(pt);
  },

  destroyPart(pt) {
    const B = this.boss;
    if (pt.dead) return;
    pt.dead = true; pt.lift = 0;
    pt.fallT = pt.fall ? 36 : 0; pt.fallDir = Math.random() < 0.5 ? -1 : 1;   // its tower topples and slumps into the rubble
    this.explode(pt.x, pt.y, pt.kind === 'core' ? 24 : 16);
    if (pt.box) this.dust(B.x + (B.flip ? B.len - pt.box[0] - pt.box[2] : pt.box[0]), SIDE_GROUND - B.art.h + pt.box[1] + pt.box[3], pt.box[2]);
    this.punch(pt.kind === 'core' ? 3 : 2, pt.x, pt.y);
    Sound.sfx('boom');
    if (pt.kind === 'turret' && B.def.regrow && !B.regrew) { B.regrew = true; B.regrow = { part: pt, t: 300 }; }
    this.partReacts(B, pt, B.def.style, B.parts);
    const pts = BASE_PART[pt.kind].pts;
    this.addScore(pts);
    this.popup(pt.x, pt.y - 8, String(pts), C.gold);
    if (B.parts.every(q => q.dead) && !B.regrow) {   // every target down: the fortress goes up
      B.dying = 120;
      B.beamT = 0;
      this.eBul = [];
    }
  },

  // Concrete dust rising from a fallen bay, drifting with the ground.
  dust(x, y, w) {
    for (let i = 0; i < w / 3; i++) {
      this.parts.push({ x: x + rand(0, w), y: y - rand(0, 6), vx: -this.scrollSpeed() + rand(-0.3, 0.3), vy: -rand(0.2, 0.7),
        life: randi(30, 60), max: 60, cols: [C.lgray, C.gray, C.lgray], sz: randi(2, 3) });
    }
  },

  bossDefeated() {
    const B = this.boss, p = this.player, x0 = Math.max(0, B.x), x1 = Math.min(W, B.x + B.len), par = [3, 4, 5, 6][this.fortRow(B.def)];
    this.addScore(20000);
    this.popup((x0 + x1) / 2, SIDE_GROUND - 60, '20000', C.gold);
    for (let i = 0; i < 6; i++) this.booms.push({ x: rand(x0, x1), y: SIDE_GROUND - rand(0, FORT_H * 0.7), n: 16, delay: i * 6 });
    for (const e of this.enemies) { e.dead = true; this.explode(e.x, e.y, 8); this.tally.k++; }   // the blast takes them: shot down
    this.enemies = [];
    this.eBul = [];
    this.boss = null;
    this.say(this.isFinale() ? VOSS.finalDown : VOSS.bossDown);
    p.silenced = [false, false, false];
    p.silenceT = [0, 0, 0];
    this.nextAdapt = this.computeAdapt();
    this.bossWin = true;
    this.clearDelay = 300;
    this.setState('clear');
    this.tallyLeg();   // game.js: shot-down %
    this.legBonuses(B.pass, par);   // game.js: NO DAMAGE and PASSES
    if (this.mirror) this.startTurn();   // won on a return pass: turn back for the flight home (the carrier lands the usual way)
    Sound.playSong(Sound.SONGS.victory);
  },

  drawBoss(ctx) {
    const B = this.boss, A = B.art, bx = B.x, gy = SIDE_GROUND;
    if (B.phase !== 'pass' || bx >= W || bx + B.len <= 0) return;
    // Only the slice on screen. On a return pass (B.flip) the painting is mirrored about the fortress's
    // middle, so it keeps its true facing on the mirrored playfield; parts and shots use their game x.
    const s0 = Math.max(0, B.flip ? bx + B.len - W : -bx), s1 = Math.min(B.len, B.flip ? bx + B.len : W - bx), h = A.hull.height, top = gy - A.h;
    const fallen = B.parts.filter(q => q.dead && q.box && bx + q.box[0] < W + B.len && bx + q.box[0] + q.box[2] > -B.len);
    const art = fn => { ctx.save(); if (B.flip) { ctx.translate(bx * 2 + B.len, 0); ctx.scale(-1, 1); } fn(); ctx.restore(); };
    art(() => {
    ctx.save();   // the intact works, with the fallen bays cut out...
    ctx.beginPath(); ctx.rect(bx + s0, top, s1 - s0, h);
    for (const q of fallen) ctx.rect(bx + q.box[0], top + q.box[1], q.box[2], q.box[3]);
    ctx.clip('evenodd');
    ctx.drawImage(A.hull, s0, 0, s1 - s0, h, bx + s0, top, s1 - s0, h);
    ctx.restore();
    for (const q of fallen) {   // ...and the rubble in them, under anything still toppling
      const [x0, y0, w, bh] = q.box;
      ctx.drawImage(A.wreck, x0, y0, w, bh, bx + x0, top + y0, w, bh);
      if (q.fallT > 0) this.drawTopple(ctx, A, q, bx, top);
    }
    if (B.forkT > 0) for (const tx of A.towers) {   // the helix unzips like a replication fork, baring the spools
      const sx = bx + tx, k = Math.round((60 - B.forkT) / 4);
      ctx.fillStyle = (this.t >> 1) & 1 ? C.lime : C.aqua;
      for (let yy = 0; yy < 70; yy += 2) { const d = Math.round(k * (1 - yy / 70)); ctx.fillRect(sx - 18 - d, yy, 2, 1); ctx.fillRect(sx + 17 + d, yy, 2, 1); }
    }
    });
    if (this.t % 9 === 0) for (const [sx, y] of A.stacks) {   // chimney smoke
      const x = bx + (B.flip ? B.len - sx : sx);
      if (x > -10 && x < W + 10) this.parts.push({ x: x + rand(-1, 1), y: top + y, vx: -this.scrollSpeed() - 0.2, vy: -0.4, life: 50, max: 50, cols: [C.lgray, C.gray], sz: 3 });
    }
    for (const q of B.parts) {
      if (!this.onScreen(q, 24)) continue;
      const x = Math.round(q.x);
      let y = Math.round(q.y);
      if (q.dead) {   // embers in the rubble, and a wisp of smoke
        const ey = q.box ? top + q.box[1] + q.box[3] - 6 : y;
        if ((this.t >> 2) & 1) { ctx.fillStyle = C.red; ctx.fillRect(x - 2, ey, 2, 1); ctx.fillRect(x + 4, ey + 2, 1, 1); }
        if (this.t % 14 === 0) this.parts.push({ x: x + rand(-4, 4), y: ey, vx: -this.scrollSpeed(), vy: -0.4, life: 24, max: 24, cols: [C.gray, C.lgray], sz: 2 });
        continue;
      }
      if (q.sealed) {   // the second form, still under armor
        if (q.kind === 'core') this.drawSealed(ctx, x, y, q.r + 1);
        continue;
      }
      const white = q.flash > 0;
      if (q.kind === 'turret') {   // a gun housing whose twin barrels swing to track you
        if (q.rise > 0) { y += Math.round(q.rise / 4); }   // inner guns rise into place
        SNES.drawRot(ctx, A.barrels, x, y - 1, q.aim - Math.PI);
        NES.draw(ctx, A.housing, x, y + 1);
        ctx.fillStyle = (this.t >> 3) & 1 ? C.red : C.darkred; ctx.fillRect(x - 1, y, 2, 1);
        if (white) SNES.add(ctx, () => NES.draw(ctx, SNES.glow(9, '#a0a0a0'), x, y));
      } else if (q.kind === 'launcher') {
        ctx.fillStyle = '#303440'; ctx.fillRect(x - 9, y + 1, 19, 4);
        for (let k = -6; k <= 6; k += 6) {   // missile rack, reloading after each salvo
          const up = Math.min(8, Math.max(0, 8 - (q.cd - 180) / 4));
          ctx.fillStyle = C.lgray; ctx.fillRect(x + k - 1, y + 1 - up, 3, up);
          ctx.fillStyle = C.red; ctx.fillRect(x + k - 1, y - up, 3, 1);
        }
        if (white) SNES.add(ctx, () => NES.draw(ctx, SNES.glow(9, '#a0a0a0'), x, y));
      } else if (q.kind === 'elevator') {   // the lift platform: it rises out of the pit before a launch
        const up = q.lift > 0 ? Math.round((1 - q.lift / 40) * 14) : 0;
        ctx.fillStyle = C.gray; ctx.fillRect(x - 13, y - up, 26, 3);
        ctx.fillStyle = C.lgray; ctx.fillRect(x - 13, y - up, 26, 1);
        ctx.fillStyle = q.lift > 0 ? ((this.t >> 2) & 1 ? C.red : C.darkred) : (this.t >> 3) & 1 ? C.yellow : C.orange;
        ctx.fillRect(x - 16, y - 1, 2, 2); ctx.fillRect(x + 15, y - 1, 2, 2);   // the pit's warning lamps
        if (white) SNES.half(ctx, () => { ctx.fillStyle = C.white; ctx.fillRect(x - 14, y - 10, 28, 14); }, 0.6);
      } else if (q.kind === 'radar') {
        const w = Math.round(Math.abs(Math.cos(this.t * 0.05)) * 7) + 1;   // spinning dish
        ctx.fillStyle = C.gray; ctx.fillRect(x, y, 1, 8);
        ctx.fillStyle = white ? C.white : C.lgray; ctx.fillRect(x - w, y - 2, w * 2 + 1, 3);
        ctx.fillStyle = C.red; ctx.fillRect(x, y - 4, 1, 2);
      } else this.drawBossCore(ctx, B, q);
      if (q.shielded && q.kind !== 'core') this.drawShieldRing(ctx, x, y, 10);
    }
    this.drawBonus(ctx, B, A.housing);
    if (B.beamT > 0 && B.beamT < 140 && this.beamCore()) {
      const r = this.bossBeamRay();
      const cols = [C.lime, C.aqua, C.white];
      for (let s = 0; s < 300; s++) {
        const px = r.x + r.dx * s, py = r.y + r.dy * s;
        if (py > H || py < -4 || px < -4 || px > W + 4) break;
        ctx.fillStyle = cols[((s + this.t * 3) >> 2) % 3];
        ctx.fillRect(Math.round(px) - 2, Math.round(py) - 2, 5, 5);
      }
    }
  },

  // A fallen bay's structure tipping over and sinking into its rubble (clipped at the rubble line).
  drawTopple(ctx, A, q, bx, top) {
    const [x0, y0, w, h] = q.box, k = 1 - q.fallT / 36, sx = bx + x0, sy = top + y0;
    ctx.save();
    ctx.beginPath(); ctx.rect(sx - w, sy - h, w * 3, h * 2 - 5); ctx.clip();
    ctx.translate(Math.round(sx + w / 2), Math.round(sy + h + k * h * 0.6));
    ctx.rotate(q.fallDir * k * k * 0.9);
    ctx.drawImage(A.hull, x0, y0, w, h, -Math.round(w / 2), -h, w, h);
    ctx.restore();
  },

  // An armored plate over a sealed second-form target: riveted, with a seam across it.
  drawSealed(ctx, x, y, r) {
    NES.disc(ctx, x, y, r, '#404050');
    NES.disc(ctx, x - 1, y - 1, r - 2, '#686878');
    ctx.fillStyle = '#303040'; ctx.fillRect(x - r + 2, y, r * 2 - 3, 1);
    ctx.fillStyle = C.lgray;
    for (const [dx, dy] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) ctx.fillRect(x + dx * (r - 4), y + dy * (r - 4), 1, 1);
  },

  // COMING ABOUT banner while the ship turns around (drawn in the centered panel).
  drawBossText(ctx) {
    const B = this.boss;
    if (!B || B.phase !== 'about') return;
    const center = { align: 'center' };
    NES.text(ctx, 'COMING ABOUT', 128, 168, C.gold, { align: 'center', scale: 2, shadow: C.navy });
    NES.text(ctx, 'PASS ' + (B.pass + 1), 128, 190, C.white, center);
    NES.text(ctx, this.bossLeft() + ' TARGETS LEFT', 128, 202, C.aqua, center);
  },

  // The histone core, with DNA wrapped around it.
  drawBossCore(ctx, B, core) {
    const cx = Math.round(core.x), cy = Math.round(core.y), r = core.r;
    if (B.beamT >= 140 && core === this.beamCore() && (B.beamT >> 1) & 1) NES.disc(ctx, cx, cy, r + 3, C.lime);
    NES.disc(ctx, cx, cy, r, core.flash ? C.white : C.purple);
    NES.disc(ctx, cx - 3, cy - 3, Math.max(3, r - 6), core.flash ? C.white : C.magenta);
    ctx.fillStyle = C.pink; ctx.fillRect(cx - 5, cy - 6, 2, 2);
    const span = r + 3;
    for (let i = -span; i <= span; i++) {
      const s = Math.sin(i * 0.45 + B.t * 0.12) * (r - 4);
      ctx.fillStyle = C.aqua; ctx.fillRect(cx + i, Math.round(cy + s), 1, 1);
      ctx.fillStyle = C.lime; ctx.fillRect(cx + i, Math.round(cy - s), 1, 1);
      if ((i + span) % 4 === 0) {
        ctx.fillStyle = C.lgray;
        const a = Math.round(Math.min(cy + s, cy - s)), b = Math.round(Math.max(cy + s, cy - s));
        ctx.fillRect(cx + i, a + 1, 1, Math.max(0, b - a - 1));
      }
    }
    if (core.shielded) this.drawShieldRing(ctx, cx, cy, r + 4);
  },

  drawShieldRing(ctx, cx, cy, r) {
    ctx.fillStyle = C.aqua;
    for (let k = 0; k < 24; k++) {
      if ((k + (this.t >> 2)) % 3 === 0) continue;
      const a = k / 24 * TAU;
      ctx.fillRect(Math.round(cx + Math.cos(a) * r), Math.round(cy + Math.sin(a) * r), 1, 1);
    }
  },
});
