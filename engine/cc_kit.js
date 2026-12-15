/* cc_kit.js — reusable stage helpers + props for Pencil Cartel stories (loaded after cc_props.js).
 * Use in story.js:  const { FL, bg, night, A, crowd, heads, bomb, letter, ... } = window.KIT;
 * Everything here is drawn with the engine (CC/P), in the channel look. */
(function () {
  const TM = window.TM, CC = TM.CC, P = CC.P, PAL = CC.PAL, INK = CC.INK, W = TM.W, H = TM.H;
  const FL = 880;
  // every character gets a skin tone unless one is given (varied, deterministic by preset name)
  const _char = CC.char; CC.char = (n, o) => _char(n, Object.assign({ skin: CC.SKINS[String(n || '').length % CC.SKINS.length] }, o || {}));
  /* ---------- look: muted channel palette; bg(ctx, i) cycles by shot index ---------- */
  const BGS = ['#D9D8D3', '#A9BCD6', '#E9DDB5', '#CFC6BA', '#B7C8AE', '#DCCBB8', '#C4D1DF', '#E2D3C2'];
  const FLS = ['#A9A49A', '#7E8FA6', '#BFA779', '#9C8E7C', '#879A7E', '#A88F74', '#8D9BAD', '#B09A80'];
  const bg = (ctx, i, o) => { o = o || {}; const k = (i || 0) % BGS.length; CC.bg(ctx, o.col || BGS[k], { floor: o.noFloor ? null : (o.floor || FL), floorCol: o.floorCol || FLS[k] }); };
  const night = (ctx) => CC.bg(ctx, '#2B3550', { floor: FL, floorCol: '#1E2433' });
  /* ---------- actors: A() = one actor 1.56x on the floor; crowd()/heads() = groups ---------- */
  const CROWD = ['investor', 'woman', 'investor2', 'grandma', 'analyst', 'worker', 'reporter', 'son'].map((n, i) => CC.char(n, { skin: CC.SKINS[i] }));
  const A = (ctx, s, ch, x, base, track) => { const b = Object.assign({ x, y: FL, s: 1.3 }, base || {}); if (!b.noLegs) b.s *= 1.2; return CC.actor(ctx, s, ch, b, track || []); };
  const heads = (ctx, s, n, t0, expr, o) => { o = o || {}; for (let i = 0; i < n; i++) CC.actor(ctx, s, CROWD[(i + (o.off || 0)) % CROWD.length], { x: (o.x0 || 160) + i * (o.dx || 230), y: H + 200, s: o.s || 1.0, expr: expr || 'happy', noLegs: true }, [{ at: t0 + i * 0.07, popIn: true }].concat(o.track ? o.track(i) : [])); };
  const crowd = (ctx, s, n, x0, dx, expr, trackFn, sc) => { const out = []; for (let i = 0; i < n; i++) out.push(CC.actor(ctx, s, CROWD[i % CROWD.length], { x: x0 + i * dx, y: FL, s: (sc || 1.0) * 1.15, expr: expr || 'neutral' }, trackFn ? trackFn(i) : [])); return out; };
  /* ---------- props ---------- */
  const bomb = (c, o) => { o = o || {}; const r = o.r || 110;
    CC.circle(c, 0, -r, r, '#2E2E2E', 6); CC.circle(c, -r * 0.35, -r * 1.35, r * 0.18, '#6A6A6A', 0);
    CC.rect(c, -r * 0.25, -r * 2.15, r * 0.5, r * 0.3, '#555', 5, 4);
    const fu = o.fuse == null ? 1 : o.fuse; CC.line(c, [0, -r * 2.15, r * 0.3, -r * 2.5, r * 0.15, -r * 2.8].map((v, k) => v), 6, PAL.brown, fu, true);
    if (o.spark !== false) P.star(c, r * 0.15 + (o.t ? Math.sin(o.t * 30) * 6 : 0), -r * 2.85, 26, PAL.yellow);
    if (o.label) { CC.rect(c, -r * 0.7, -r * 1.25, r * 1.4, r * 0.55, PAL.white, 4, 6); CC.text(c, o.label, 0, -r * 0.97, r * 0.32, PAL.red, { font: 'PMarker', maxW: r * 1.3 }); } };
  const letter = (c, o) => { o = o || {}; const w = o.w || 260, h = o.h || 170;
    if (o.open) { CC.rect(c, -w * 0.42, -h * 1.55, w * 0.84, h * 1.15, PAL.white, 4.5, 3);
      if (o.text) CC.text(c, o.text, 0, -h * 1.25, o.size || 34, o.col || PAL.red, { font: 'PMarker', maxW: w * 0.78 });
      for (let i = 0; i < 3; i++) CC.line(c, [-w * 0.32, -h * 0.95 + i * 22, w * 0.3 - i * 20, -h * 0.95 + i * 22], 3.5, PAL.greyDk); }
    CC.rect(c, -w / 2, -h, w, h, '#F1E3C4', 5, 4); CC.line(c, [-w / 2, -h, 0, -h * 0.45, w / 2, -h], 4.5, INK);
    if (o.label) CC.text(c, o.label, 0, -h * 0.25, 26, INK, { font: 'PMarker', maxW: w * 0.9 }); };
  const ladder = (c, o) => { o = o || {}; const n = o.n || 30, h = o.h || 700, w = 110, hl = o.hl || 5;
    CC.line(c, [-w / 2, 0, -w / 2, -h], 8); CC.line(c, [w / 2, 0, w / 2, -h], 8);
    for (let i = 1; i <= n; i++) { const y = -i * h / (n + 1); CC.line(c, [-w / 2, y, w / 2, y], i <= hl ? 9 : 5, i <= hl ? PAL.green : INK); } };
  const car = (c, o) => { o = o || {}; const col = o.col || PAL.red;
    CC.poly(c, [-170, -40, -150, -95, -80, -150, 70, -150, 120, -95, 175, -85, 180, -40], col, 5); CC.rect(c, -70, -138, 60, 40, '#C9D9E3', 4, 4); CC.rect(c, 5, -138, 60, 40, '#C9D9E3', 4, 4);
    CC.circle(c, -100, -38, 38, '#333', 5); CC.circle(c, 110, -38, 38, '#333', 5); CC.circle(c, -100, -38, 14, '#AAA', 3); CC.circle(c, 110, -38, 14, '#AAA', 3); };
  const condo = (ctx, x, o) => { o = o || {}; P.skyscraper(ctx, x, o.y == null ? FL : o.y, { w: o.w || 230, h: o.h || 640, col: o.col || PAL.slate, lit: o.lit, seed: o.seed || 3, antenna: o.antenna, sign: o.sign, win: o.win }); };
  const darkTower = (ctx, x, h, seed, litN) => { const w = 240; condo(ctx, x, { w, h, col: '#3D4660', win: '#262C3E', seed });
    for (let k = 0; k < (litN || 2); k++) { const cols = 4, rows = Math.floor((h - 40) / 62); const r = Math.floor(CC.hash(seed, k, 9) * rows), i = Math.floor(CC.hash(seed, k, 4) * cols);
      CC.rect(ctx, x - w / 2 + (i + 0.24) * (w / cols), FL - h + 26 + r * 62, w / cols * 0.52, 32, '#F3D46A', 3); } };
  const board = (ctx, s, str, x, y, t0, o) => CC.callout(ctx, str, x, y, s.lt, t0 || 0.2, Object.assign({ size: 70 }, o || {}));
  const big = (ctx, s, str, x, y, t0, size, col, o) => CC.word(ctx, str, x, y, size || 110, col || PAL.red, s.lt, t0 || 0.2, o);
  const rateSign = (c, txt, col) => { CC.rect(c, -150, -120, 300, 120, PAL.white, 5, 10); CC.text(c, txt, 0, -60, 62, col || PAL.green, { font: 'PMarker', maxW: 270 }); };
  const calendar = (c, txt, col) => { CC.rect(c, -110, -230, 220, 230, PAL.white, 5, 8); CC.rect(c, -110, -230, 220, 60, col || PAL.red, 5, 8); CC.text(c, txt, 0, -95, 54, INK, { font: 'PMarker', maxW: 200 }); for (const sx of [-1, 1]) CC.rect(c, sx * 55 - 8, -250, 16, 40, PAL.greyDk, 3, 4); };
  const chartUp = (ctx, s, x, y, w, h, t0, col, pts) => P.lineChart(ctx, x, y, w, h, pts || [[0, 0.05], [0.3, 0.2], [0.55, 0.45], [0.8, 0.7], [1, 0.95]], CC.prog(CC.q(s.lt), t0 || 0.2, 1.0), { col: col || PAL.red });
  const chartDown = (ctx, s, x, y, w, h, t0, col) => P.lineChart(ctx, x, y, w, h, [[0, 0.9], [0.25, 0.75], [0.5, 0.55], [0.75, 0.35], [1, 0.12]], CC.prog(CC.q(s.lt), t0 || 0.2, 1.0), { col: col || PAL.green });
  const tag = (c, txt, col) => { CC.poly(c, [-90, -40, 60, -40, 100, 0, 60, 40, -90, 40], col || PAL.yellow, 5); CC.circle(c, -60, 0, 9, PAL.white, 3); CC.text(c, txt, 10, 2, 40, INK, { font: 'PMarker', maxW: 140 }); };
  const bankSign = (ctx, x, label, y) => P.bank(ctx, x, y || FL, { s: 0.9, label: label || 'BANK', col: PAL.cream });
  const tv = (c, draw) => { CC.rect(c, -200, -280, 400, 260, '#2A2A2A', 6, 14); CC.rect(c, -180, -262, 360, 224, '#CFE3EE', 4, 6); CC.line(c, [-60, -20, -90, 30], 6); CC.line(c, [60, -20, 90, 30], 6); if (draw) { c.save(); c.translate(0, -150); draw(c); c.restore(); } };
  const restaurant = (ctx, x, open) => { CC.rect(ctx, x - 230, FL - 380, 460, 380, PAL.cream, 5, 4); CC.rect(ctx, x - 250, FL - 430, 500, 70, PAL.red, 5, 6); CC.text(ctx, 'DINER', x, FL - 395, 50, PAL.white, { font: 'PMarker' }); CC.rect(ctx, x - 180, FL - 300, 160, 130, '#C9D9E3', 4); CC.rect(ctx, x + 40, FL - 250, 100, 250, PAL.brown, 4); if (open === false) { CC.rect(ctx, x - 160, FL - 270, 120, 60, PAL.white, 4, 4); CC.text(ctx, 'CLOSED', x - 100, FL - 240, 28, PAL.red, { font: 'PMarker' }); } };
  const pedal = (c, txt, col, press) => { c.save(); c.rotate(press ? 0.25 : 0); CC.rect(c, -70, -200, 140, 200, col, 5, 16); for (let i = 0; i < 4; i++) CC.line(c, [-45, -165 + i * 40, 45, -165 + i * 40], 4, INK); c.restore(); CC.text(c, txt, 0, 50, 46, INK, { font: 'PMarker' }); };
  const escalator = (ctx, s) => { CC.poly(ctx, [200, FL, 1700, 240, 1760, 300, 300, FL + 40], '#9AA3AB', 6); const off = (CC.q(s.lt) * 120) % 100;
    for (let i = 0; i < 16; i++) { const k = (i * 100 + off) / 1600; CC.line(ctx, [220 + k * 1500, FL - k * 640 - 10, 280 + k * 1500, FL - k * 640 + 20], 4, '#666'); } };
  window.KIT = { FL, BGS, FLS, bg, night, CROWD, A, heads, crowd, bomb, letter, ladder, car, condo, darkTower, board, big, rateSign, calendar, chartUp, chartDown, tag, bankSign, tv, restaurant, pedal, escalator };
})();
