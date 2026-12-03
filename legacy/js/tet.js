'use strict';
// TET capsules. TET enzymes start the removal of methyl marks from DNA, so a capsule
// demethylates one silenced form. Acetylated (gold) planes sometimes drop one.
// Capsules drift backward: down in vertical stages, left in side missions. A pickup's kind is 'tet' or
// 'cell' (a shield cell, the squadron bonus in traffic.js).

Object.assign(Game, {
  dropTet(e) {
    const p = this.player;
    const need = p.silenced.some(s => s);
    const more = (this.hasPassive('magnet') ? 1.5 : 1) * (1 + 0.25 * this.upLevel('scanner'));   // TET MAGNET, TET SCANNER
    if (Math.random() >= (need ? 0.6 : 0.2) * more) return;
    const [vx, vy] = this.orient(0, 0.7);
    this.pickups.push({ kind: 'tet', x: e.x, y: e.y, vx, vy, t: 0 });
  },

  // The squadron bonus: a shield cell (+1 shield, or 500 points at full).
  dropCell(x, y) {
    const [vx, vy] = this.orient(0, 0.6);
    this.pickups.push({ kind: 'cell', x, y, vx, vy, t: 0 });
  },

  updatePickups() {
    const p = this.player;
    for (const q of this.pickups) {
      q.t++;
      q.x += q.vx;
      q.y += q.vy;
      if (q.kind === 'chip') { q.vx *= 0.94; q.vy = q.vy * 0.94 + 0.03; }   // gold chips fall a little, then hang
      if (q.life && q.t > q.life) q.dead = true;
      const d = Math.hypot(p.x - q.x, p.y - q.y);
      if (this.hasPassive('magnet') && p.alive && d < 90 && d > 1) { q.x += (p.x - q.x) / d * 2.5; q.y += (p.y - q.y) / d * 2.5; }
      if (q.x < -8 || q.x > W + 8 || q.y > H + 8) q.dead = true;
      else if (p.alive && Math.abs(q.x - p.x) < 13 && Math.abs(q.y - p.y) < 13) { q.dead = true; if (q.kind === 'cell') this.collectCell(q); else if (q.kind === 'chip') this.collectChip(q); else this.collectTet(q); }
    }
    this.pickups = this.pickups.filter(q => !q.dead);
  },

  collectTet(q) {
    const p = this.player;
    // Prefer a form no methylator is carrying: shooting the carrier gets that one back anyway.
    const held = new Set(this.enemies.filter(e => !e.dead && e.holding >= 0).map(e => e.holding));
    const silenced = [0, 1, 2].filter(f => p.silenced[f]);
    const f = silenced.find(g => !held.has(g)) ?? silenced[0];
    this.spark(q.x, q.y, C.lime, 8);
    if (f === undefined) {
      this.addScore(1000);
      this.popup(q.x, q.y - 8, 'TET 1000', C.lime);
      Sound.sfx('select');
      this.hint('tetSpare');
      return;
    }
    for (const e of this.enemies) if (e.holding === f) e.holding = -1;
    this.restoreForm(f);
    this.hint('tet');
  },

  // A gold chip from a fortress's or capital ship's hidden bonus.
  collectChip(q) {
    this.spark(q.x, q.y, C.gold, 6);
    this.addScore(1000);
    this.popup(q.x, q.y - 8, '1000', C.gold);
    Sound.sfx('cash');
  },

  collectCell(q) {
    this.spark(q.x, q.y, C.sky, 8);
    if (this.shields < this.maxShields()) {
      this.shields++;
      this.popup(q.x, q.y - 8, 'SHIELD +1', C.lime);
      Sound.sfx('oneup');
    } else {
      this.addScore(500);
      this.popup(q.x, q.y - 8, '500', C.sky);
      Sound.sfx('select');
    }
  },

  // A gold bar: three shades and a glint.
  drawChip(ctx, q) {
    const x = Math.round(q.x) - 4, y = Math.round(q.y) - 2;
    ctx.fillStyle = C.brown; ctx.fillRect(x, y + 1, 9, 4);
    ctx.fillStyle = C.gold; ctx.fillRect(x + 1, y, 7, 4);
    ctx.fillStyle = C.yellow; ctx.fillRect(x + 2, y + 1, 4, 1);
    if ((this.t >> 3) % 4 === 0) { ctx.fillStyle = C.white; ctx.fillRect(x + 6, y, 1, 1); }
  },

  drawPickups(ctx) {
    for (const q of this.pickups) {
      if (q.t > 20 && q.t % 16 < 3) continue;   // blink so it stands out from bullets
      if (q.life && q.t > q.life - 60 && (q.t >> 2) & 1) continue;   // and faster as it runs out
      if (q.kind === 'chip') { this.drawChip(ctx, q); continue; }
      NES.draw(ctx, q.kind === 'cell' ? SPR.cell : SPR.tet, q.x, q.y);
    }
  },
});
