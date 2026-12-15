/* story.js template — one acted shot per narration line.
 * Fill SH with sh(i, (ctx, s) => {...}, opts) for every cue index i (0..N-1).
 * tools/build_story.py replaces __CUES__ and __DUR__ from cues.json and the voice length.
 * Shot opts: { cam: CC.cam.punch(...)|push|pan|zoom|hold, whip: 'left'|'right', noDrift: true, drift: 0.06, fadeOut: 0.8 }
 * Every shot WITHOUT its own cam slowly pushes in (drift) so no frame is ever static. */
(function () {
  const TM = window.TM, CC = TM.CC, P = CC.P, PAL = CC.PAL, INK = CC.INK, W = TM.W, H = TM.H;
  const { FL, bg, night, A, crowd, heads, CROWD, bomb, letter, ladder, car, condo, darkTower, board, big, rateSign, calendar,
          chartUp, chartDown, tag, bankSign, tv, restaurant, pedal, escalator } = window.KIT;
  const CUES = __CUES__;
  const DUR = __DUR__;
  const SH = {}, OPT = {};
  const sh = (i, f, o) => { SH[i] = f; OPT[i] = o || {}; };

  /* ---------- cast: recurring characters, each with a skin tone + one signature colour ---------- */
  const HERO = CC.char('investor', { skin: '#F2C7A0', shirt: PAL.blue, hair: 'short', hairCol: '#5A3E28', glasses: 'square' });
  const PARTNER = CC.char('woman', { skin: '#C68E62', shirt: '#4FA39A', hair: 'long', hairCol: '#3A2618' });
  const BANKER = CC.char('banker', { skin: '#F0C29C' });

  /* ---------- shots ---------- */
  sh(0, (ctx, s) => { bg(ctx, 0);
    A(ctx, s, HERO, 600, { expr: 'worried' }, [{ at: 0.2, pose: 'face', fx: 'sweat' }]);
    big(ctx, s, '+$800', 1300, 300, 0.4, 150, PAL.red);
  }, { cam: CC.cam.punch(900, 520, 1.2, 0.4) });
  // sh(1, ...), sh(2, ...) — one per cue

  /* ---------- assemble (keep) ---------- */
  const shots = [];
  CUES.forEach(([a, b, t], i) => {
    const f = SH[i] || ((ctx, s) => { bg(ctx, i); CC.text(ctx, '#' + i + ' ' + t, W / 2, H / 2, 40, INK, { maxW: W - 200 }); });
    shots.push(Object.assign({ start: a, end: i === CUES.length - 1 ? DUR : b, draw: f }, OPT[i] || {}));
  });
  if (CUES[0][0] > 0) shots[0].start = 0;
  TM.config({ fps: 30, duration: DUR, shots, phrases: TM.phrasesFromCues(CUES.map(([s, e, text]) => ({ s, e, text })), 6) });
  TM.CAPTIONS = false;
})();
