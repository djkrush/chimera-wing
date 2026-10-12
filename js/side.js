'use strict';
// Side-scrolling stages, in the style of U.N. Squadron. The ship faces right and flies freely.
// Enemy squads arrive on a timed script (with extra patterns per system). A stronghold's assault ends
// at the system's ground fortress (bosses.js); other side legs just end when their script has played out.
// A GROUND RAID (this.raid) swaps much of the air traffic for tank columns and missile sites. A SUPPLY
// RAID (this.convoy) is a short run at Voss's SAM convoys: unarmed cargo tanks that pay when destroyed.

Object.assign(Game, {
  initSide() {
    this.scroll = 0; this.bgScroll = 0;
    const s = this.stage;
    const kinds = ['migLine', 'migLine', 'migSwoop', 'migRear', 'bomber', 'sam', 'sam', ...this.systemSideKinds()];
    if (s >= 4) kinds.push('tankCol');
    if (s >= 6) kinds.push('gunshipPair');   // M3 machines join the side stages later on
    if (s >= 9) kinds.push('snipers');
    if (this.raid) kinds.push('tankCol', 'tankCol', 'tankCol', 'sam', 'sam', 'sam');
    let events = [{ t: 700, kind: 'methyl' }, { t: 1700, kind: 'methyl' }];
    // ~45-55 seconds before the boss; a side approach (no boss) is a bit shorter
    let dur = (this.legBoss ? 2400 : 1900) + Math.min(s, 12) * 60;
    if (this.convoy) {   // about 30 seconds: four convoys (about 12 cargo tanks), air cover between them, one methylator
      events = [{ t: 900, kind: 'methyl' }, ...[60, 480, 960, 1440].map(t => ({ t, kind: 'convoy' }))];
      kinds.length = 0;
      kinds.push('migLine', 'migSwoop', 'migLine', ...this.systemSideKinds());
      dur = 1800;
    }
    for (let t = this.convoy ? 260 : 90; t < dur; t += this.convoy ? randi(200, 260) : randi(80, 140) - Math.min(s * 3, 40)) {
      let kind = pick(kinds);
      if (kind === 'migRear' && s < 4) kind = 'migSwoop';   // no ambushes from behind in the first mission
      events.push({ t, kind });
    }
    events.sort((a, b) => a.t - b.t);
    if (this.legBoss) events.push({ t: dur + 150, kind: 'boss' });
    this.side = { events, i: 0, t: 0 };
  },

  // Ground scroll per frame: it slows while a fortress passes under you.
  scrollSpeed() { return this.boss ? 1 : 1.5; },

  updateSide() {
    const S = this.side;
    S.t++;
    while (S.i < S.events.length && S.events[S.i].t <= S.t) this.spawnSidePattern(S.events[S.i++].kind);
  },

  spawnSidePattern(kind) {
    const p = this.player;
    switch (kind) {
      case 'migLine': {
        const y = randi(34, 166), amp = pick([0, 16, 28]);
        for (let i = 0; i < 5; i++) this.spawnSideEnemy(this.mixType('fighter'), 'sine', W + 16 + i * 30, y, { amp, ph: i * 0.6 });
        break;
      }
      case 'migSwoop': {
        const y = pick([30, 170]);
        for (let i = 0; i < 4; i++) this.spawnSideEnemy(this.mixType('fighter'), 'swoop', W + 16 + i * 28, y + (y < 100 ? i * 8 : -i * 8));
        break;
      }
      case 'migRear': {
        // ambush from behind, with a warning flashed on the left edge first
        for (let i = 0; i < 3; i++) {
          const y = clamp(p.y + (i - 1) * 30, 28, 180);
          this.spawnSideEnemy('fighter', 'rear', -40 - i * 30, y);
          this.warns.push({ x: 6, y, dir: 0, t: 50 });   // an arrow on the left edge, pointing in
        }
        break;
      }
      case 'bomber':
        this.spawnSideEnemy(this.mixType('bomber'), 'bomber', W + 16, randi(40, 150));
        if (this.stage >= 6) this.spawnSideEnemy(this.mixType('bomber'), 'bomber', W + 80, randi(40, 150));
        break;
      case 'splitterLine': {
        const y = randi(40, 160);
        for (let i = 0; i < 3; i++) this.spawnSideEnemy('splitter', 'sine', W + 16 + i * 32, y, { amp: 20, ph: i * 0.8 });
        break;
      }
      case 'droneSwarm': {
        const y = randi(40, 160);
        for (let i = 0; i < 8; i++) this.spawnSideEnemy('drone', 'swarm', W + 10 + i * 14, y + ((i * 9) % 28) - 14);
        break;
      }
      case 'gunshipPair': {   // two gunships crossing, firing aimed pairs at set points
        const y = randi(40, 120);
        for (let i = 0; i < 2; i++) this.spawnSideEnemy('gunship', 'gunship', W + 20 + i * 50, y + i * 40, { fireXs: [W * 0.75, W * 0.45, W * 0.2] });
        break;
      }
      case 'snipers': {       // two or three slide in to staggered spots at the right edge and snipe
        const n = randi(2, 3);
        for (let i = 0; i < n; i++) this.spawnSideEnemy('sniper', 'park', W + 16 + i * 24, randi(30, 170), { px: W - 40 - i * 28 });
        break;
      }
      case 'armoredPair':
        for (let i = 0; i < 2; i++) this.spawnSideEnemy('armored', 'bomber', W + 20 + i * 70, randi(40, 150));
        break;
      case 'sam': {
        const n = randi(2, 3);
        for (let i = 0; i < n; i++) this.spawnSideEnemy('sam', 'ground', W + 14 + i * 40, SIDE_GROUND - 8);
        break;
      }
      case 'tankCol': {   // a column of tanks rolling along the ground, guns raised
        const n = randi(2, 3 + (this.raid ? 1 : 0));
        for (let i = 0; i < n; i++) this.spawnSideEnemy('tank', 'tank', W + 14 + i * 34, SIDE_GROUND - 6);
        break;
      }
      case 'convoy': {   // cargo tanks rolling along the ground under a pair of MiGs
        const n = randi(2, 4);
        for (let i = 0; i < n; i++) this.spawnSideEnemy('tank', 'tank', W + 14 + i * 34, SIDE_GROUND - 6, { cargo: true, fireAt: 0 });
        for (let i = 0; i < 2; i++) this.spawnSideEnemy(this.mixType('fighter'), 'sine', W + 40 + i * 40, randi(50, 120), { amp: 16, ph: i });
        break;
      }
      case 'methyl':
        this.spawnSideEnemy('methyl', 'methyl', W + 12, randi(40, 170));
        break;
      case 'boss': {
        const id = this.missionBoss();
        this.boss = this.makeBoss(id);
        if (id === 'bunker') this.say(VOSS.sideBoss);
        else this.say('BASE AHEAD: THE ' + BOSSES[id].name + '!', 'mira');
        Sound.playSong(Sound.SONGS.boss);
        break;
      }
    }
  },

  spawnSideEnemy(type, beh, x, y, extra = {}) {
    const s = this.stage;
    const hp = this.enemyHp({ fighter: 1, bomber: 4 + Math.floor(s / 6), methyl: 3, sam: 2, splitter: 2, drone: 1,
      armored: 6 + Math.floor(s / 5), tank: 3 + Math.floor(s / 6), gunship: 4, sniper: 3, heavy: 12 + s / 2 }[type]);
    const acetyl = type !== 'sam' && type !== 'tank' && s >= 2 && Math.random() < this.acetylChance();
    const base = beh === 'rear' ? 2.8 : Math.min(1.8 + s * 0.05, 3);
    const e = {
      type, hp, maxHp: hp, x, y, vx: 0, vy: 0, state: 'side', beh, st: 0,
      hd: beh === 'rear' ? 0 : Math.PI, spd: base * (acetyl ? 1.2 : 1),
      ang: beh === 'rear' ? Math.PI / 2 : -Math.PI / 2,
      slot: null, wave: -1, acetyl, holding: -1, flash: 0, fireYs: [], t: randi(0, 60), dead: false,
      fireAt: Math.random() < (s >= 2 ? 0.5 : 0.35) ? randi(40, 110) : 0,
      ...extra,
    };
    if (type === 'sam' || type === 'tank') e.face = 0;
    if (e.ammo === undefined) e.ammo = this.ammoFor(e);
    this.tally.n++;
    this.enemies.push(e);
    return e;
  },

  updateSideEnemy(e) {
    const p = this.player;
    e.st++;
    switch (e.beh) {
      case 'sine':
        e.vx = -e.spd;
        e.vy = e.amp ? Math.cos(e.st * 0.06 + e.ph) * e.amp * 0.06 : 0;
        break;
      case 'swoop':
        // fly in, then curve toward the player for about a second
        if (e.st > 25 && e.st < 85 && p.alive) {
          e.hd += clamp(angDiff(e.hd, Math.atan2(p.y - e.y, p.x - e.x)), -0.05, 0.05);
        }
        e.vx = Math.cos(e.hd) * e.spd;
        e.vy = Math.sin(e.hd) * e.spd;
        break;
      case 'rear':
        if (e.x < p.x && p.alive) e.hd += clamp(angDiff(e.hd, Math.atan2(p.y - e.y, 200)), -0.02, 0.02);
        e.vx = Math.cos(e.hd) * e.spd;
        e.vy = Math.sin(e.hd) * e.spd;
        if (e.st === 70) this.enemyFire(e);
        break;
      case 'swarm':   // drones: fast, and they drift toward your altitude
        e.vx = -e.spd * 1.3;
        e.vy = p.alive ? clamp((p.y - e.y) * 0.02, -0.6, 0.6) : 0;
        break;
      case 'bomber':
        e.vx = -0.5;
        e.vy = Math.sin(e.st * 0.02) * 0.3;
        if (e.st % 100 === 50 && e.x < W - 10 && this.spendAmmo(e)) this.spreadShot(e.x - 14, e.y, 3, 0.25, 2);   // a fan spends one round
        break;
      case 'ground':
        e.vx = -this.scrollSpeed();   // moves with the ground
        e.vy = 0;
        if (e.x < W - 8 && e.x > 30 && e.st % Math.max(70, 110 - this.stage * 4) === 0) this.enemyFire(e);
        break;
      case 'tank':   // drives slowly right against the scroll, so it crawls across the screen
        e.vx = 0.5 - this.scrollSpeed();
        e.vy = 0;
        if (e.x < W - 8 && e.x > 20 && e.st % Math.max(60, 100 - this.stage * 3) === 30) this.enemyFire(e);
        break;
      case 'gunship':   // steady crossing; an aimed pair each time it passes a fire point
        e.vx = -e.spd * 0.7;
        e.vy = Math.sin(e.st * 0.03) * 0.4;
        if (e.fireXs.length && e.x < e.fireXs[0]) { e.fireXs.shift(); this.enemyFire(e, this.gunshipKind(e), 2, 0.14); }
        break;
      case 'park':      // slides in to its spot, snipes until it runs dry, then backs off (Typhoon Force)
        if (e.phase === 'out') { e.vx = 1.2; e.vy = -0.4; break; }
        e.vx = clamp((e.px - e.x) * 0.06, -2, 0); e.vy = 0;
        if (e.vx > -0.1) this.parkFire(e);
        break;
      case 'methyl':
        this.updateSideMethyl(e);
        return;
    }
    e.x += e.vx;
    e.y += e.vy;
    if (e.fireAt && e.st === e.fireAt && e.x < W - 10) this.enemyFire(e);
    const gone = (e.vx < 0 && e.x < -30) || (e.vx > 0 && e.x > W + 30) || e.y < -40 || e.y > H + 20;
    if (gone) e.dead = true;
  },

  // A parked sniper (side and vertical): a 3-round burst (8 frames apart) every 100 frames; once dry it leaves.
  parkFire(e) {
    e.pt = (e.pt || 0) + 1;
    const ph = e.pt % 100;
    const seek = this.vband() >= 2;   // from band C: seekers, two to a burst
    if (e.pt > 20 && (ph === 0 || ph === 8 || (ph === 16 && !seek))) this.enemyFire(e, seek ? 'seek' : 'aim', 1);
    if (e.ammo <= 0 && ph === 40) e.phase = 'out';
  },

  // Methylator: parks at the right, lines up with the player and fires a leftward silencing beam.
  // If it gets away while carrying a gene, that form stays silenced until the mission ends.
  updateSideMethyl(e) {
    const p = this.player;
    if (!e.phase) e.phase = 'in';
    if (e.phase === 'in') {
      const tx = 200, ty = clamp(p.alive ? p.y : 110, 30, 180);
      const dx = tx - e.x, dy = ty - e.y, d = Math.hypot(dx, dy);
      if (d < 2 || e.st > 240) {
        e.phase = 'beam'; e.beamT = 0; e.face = -Math.PI / 2; e.vx = 0; e.vy = 0;
      } else {
        const sp = Math.min(1.8, d * 0.08 + 0.5);
        e.vx = dx / d * sp; e.vy = dy / d * sp;
        e.x += e.vx; e.y += e.vy;
      }
    } else if (e.phase === 'beam') {
      const T = ++e.beamT;
      if (T % 10 === 1 && T < 150) Sound.sfx('beam');
      e.beamExt = T < 30 ? T / 30 : T < 150 ? 1 : Math.max(0, 1 - (T - 150) / 25);
      if (T < 150 && p.alive) e.y += clamp((p.y - e.y) * 0.02, -0.3, 0.3);   // slowly tracks you
      if (e.beamExt >= 1 && T < 150 && p.alive && p.invuln <= 0 && e.holding < 0) {
        const x0 = e.x - 16;
        if (p.x < x0 && Math.abs(p.y - e.y) < 3 + (x0 - p.x) * 0.28 - 2) this.silenceForm(e);
      }
      if (T >= 175) { e.phase = 'out'; e.beamExt = 0; }
    } else {
      e.vx = 1; e.vy = 0;   // backs away to the right, still facing you
      e.x += e.vx;
      if (e.x > W + 30) e.dead = true;
    }
  },

  // A cargo tank destroyed on a supply raid: its SAM is worth credits, more in later systems.
  cargoKill(e) {
    const M = this.mission, cr = 40 + 15 * this.systemDef().tier;
    if (!M) return;
    M.cargoCr += cr;
    this.popup(e.x, e.y - 14, '+' + cr + ' CR', C.gold);
    Sound.sfx('cash');
  },

  // The trailer a convoy tank tows: a banded SAM canister on two wheels.
  drawCargo(ctx, e) {
    const x = Math.round(e.x) + 12, y = Math.round(e.y) - 4;
    ctx.fillStyle = C.gray; ctx.fillRect(x - 3, y + 5, 3, 1);   // tow bar
    NES.box(ctx, x, y, 12, 8, C.gold, C.brown);
    ctx.fillStyle = C.yellow; ctx.fillRect(x + 2, y + 2, 8, 1);
    ctx.fillStyle = C.maroon; ctx.fillRect(x + 5, y + 1, 2, 6);
    NES.disc(ctx, x + 3, y + 9, 1, C.black); NES.disc(ctx, x + 9, y + 9, 1, C.black);
  },

  // SNES parallax landscape (scenery.js).
  drawSideBG(ctx) { this.drawSideLayers(ctx); },
});
