'use strict';
// Open-world campaign. The space carrier flies between planets (world.js has the galaxies, systems
// and planets; starmap.js has the maps and travel) and docks at each planet's orbital station
// (starbase.js). Every planet offers a few missions. A mission is one or more legs:
//   normal / challenge: a vertical Galaga-style stage     side / raid: a side-scrolling stage
//   the STRONGHOLD: two legs ending in a boss (order 'vs' = vertical approach, then a side assault
//   ending at a boss warship (bosses.js); 'sv' = side approach, then a capital-ship flyover (capital.js))
// The ship takes off from the carrier before each leg and lands on it after (carrier.js).

// XP needed to reach each level (index 0 = level 1). Every level-up trains a stat, then teaches a
// passive skill (odd levels), with a stat point or an extra passive every third level; see skills.js.
const LEVELS = Array.from({ length: 30 }, (_, i) => Math.round((100 * i + 45 * i * i) / 10) * 10);
const round10 = v => Math.round(v / 10) * 10;

Object.assign(Game, {
  debrief: null,

  // ---- Lookups --------------------------------------------------------------------
  hereId() { return this.mission ? this.mission.planet.id : this.camp ? this.camp.at : 'earth'; },
  planetHere() { return PLANET_BY_ID[this.hereId()]; },
  systemDef() { return SYSTEM_BY_ID[this.planetHere().sys]; },
  galaxyDef() { return GALAXIES[this.systemDef().galIndex]; },
  planetDef() { return this.mission ? this.mission.planet : null; },
  planetSky() { return this.planetHere().sky; },
  missionBoss() { const P = this.planetDef(); return (P && P.boss) || this.systemDef().boss; },
  missionCapital() { const P = this.planetDef(); return (P && P.capital) || this.systemDef().capital; },
  systemSideKinds() { return this.systemDef().sideKinds; },
  isFinale() {
    const M = this.mission;
    return !!M && M.planet.id === 'citadel' && M.kind === 'strike' && M.leg === M.legs.length - 1;
  },

  // A system may swap some enemy types for its own.
  mixType(type) {
    for (const [nt, chance] of this.systemDef().swap[type] || []) if (Math.random() < chance) return nt;
    return type;
  },

  // ---- Progress -------------------------------------------------------------------------
  missionDone(P, i) { return !!this.camp.cleared[P.id + ':' + i]; },
  // The stronghold (last mission) opens once every other mission on the planet is flown.
  missionOpen(P, i) { return i < P.missions.length - 1 || P.missions.slice(0, -1).every((k, j) => this.missionDone(P, j)); },
  planetCleared(P) { return P.missions.every((k, i) => this.missionDone(P, i)); },
  // The campaign is one line in difficulty order (PLANETS: galaxy, then system chain, then planet): the
  // first planet not yet cleared is the only new one open, and cleared planets stay open for replays.
  // A save that cleared planets out of order keeps them; everything else waits its turn.
  nextPlanet() { return PLANETS.find(P => !this.planetCleared(P)); },
  planetOpen(P) { return this.planetCleared(P) || P === this.nextPlanet(); },
  systemClearedCount(S) { return S.planets.filter(P => this.planetCleared(P)).length; },
  systemSecured(S) { return S.planets.every(P => this.planetCleared(P)); },   // every planet: then the next system opens
  systemOpen(S) { return S.planets.some(P => this.planetOpen(P)); },
  galaxyOpen(G) { return G.systems.some(S => this.systemOpen(S)); },
  systemsSecured() { return SYSTEMS.filter(S => this.systemSecured(S)).length; },

  // Difficulty number for the stage formulas: it grows with where you fly (the system's place in the
  // galaxy chain, and the planet's place in its system), like the zones of an open-world game.
  difficulty(boss) {
    const S = this.systemDef(), P = this.planetHere();
    return 1 + Math.round(S.tier * 1.4 + P.index * 0.3) + (boss ? 1 : 0) + this.camp.loop * 8;
  },
  // Enemy toughness: later galaxies field sturdier machines (weapons stats keep climbing too).
  hpMul() { return 1 + this.systemDef().galIndex * 0.6 + (this.camp ? this.camp.loop * 0.5 : 0); },

  // ---- Campaign start, save and load --------------------------------------------------
  newCamp(pilot) {
    return { v: 7, pilot, gunKills: {}, hull: 0, hulls: [0], up: {}, train: { weapons: 0, shields: 0, special: 0 }, money: 0, xp: 0,
      level: 1, specs: [HULLS[0].sp[0]], passives: [], pending: [], cleared: {}, at: 'earth', loop: 0, beats: [], seen: [], score: 0,
      guns: this.startGuns(0), fit: {}, gunLv: {}, // guns owned, fit[hull] = [gun0, gun1, gun2], levels bought per gun
      ord: {}, ordLast: null, mods: [], mod: null };  // ordnance stock, last one fitted, modules owned and fitted (arsenal.js)
  },

  newCampaign(pilot) {
    this.pilot = pilot;
    this.camp = this.newCamp(pilot);
    this.resetRun(0);
    this.startTravel('earth', 'earth');
  },

  resetRun(score) {
    this.score = score; this.nextExtra = 20000;
    while (this.nextExtra <= score) this.nextExtra += 70000;
    this.nextAdapt = -1; this.shots = 0; this.hitsTotal = 0;
    this.hintsSeen = new Set();
    this.player = this.newPlayer();
    this.special = null;
    this.lastSpecial = SPECIAL_IDX[HULLS[this.camp.hull].sp[0]];
  },

  hasSave() {
    try { return !!localStorage.getItem('chimera.save'); } catch (e) { return false; }
  },

  saveCampaign() {
    if (!this.camp || this.camp.test) return;
    this.camp.score = this.score;
    try { localStorage.setItem('chimera.save', JSON.stringify(this.camp)); } catch (e) { /* storage unavailable */ }
    saveHi(this.hi);
  },

  continueCampaign() {
    let c = null;
    try { c = JSON.parse(localStorage.getItem('chimera.save')); } catch (e) { c = null; }
    if (c && c.v === 1) c = this.migrateSave(c);   // old saves step up one version at a time
    if (c && c.v === 2) c = this.migrateV2(c);
    if (c && c.v === 3) c = this.migrateV3(c);
    if (c && c.v === 4) c = this.migrateV4(c);
    if (c && c.v === 5) c = this.migrateV5(c);
    if (c && c.v === 6) c = this.migrateV6(c);
    if (!c || c.v !== 7 || !PILOTS[c.pilot] || !PLANET_BY_ID[c.at] || !HULLS[c.hull]) {
      Sound.sfx('denied');
      this.toast('SAVE DATA UNREADABLE');
      return;
    }
    c.pending = (c.pending || []).filter(k => k !== 'starter');   // new pilots no longer pick a starting passive
    this.hullStatUpgrades(c);
    this.camp = c;
    this.pilot = c.pilot;
    this.resetRun(c.score || 0);
    this.startTravel(c.at, c.at);
  },

  // Stat upgrades used to raise the pilot's stats; now they're fitted to a hull (up['key@hull']). Old
  // purchases move onto the hull in use, up to its limit, and the rest are refunded at what they cost.
  hullStatUpgrades(c) {
    for (const key of ['weapons', 'shields', 'special']) {
      const n = c.up[key] || 0, u = UPGRADES[key], hk = key + '@' + c.hull;
      if (!n) continue;
      const keep = Math.min(n, u.max - (c.up[hk] || 0));
      for (let i = keep; i < n; i++) c.money += 600 * (i + 1);   // the old price: 600 x (purchases + 1)
      c.up[hk] = (c.up[hk] || 0) + keep;
      delete c.up[key];
    }
  },

  // Version 1 saves (six sectors, one mission per planet): cleared planets keep every mission cleared,
  // the carrier moves to the old sector's first planet.
  migrateSave(o) {
    if (!o || !PILOTS[o.pilot]) return null;
    const c = this.newCamp(o.pilot);
    c.at = { sol: 'earth', acen: 'proxima', barn: 'hive', sirius: 'agouti', tau: 'taue', eps: 'aegir' }[o.sector] || 'earth';
    for (const id of Object.keys(o.cleared || {})) {
      const P = PLANET_BY_ID[id];
      if (P) P.missions.forEach((k, i) => { c.cleared[id + ':' + i] = true; });
    }
    Object.assign(c, { hull: o.hull || 0, hulls: o.hulls || [0], up: { ...(o.up || {}) }, money: o.money || 0, xp: o.xp || 0,
      level: o.level || 1, learned: o.learned || [], loop: o.loop || 0, beats: o.beats || [], score: o.score || 0 });
    for (let i = 0; i < (o.learnQ || 0); i++) c.pending.push('special');
    c.v = 2;
    return c;
  },

  // Version 2 saves (guns fixed to the hull): you own the default guns of every hull you own.
  migrateV2(c) {
    c.hulls = (c.hulls || [0]).filter(h => HULLS[h]);
    if (!c.hulls.length) c.hulls = [0];
    c.guns = [...new Set(c.hulls.flatMap(h => HULLS[h] ? HULLS[h].fit.map(f => f[0]) : []))];
    Object.assign(c, { fit: {}, gunXP: {}, ord: {}, v: 3 });
    return c;
  },

  // Version 3 saves (no modules yet): an empty arsenal.
  migrateV3(c) {
    Object.assign(c, { ord: c.ord || {}, ordLast: null, mods: [], mod: null, v: 4 });
    return c;
  },

  // A hull's three start guns (the CHIMERA's are the campaign's first guns).
  startGuns(h) { return HULLS[h].fit.map(f => f[0]); },

  // Version 4 saves (any gun on most forms, levels earned with XP): levels already earned are kept as
  // bought levels, every owned hull's start guns are owned, and a fit the ladder doesn't allow goes
  // back to the hull's start gun. Guns owned that no hull uses stay owned.
  migrateV4(c) {
    const XP = [0, 2000, 6000, 15000, 35000];   // the old thresholds for LV1 to LV5
    c.gunLv = {};
    for (const [id, x] of Object.entries(c.gunXP || {})) {
      let n = 1;
      while (n < XP.length && x >= XP[n]) n++;
      if (GUNS[id] && n > 1) c.gunLv[id] = n;
    }
    delete c.gunXP;
    c.guns = (c.guns || []).filter(g => GUNS[g]);
    for (const h of c.hulls) for (const g of this.startGuns(h)) if (!c.guns.includes(g)) c.guns.push(g);
    for (const h of Object.keys(c.fit || {})) {
      if (!HULLS[h]) { delete c.fit[h]; continue; }
      c.fit[h] = [0, 1, 2].map(f => (HULLS[h].fit[f].includes(c.fit[h][f]) ? c.fit[h][f] : HULLS[h].fit[f][0]));
    }
    c.v = 5;
    return c;
  },

  // Version 5 saves (specials learned at level-ups): those are dropped. Specials now come with hulls and
  // markets, so every owned hull's start special is owned and pending special choices go.
  migrateV5(c) {
    c.specs = [...new Set(c.hulls.map(h => HULLS[h].sp[0]))];
    c.pending = (c.pending || []).filter(k => k !== 'special');
    delete c.learned;
    c.v = 6;
    return c;
  },

  // Version 6 saves: gun challenges start counting from zero.
  migrateV6(c) {
    c.gunKills = {};
    c.v = 7;
    return c;
  },

  // Dev shortcut (?stage=N): planet ceil(N/2) in map order (PLANETS), its stronghold; odd N = first
  // leg, even N = the boss leg. ?passives=drone,rear, ?hull=N, ?fit=charge,swivel,rail, ?mod=barrier2 and
  // ?ord=missile2 set up the test ship (a test campaign owns every gun and module, and 6 of each ordnance).
  testLeg(n, q) {
    const k = clamp(Math.ceil(n / 2), 1, PLANETS.length) - 1, P = PLANETS[k];
    this.pilot = 0;
    this.camp = this.newCamp(0);
    const passives = (q.get('passives') || '').split(',').filter(id => PASSIVES.some(s => s.id === id));
    Object.assign(this.camp, { test: true, at: P.id, specs: SPECIALS.map(s => s.id), passives, pending: [],
      hull: clamp(parseInt(q.get('hull'), 10) || 0, 0, HULLS.length - 1) });
    this.camp.hulls = [this.camp.hull];
    this.camp.guns = GUN_IDS.slice();   // every gun at LV1
    const fit = (q.get('fit') || '').split(',');
    if (fit.some(g => GUNS[g])) this.camp.fit[this.camp.hull] = [0, 1, 2].map(f => (GUNS[fit[f]] && this.canMount(this.camp.hull, f, fit[f]) ? fit[f] : HULLS[this.camp.hull].fit[f][0]));
    for (let i = 0; i < k; i++) PLANETS[i].missions.forEach((m, j) => { this.camp.cleared[PLANETS[i].id + ':' + j] = true; });
    this.camp.mods = MODULES.map(m => m.id);
    this.camp.mod = MODULE_BY_ID[q.get('mod')] ? q.get('mod') : null;
    for (const o of ORDNANCE) this.camp.ord[o.id] = 6;
    this.resetRun(0);
    this.mission = this.makeMission(P, P.missions.length - 1);
    const ord = ORD_BY_ID[q.get('ord')] ? q.get('ord') : null;
    this.special = ord ? { ord, ammo: ORD_BY_ID[ord].carry, cd: 0 } : { idx: SPECIAL_IDX[HULLS[this.camp.hull].sp[0]], ammo: 0, cd: 0 };
    this.startLeg(n % 2 ? 0 : this.mission.legs.length - 1);
  },

  // ---- Starbase arrival ------------------------------------------------------------------
  arriveBase() {
    this.mission = null;
    this.inBase = true;
    this.carrier = null; this.boss = null;
    this.enemies = []; this.eBul = []; this.pBul = []; this.pickups = [];
    this.radio = null; this.radioQ = [];
    this.stageType = 'normal'; this.special = null; this.wingT = 0; this.tetT = 0; this.laser = null; this.convoy = false;
    this.clearSpecialFx();
    const p = this.player, c = this.camp;
    p.alive = true; p.hidden = true; p.silenced = [false, false, false]; p.silenceT = [0, 0, 0];
    this.baseUI = { page: 'main', sel: 0, top: 0 };
    this.saveCampaign();
    this.setState('base');
    Sound.playSong(Sound.SONGS.base);
    if (c.pending.length) { this.openLearn(); return; }   // level-up choices first (skills.js)
    const G = this.galaxyDef();
    if (!c.seen.includes(G.id)) {                           // first visit to a galaxy: Mira's briefing
      c.seen.push(G.id);
      const B = GALAXY_STORY[G.id];
      if (B && !c.loop) this.startBriefing(G.name, B.title, B.pages, () => this.setState('base'));
    }
  },

  // ---- Missions ---------------------------------------------------------------------------
  // mi = -1 is the planet's SUPPLY RAID contract: outside P.missions, so it never counts as cleared.
  makeMission(P, mi) {
    const kind = mi < 0 ? 'convoy' : P.missions[mi];
    let legs = MISSION_KINDS[kind].legs.map(type => ({ type }));
    if (kind === 'strike') {
      legs = P.order === 'sv' ? [{ type: 'side' }, { type: 'capital', boss: true }]
        : [{ type: P.approach || 'normal' }, { type: 'side', boss: true }];
    }
    return { sys: P.sys, planet: P, mi, kind, legs, leg: 0, score0: this.score, bonusCr: 0, cargoCr: 0, replay: mi >= 0 && this.missionDone(P, mi) };
  },

  startMission(mi) {
    const P = this.planetHere(), S = this.systemDef();
    this.mission = this.makeMission(P, mi);
    this.nextAdapt = -1;
    const B = this.planetBriefing(S, P, this.mission.kind);
    this.startBriefing(P.name, B.title, B.pages, () => this.openLoadout());
    Sound.playSong(Sound.SONGS.stage);
  },

  openLoadout() { this.openHangar(); },

  // Cutscene: the carrier leaves orbit and flies down toward the planet.
  startSortie() {
    this.setState('sortie');
    Sound.sfx('takeoff');
  },

  updateSortie() {
    this.stateT++;
    const skip = this.stateT > 20 && Input.just('fire');
    if (this.stateT > 170 || skip) this.startLeg(0);
  },

  startLeg(i) {
    const M = this.mission, L = M.legs[i];
    M.leg = i;
    this.inBase = false;
    this.legBoss = !!L.boss;
    this.raid = L.type === 'raid';
    this.convoy = L.type === 'convoy';
    this.stage = this.difficulty(L.boss);
    this.capLeg = L.type === 'capital';   // a capital leg opens with a vertical approach; the ship comes after it
    this.setupStage(this.raid || this.convoy ? 'side' : this.capLeg ? 'normal' : L.type);
    if (Sound.current !== Sound.SONGS.mission) Sound.playSong(Sound.SONGS.mission);   // keep the groove across legs
    this.startTakeoff();
    if (i > 0) this.say('APPROACH CLEAR. REARMED AND REFUELED. NOW THE ASSAULT ON ' + M.planet.name + '.', 'mira');
  },

  // A leg's enemies (or boss) are gone: head back to the carrier.
  legDone() { this.startLanding(); },

  afterLanding() {
    const M = this.mission;
    if (M.leg < M.legs.length - 1) this.startLeg(M.leg + 1);
    else this.missionComplete();
  },

  missionFailed() {
    saveHi(this.hi);
    this.toast('MISSION FAILED');
    this.arriveBase();
  },

  // ---- Rewards -----------------------------------------------------------------------------
  missionComplete() {
    const c = this.camp, M = this.mission, S = this.systemDef(), P = M.planet, K = MISSION_KINDS[M.kind];
    const mult = (M.replay ? 0.5 : 1) * (1 + c.loop * 0.5);
    const payMul = (1 + 0.1 * this.upLevel('broker')) * (this.hasPassive('salvage') ? 1.2 : 1);
    const xpMul = this.hasPassive('study') ? 1.2 : 1;
    const pay = round10((500 + 140 * S.tier) * K.pay * mult * payMul);
    const combat = round10(((this.score - M.score0) / 40 + M.bonusCr) * payMul);
    const xp = Math.round((120 + 25 * S.tier) * K.pay * mult * xpMul);
    const lines = [['MISSION PAY', pay + ' CR'], ['COMBAT PAY', combat + ' CR']];
    if (M.shotDown && M.shotDown.length) lines.push(['SHOT DOWN', Math.round(M.shotDown.reduce((a, b) => a + b) / M.shotDown.length) + '%']);   // the mission's average
    let money = pay + combat, gain = xp;
    if (M.mi < 0) { const cargo = round10(M.cargoCr * payMul); lines.push(['CARGO', cargo + ' CR']); money += cargo; }
    lines.push(['EXPERIENCE', xp + ' XP']);
    const back = this.returnOrdnance();   // arsenal.js: what you didn't fire goes back to stock
    if (back) lines.push(['ORDNANCE BACK', 'X' + back]);
    const openBefore = SYSTEMS.filter(q => this.systemOpen(q)).map(q => q.id);
    const galBefore = GALAXIES.filter(g => this.galaxyOpen(g)).map(g => g.id);
    const was = { planet: this.planetCleared(P), secured: this.systemSecured(S), next: this.nextPlanet() };
    if (M.mi >= 0) c.cleared[P.id + ':' + M.mi] = true;
    const bonus = (label, m, x) => {
      m = round10(m * (1 + c.loop * 0.5) * payMul); x = Math.round(x * xpMul);
      money += m; gain += x;
      lines.push([label, m + ' CR'], ['', x + ' XP']);
    };
    const planetClear = !was.planet && this.planetCleared(P);
    if (planetClear) bonus('PLANET BONUS', 300 * (1 + S.tier * 0.3), 60 + 10 * S.tier);
    const secured = !was.secured && this.systemSecured(S);
    if (secured) bonus('SYSTEM BONUS', S.bonus.money * 1.5, S.bonus.xp * 1.5);   // the old securing and liberation bonuses in one
    const next = this.nextPlanet();
    const unlocked = [...GALAXIES.filter(g => !galBefore.includes(g.id) && this.galaxyOpen(g)).map(g => 'GALAXY: ' + g.name),
      ...SYSTEMS.filter(q => !openBefore.includes(q.id) && this.systemOpen(q)).map(q => 'SYSTEM: ' + q.name),
      ...(next && next !== was.next ? ['PLANET: ' + next.name] : [])];
    c.money += money;
    c.xp += gain;
    const levels = this.gainLevels();
    this.debrief = { planet: P.name, kind: K.name, lines, total: money, levels, unlocked, planetClear, secured,
      system: S.name, finale: this.isFinale() };
    this.setState('debrief');
    Sound.playSong(Sound.SONGS.victory);
  },

  updateDebrief() {
    this.stateT++;
    if (this.stateT === 150 && this.debrief.levels.length) Sound.sfx('levelup');
    if (this.stateT === 60) Sound.sfx('cash');
    if (this.stateT < 90 || !Input.just('fire')) return;
    Sound.sfx('select');
    if (this.camp.pending.length) this.openLearn();
    else this.leaveDebrief();
  },

  leaveDebrief() {
    if (this.debrief && this.debrief.finale) { this.debrief = null; this.mission = null; this.startEnding(); return; }
    this.debrief = null;
    this.arriveBase();
  },

  drawDebrief(ctx) {
    const D = this.debrief, c = this.camp, center = { align: 'center' };
    NES.box(ctx, 2, 2, 252, 236, C.black, C.gold);
    NES.text(ctx, D.planet, 128, 10, C.gold, { align: 'center', scale: 2, shadow: C.navy });
    NES.text(ctx, D.kind + ' COMPLETE', 128, 30, C.white, center);
    D.lines.forEach(([a, b], i) => {
      if (this.stateT < 20 + i * 12) return;
      NES.text(ctx, a, 32, 44 + i * 10, C.aqua);
      NES.text(ctx, b, 224, 44 + i * 10, C.white, { align: 'right' });
    });
    let y = 48 + D.lines.length * 10;
    if (this.stateT >= 60) {
      NES.text(ctx, 'CREDITS', 32, y, C.gold);
      NES.text(ctx, c.money + ' CR', 224, y, C.gold, { align: 'right' });
      y += 11;
      this.drawXpBar(ctx, 32, y);
      y += 14;
    }
    if (this.stateT >= 150) {
      const msgs = [];
      if (D.levels.length) msgs.push(['LEVEL UP! LV ' + D.levels[D.levels.length - 1], C.lime, true]);
      if (D.planetClear) msgs.push([D.planet + ' CLEARED!', C.gold]);
      if (D.secured) msgs.push([D.system + ' SECURED!', C.gold]);
      for (const u of D.unlocked) msgs.push(['NEW ' + u, C.pink]);
      for (const [m, col, blink] of msgs.slice(0, 5)) {
        if (!blink || (this.t >> 3) & 1) NES.text(ctx, m, 128, y, col, center);
        y += 10;
      }
    }
    if (this.stateT >= 90 && (this.t >> 4) & 1) NES.text(ctx, 'PRESS SPACE / A', 128, 226, C.white, center);
  },

  // XP bar toward the next level.
  drawXpBar(ctx, x, y, w = 120) {
    const c = this.camp;
    NES.text(ctx, 'LV ' + c.level, x, y, C.lime);
    const lo = LEVELS[c.level - 1], hi = LEVELS[c.level];
    if (hi === undefined) { this.drawBar(ctx, x + 40, y + 1, w, 5, 1, C.lime, '#082008'); NES.text(ctx, 'MAX', x + w + 72, y, C.lime, { align: 'right' }); return; }
    this.drawBar(ctx, x + 40, y + 1, w, 5, (c.xp - lo) / (hi - lo), C.lime, '#082008');
    NES.text(ctx, String(c.xp), x + w + 72, y, C.white, { align: 'right' });
  },

  // After the finale's epilogue: the Echo campaign (New Game+). The galaxies reset, everything else stays.
  startNewGamePlus() {
    const c = this.camp;
    c.loop++;
    c.cleared = {};
    c.beats = [];
    const from = c.at;
    c.at = 'earth';
    this.startTravel(from, 'earth');
  },

  // Full-screen campaign screens.
  drawMenuScreen(ctx) {
    switch (this.state) {
      case 'base': this.drawBase(ctx); break;
      case 'sortie': this.drawSortie(ctx); break;
      case 'map': this.drawMapScreen(ctx); break;
      case 'travel': this.drawTravel(ctx); break;
      case 'debrief': this.panel(ctx, () => this.drawDebrief(ctx)); break;
      case 'learn': this.panel(ctx, () => this.drawLearn(ctx)); break;
    }
  },

  // Briefing and loadout at the starbase: the station behind the dialogue.
  drawInBase(ctx) {
    this.drawBaseScene(ctx, 118);
    this.panel(ctx, () => {
      if (this.state === 'intro') this.drawIntro(ctx);
      else if (this.state === 'hangar') this.drawHangar(ctx);
      if (this.radio) this.drawRadio(ctx);
    });
  },

  drawSortie(ctx) {
    const P = this.mission.planet, T = this.stateT;
    const r = Math.round(Math.min(70, 8 + T * 0.4));
    const px = W - 20 - Math.min(60, T * 0.4), sc = this.scenery(P);
    SNES.add(ctx, () => {   // atmosphere: a glow a little larger than the planet
      const g = SNES.glow(40, SNES.mix(sc.haze, '#000000', 0.45)), d = (r + 8) * 2 + 1;
      ctx.drawImage(g, Math.round(px - d / 2), Math.round(120 - d / 2), d, d);
    });
    SNES.globe(ctx, sc.floor, px, 120, r, T * 0.004);
    const s = 0.5 - Math.min(0.2, T * 0.0015);   // the carrier shrinks into the distance
    this.drawCarrierSide(ctx, 30 + T * 0.35 + Math.sin(T * 0.05) * 4, 132 - CAR.sh * s / 2 + Math.sin(T * 0.03) * 3, true, s);
    NES.text(ctx, 'EN ROUTE TO ' + P.name, CX, 20, C.white, { align: 'center' });
    if (T > 20 && (this.t >> 4) & 1) NES.text(ctx, 'A: SKIP', CX, 222, C.gray, { align: 'center' });
  },
});
