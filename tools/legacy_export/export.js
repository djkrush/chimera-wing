'use strict';
// Runs inside the browser game's own page, added by tools/legacy_export/import.py (legacy/ is not edited).
// Posts the game's finished pictures to the tool as PNG files: the CHIMERA, the enemies named in the
// configuration, the font drawn onto a sheet, and one screenshot of a stage with the ship left out.
// The page's own frame loop is stopped by the prelude, so the game only moves when this steps it.
(async () => {
  const CFG = __CONFIG__;
  const post = (path, body) => fetch(path, { method: 'POST', body });
  const png = canvas => new Promise(done => canvas.toBlob(done, 'image/png'));
  const send = async (name, canvas) => post('/save?name=' + encodeURIComponent(name), await png(canvas));
  try {
    // ---- the CHIMERA: three forms from above, their banking frames, and from the side ----
    const hull = SPR.hulls[0];
    for (let f = 0; f < CFG.forms.length; f++) {
      const base = 'ships/chimera_' + CFG.forms[f];
      await send(base + '_top', hull.top.normal[f]);
      for (let i = 0; i < 2; i++) {
        await send(base + '_top_bank_l' + (i + 1), hull.top.bankL[f][i]);
        await send(base + '_top_bank_r' + (i + 1), hull.top.bankR[f][i]);
      }
      await send(base + '_side', hull.side.normal[f]);
    }
    // ---- enemies: from above and from the side, two engine frames each ----
    for (const type of CFG.enemies) {
      const e = SPR.enemy[type];
      if (!e) throw new Error('the browser game has no enemy called ' + type);
      for (let i = 0; i < 2; i++) {
        await send('enemies/' + type + '_top_' + i, e.normal[i]);
        await send('enemies/' + type + '_side_' + i, e.side.normal[i]);
      }
    }
    // ---- the font: every character NES.text can draw, one per cell, in one named color ----
    const chars = CFG.fontChars.split('').filter(ch => {      // only what the game really draws
      const probe = SNES.layer(8, 10, g => NES.text(g, ch, 1, 1, NES.C[CFG.fontColor]));
      return probe.getContext('2d').getImageData(0, 0, 8, 10).data.some(v => v);
    });
    const [cw, ch] = CFG.fontCell, cols = CFG.fontColumns;
    const sheet = SNES.layer(cols * cw, Math.ceil(chars.length / cols) * ch, g => chars.forEach((c, i) =>
      NES.text(g, c, (i % cols) * cw + 1, Math.floor(i / cols) * ch + 1, NES.C[CFG.fontColor])));
    await send('font/legacy_font', sheet);
    await post('/font', JSON.stringify({ chars: chars.join('') }));
    // ---- a screenshot: Earth's first stage at a fixed tick, the ship not drawn ----
    const screen = document.getElementById('screen'), ctx = screen.getContext('2d');
    let played = 0;
    for (let i = 0; i < CFG.maxTicks && played < CFG.playTicks; i++) {
      if (Game.radio) Game.nextRadio();
      Input.update();
      Game.update();
      if (Game.state === 'play') played++;
    }
    if (played < CFG.playTicks) throw new Error('the stage never reached play: state ' + Game.state);
    const drawShip = Game.drawShip;
    Game.drawShip = () => {};
    Game.draw(ctx);
    Game.drawShip = drawShip;
    await send('screenshot', screen);
    const p = Game.player;
    await post('/shot', JSON.stringify({ ship: [Math.round(p.x), Math.round(p.y)], tick: played, size: [screen.width, screen.height] }));
    await post('/done', 'ok');
  } catch (err) {
    await post('/done', String(err && err.stack || err));
  }
})();
