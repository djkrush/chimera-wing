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
// FORT_DEEP footing, as long as its galaxy's FORT_SIZE says. It lives in scroll coordinates (B.wx), so
// it stays locked to the terrain. It is scenery: shots and the ship pass over it, and only the targets
// on it take hits. The painter returns one slot per target (canvas coordinates; the ground is
// y = FORT_H). Turrets, launchers, elevators, radars and cores are drawn live on top.

const FORT_H = 120, FORT_DEEP = 6, FORT_BERM = 64;
const LOOP_T = 72, LOOP_R = 26;   // the come-about loop: frames, radius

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

// Fortress styles. Each paints the ground works along length L and returns one slot [x, y] per bay
// (bays = the target kind of each bay, left to right; bx(i) = the bay's center; R = seeded random).
const BASE_STYLES = {
  // CITADEL: a curtain wall on an earth berm, buttresses and gun slits, towers for the turrets, silo
  // blocks for the launchers, elevator pits under gantries, lattice radar masts, and the keep with the
  // core behind armored glass.
  citadel(S, M, L, bays, bx, R) {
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
    const slots = bays.map((kind, i) => {
      const x = bx(i);
      if (kind === 'turret') {   // a tower with the gun on its roof
        const h = 22 + Math.floor(R() * 4) * 8;
        S.rect(x - 15, top - h, 30, h + 4, M.wallL, 3);
        S.rect(x - 12, top - h - 6, 24, 7, M.armor, 4);
        S.rect(x - 1, top - h + 6, 2, 5, M.black);
        YARD.windows(S, x - 11, top - h + 14, 22, 6, M.lamp, 2, 1);
        S.rect(x - 15, top - h + 1, 30, 1, M.trim);
        return [x, top - h - 8];
      }
      if (kind === 'launcher') {   // a silo block with its hatches
        S.rect(x - 18, top - 12, 36, 14, M.armor, 3);
        for (let k = -12; k <= 8; k += 10) S.rect(x + k, top - 9, 6, 6, M.black);
        fortStripes(S, M, x - 18, top - 12, 36, 2);
        return [x, top - 14];
      }
      if (kind === 'elevator') {   // a pit cut into the wall walk, under a lifting gantry
        S.rect(x - 15, top - 2, 30, 12, M.black, 2);
        for (const s of [-1, 1]) S.rect(x + s * 16 - 1, top - 26, 3, 28, M.metal, 4);
        S.rect(x - 17, top - 28, 35, 3, M.metal, 4);
        fortStripes(S, M, x - 17, top - 28, 35, 1);
        return [x, top - 2];
      }
      if (kind === 'radar') {   // a lattice mast
        for (const s of [-1, 1]) S.poly([[x + s * 8, top], [x + s * 8 - s * 2, top], [x + s, top - 40], [x, top - 40]], M.metal, 3);
        for (let k = 1; k < 5; k++) S.rect(x - 7 + k, top - k * 8, 15 - k * 2, 1, M.metal, 3);
        return [x, top - 44];
      }
      // core: the keep, the core behind armored glass
      S.rect(x - 30, top - 44, 60, 48, M.wallL, 4);
      S.rect(x - 34, top - 50, 14, 54, M.armor, 5); S.rect(x + 20, top - 50, 14, 54, M.armor, 5);
      S.rect(x - 22, top - 52, 44, 8, M.armor, 5);
      S.disc(x, top - 22, 15, M.armor, 5); S.disc(x, top - 22, 13, M.black);
      YARD.windows(S, x - 32, top - 40, 10, 4, M.lamp, 2, 1); YARD.windows(S, x + 22, top - 40, 10, 4, M.lamp, 2, 1);
      S.rect(x - 34, top - 50, 68, 1, M.trim);
      return [x, top - 22];
    });
    for (let x = x0 + 30; x < x1; x += 50 + Math.floor(R() * 40)) S.disc(x, top + 10 + R() * 20, 1 + R() * 1.5, M.scorch);   // scorch marks
    return slots;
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
    const pal = def.pal, S = YARD.sheet(L, FORT_H + FORT_DEEP);
    const concrete = SNES.mix(pal.hull, '#8c8a80', 0.55);
    const M = {
      wall: S.mat(concrete), wallL: S.mat(SNES.mix(concrete, '#ffffff', 0.12)), seam: S.mat(concrete, { base: 1 }),
      armor: S.mat(pal.metal), metal: S.mat(SNES.mix(pal.metal, '#808080', 0.35)), trim: S.mat(pal.trim),
      dark: S.mat(SNES.mix(pal.deck, '#000000', 0.4)), dirt: S.mat(dirt),
      black: S.mat('#080810', { flat: true }), lamp: S.mat('#f8e070', { flat: true }),
      yellow: S.mat('#e8b820', { flat: true }), scorch: S.mat('#201810', { flat: true }),
    };
    M.mod = { metal: S.mat(SNES.mix(pal.metal, concrete, 0.5)), light: S.mat(pal.metal), dark: M.dark, black: M.black };
    const seed = [...id].reduce((s, c) => (s * 31 + c.charCodeAt(0)) >>> 0, 7), R = YARD.rng(seed);
    R.seed = seed % 97;
    const gap = (L - 2 * FORT_BERM - 40) / bays.length, bx = i => Math.round(FORT_BERM + 20 + (i + 0.5) * gap);
    const slots = (BASE_STYLES[def.style] || BASE_STYLES.citadel)(S, M, L, bays, bx, R);
    const hull = S.bake({ shadow: 3 });
    // live parts: a gun housing, its barrels (pivoting on the image center, pointing left)
    const T = YARD.sheet(20, 10), tm = T.mat(pal.metal), td = T.mat(SNES.mix(pal.deck, '#000000', 0.3));
    T.poly([[2, 9], [4, 3], [8, 1], [14, 1], [18, 4], [19, 9]], tm, 1); T.rect(6, 4, 9, 1, td);
    const Bs = YARD.sheet(31, 5), bm = Bs.mat(SNES.mix(pal.deck, '#000000', 0.2));
    Bs.rect(1, 0, 15, 2, bm, 1); Bs.rect(3, 3, 13, 2, bm, 1);
    return (baseArt[key] = { hull, len: L, bays, slots, housing: T.bake({ shadow: 1 }), barrels: Bs.bake({ shadow: 0 }) });
  },

  makeBoss(id) {
    const def = BOSSES[id], art = this.bossArt(id);
    const m = def.hp * (1 + Math.max(0, this.stage - 3) * 0.05) * this.hpMul();   // gentle growth with progress
    const parts = art.bays.map((kind, i) => {
      const [x, y] = art.slots[i], P = BASE_PART[kind], hp = Math.max(1, Math.round(P.hp * m));
      return { kind, sx: x, sy: y - FORT_H, id: kind + i, r: P.r, hp, max: hp, dead: false, x: W + 99, y: 0,
        cd: randi(60, 140), flash: 0, shielded: false, aim: Math.PI, lift: 0 };
    });
    this.lastBossName = def.name;
    return {
      id, def, art, len: art.len, wx: this.scroll + W + 8, x: W + 8, pass: 1, phase: 'pass', pt: 0, t: 0, dying: 0,
      said: false, parts, beamCd: 150, beamT: 0, beamAng: 0, beamDir: 1, phase2: false,
      swapT: 300, open: 0, shieldT: 0, regrow: null, regrew: false,
    };
  },

  bossCores() { return this.boss.parts.filter(q => q.kind === 'core'); },
  bossTurrets() { return this.boss.parts.filter(q => q.kind === 'turret'); },
  bossLeft() { return this.boss.parts.filter(q => !q.dead).length; },
  onScreen(q, m = 0) { return q.x > -m && q.x < W + m; },
  // The targets that can be hit right now: alive and on screen, during a pass.
  bossLive() {
    const B = this.boss;
    return !B || B.dying || B.phase !== 'pass' ? [] : B.parts.filter(q => !q.dead && this.onScreen(q, 8));
  },

  // The core the beam fires from: the first one on screen that is alive and open.
  beamCore() {
    const cores = this.bossCores().filter(q => !q.dead && q.x > 60 && q.x < W - 8);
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
    const seen = turrets.filter(q => !q.dead && this.onScreen(q));   // the turn passes among the guns you can see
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
      pt.x = B.x + pt.sx; pt.y = SIDE_GROUND + pt.sy;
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
    if (B.phase === 'about') {   // the ship loops around; the fortress comes round again from the right
      if (++B.pt >= LOOP_T) { B.phase = 'pass'; B.pt = 0; B.pass++; B.wx = this.scroll + W + 8; }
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
      this.startLoop();
      return;
    }
    if (B.shieldT > 0) B.shieldT--;
    this.updateBossShields();

    // DNMT1 copies the pattern back: the first lost turret grows back once.
    if (B.regrow && --B.regrow.t <= 0) {
      const q = B.regrow.part;
      q.dead = false; q.hp = Math.round(q.max * 0.6); q.flash = 8;
      B.regrow = null;
      this.spark(q.x, q.y, C.cyan, 12);
      this.say('PATTERN RESTORED. THANK YOU, DNMT1.');
      Sound.sfx('restore');
    }

    // Attacks stay readable: small aimed spreads, slow missile fans, an occasional ring. Only what's on
    // screen fires.
    const lvl = Math.min(this.stage / 5, 3) + (def.fast ? 0.5 : 0);
    for (const q of B.parts) {
      if (q.dead || q.x < 8 || q.x > W - 8) continue;
      if (q.lift > 0 && --q.lift === 0) this.bossLaunch(q);
      if (--q.cd > 0) continue;
      if (q.kind === 'turret') {
        q.cd = Math.max(70, 120 - lvl * 12) + randi(0, 40);
        if (!q.shielded) this.spreadShot(q.x + Math.cos(q.aim) * 14, q.y + Math.sin(q.aim) * 14, lvl >= 2 ? 3 : 2, 0.3, 1.7 + lvl * 0.15);
      } else if (q.kind === 'launcher') {
        q.cd = 220 - lvl * 15;
        this.spreadShot(q.x, q.y - 6, 3, 0.35, 1.1 + lvl * 0.1);
        Sound.sfx('missile');
      } else if (q.kind === 'elevator') {
        q.cd = def.shield === 'launch' ? 300 : 420;
        if (this.enemies.length < 8) q.lift = 40;   // the platform rises, then the plane takes off
      } else if (q.kind === 'core') {
        q.cd = q.shielded ? 260 : 200;
        this.ringShot(q.x, q.y, q.shielded ? 6 : 8, 1.2 + lvl * 0.1, B.t * 0.05);
      } else q.cd = 999;   // radar: just a target
    }
    const exposed = this.bossCores().some(q => !q.dead && !q.shielded);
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

  // The come-about: a loop flown on the spot (controls locked, nothing can hit the ship) while the
  // fortress comes round again.
  startLoop() {
    const p = this.player;
    p.loopT = LOOP_T;
    p.loopX = clamp(p.x, 18 + LOOP_R, W - 10 - LOOP_R);
    p.loopY = clamp(p.y - LOOP_R, 22 + LOOP_R, SIDE_GROUND - 14 - LOOP_R);
    Sound.sfx('whoosh');
  },
  updateLoop(p) {
    const a = (1 - p.loopT / LOOP_T) * TAU;
    p.x = p.loopX + Math.sin(a) * LOOP_R; p.y = p.loopY + Math.cos(a) * LOOP_R;
    p.loopAng = -a; p.tilt = 0;
    p.loopT--;
    p.invuln = Math.max(p.invuln, 1);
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
  },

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
    this.explode(pt.x, pt.y, pt.kind === 'core' ? 24 : 16);
    this.punch(pt.kind === 'core' ? 3 : 2, pt.x, pt.y);
    Sound.sfx('boom');
    if (pt.kind === 'turret' && B.def.regrow && !B.regrew) { B.regrew = true; B.regrow = { part: pt, t: 300 }; }
    const pts = BASE_PART[pt.kind].pts;
    this.addScore(pts);
    this.popup(pt.x, pt.y - 8, String(pts), C.gold);
    if (B.parts.every(q => q.dead) && !B.regrow) {   // every target down: the fortress goes up
      B.dying = 120;
      B.beamT = 0;
      this.eBul = [];
    }
  },

  bossDefeated() {
    const B = this.boss, p = this.player, x0 = Math.max(0, B.x), x1 = Math.min(W, B.x + B.len);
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
    Sound.playSong(Sound.SONGS.victory);
  },

  drawBoss(ctx) {
    const B = this.boss, A = B.art, bx = B.x, gy = SIDE_GROUND;
    if (B.phase !== 'pass' || bx >= W || bx + B.len <= 0) return;
    const s0 = Math.max(0, -bx), s1 = Math.min(B.len, W - bx), h = A.hull.height;   // only the slice on screen
    ctx.drawImage(A.hull, s0, 0, s1 - s0, h, bx + s0, gy - FORT_H, s1 - s0, h);
    for (const q of B.parts) {
      if (!this.onScreen(q, 24)) continue;
      const x = Math.round(q.x), y = Math.round(q.y);
      if (q.dead) {
        NES.disc(ctx, x, y, q.kind === 'core' ? 8 : 5, C.black);
        if ((this.t >> 2) & 1) { ctx.fillStyle = C.red; ctx.fillRect(x - 1, y, 2, 1); }
        if (this.t % 12 === 0) this.parts.push({ x: x + rand(-3, 3), y, vx: -1, vy: -0.4, life: 20, max: 20, cols: [C.gray, C.lgray], sz: 2 });
        continue;
      }
      const white = q.flash > 0;
      if (q.kind === 'turret') {   // a gun housing whose twin barrels swing to track you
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
        ctx.fillStyle = (this.t >> 3) & 1 ? C.yellow : C.orange;
        for (let k = -12; k <= 12; k += 6) ctx.fillRect(x + k, y - 23, 1, 1);
        if (q.lift > 0 && (this.t >> 2) & 1) { ctx.fillStyle = C.red; ctx.fillRect(x - 17, y - 29, 2, 2); ctx.fillRect(x + 16, y - 29, 2, 2); }
        if (white) SNES.half(ctx, () => { ctx.fillStyle = C.white; ctx.fillRect(x - 14, y - 10, 28, 14); }, 0.6);
      } else if (q.kind === 'radar') {
        const w = Math.round(Math.abs(Math.cos(this.t * 0.05)) * 7) + 1;   // spinning dish
        ctx.fillStyle = C.gray; ctx.fillRect(x, y, 1, 8);
        ctx.fillStyle = white ? C.white : C.lgray; ctx.fillRect(x - w, y - 2, w * 2 + 1, 3);
        ctx.fillStyle = C.red; ctx.fillRect(x, y - 4, 1, 2);
      } else this.drawBossCore(ctx, B, q);
      if (q.shielded && q.kind !== 'core') this.drawShieldRing(ctx, x, y, 10);
    }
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

  // COMING ABOUT banner while the ship loops around (drawn in the centered panel).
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
