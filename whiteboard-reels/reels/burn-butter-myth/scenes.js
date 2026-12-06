// "Butter on a burn" Facebook Reel, 1080x1920. Drawing zone x 65-1015, y 269-1065 (captions sit at 1150).
// Facts: Mayo Clinic burns first aid (cool, not cold, running water about 10 min; no butter: it holds heat and may carry
// bacteria; no ice: it can damage tissue; emergency care for large or deep burns and burns on the face or hands);
// AAFP and Cleveland Clinic (no butter, no ice). Every object is a photoreal Blender render (OBJ).
const WT = (ctx, li, w) => {
  const hit = (ctx.scene.lines[li].words || []).find(x => x.w.replace(/[^0-9a-z]/gi, '').toLowerCase().startsWith(w.toLowerCase()));
  if (!hit) throw new Error(`word "${w}" not found in ${ctx.scene.id} line ${li}`);
  return hit.start;
};
const X = (cx, cy, r) => line(cx - r, cy - r, cx + r, cy + r, .8) + line(cx + r, cy - r, cx - r, cy + r, .8);

window.SCENES = {
  hook(A, ctx) {
    // First frame: the real butter stick is already being drawn; "STOP" slams in on the word, a red X crosses it.
    OBJ('butter', 540, 640, 0.02, 1.0, { s: 1.45 });
    const stop = WT(ctx, 0, 'stop') - .06;
    T('Butter on a burn?', 540, 370, 84, 0.05, .3, { slam: true, c: INK });   // readable on mute from the first second
    T('STOP', 540, 905, 130, stop, .3, { slam: true, c: RED });
    P(X(540, 640, 170), stop + .15, .35, { c: RED, w: 14 });
    SHAKE(stop + .3, .25, 6);
    // It traps the heat: heat lines rise off the butter.
    const heat = WT(ctx, 0, 'heat') - .1;
    [440, 540, 640].forEach((x, i) => P(`M ${x} 555 C ${x - 25} 528 ${x + 25} 500 ${x} 470`, heat + i * .06, .3, { c: RED, w: 7 }));
    T('it traps the heat', 540, 1010, 56, heat - .05, .45, { c: INK });
  },

  why(A, ctx) {
    // Butter may carry germs; then ice gets crossed out too.
    OBJ('butter', 300, 520, A(0, 0), .9, { s: .85 });
    T('may carry germs', 700, 540, 54, A(0, .45), .5, { c: RED });
    const ice = WT(ctx, 1, 'ice') - .1;
    OBJ('ice', 540, 840, ice, .9, { s: 1.05 });
    P(X(540, 840, 130), A(1, .55), .3, { c: RED, w: 12 });
    T('ice? no.', 840, 1000, 58, A(1, .6), .35, { c: RED, pop: true });
  },

  fix(A, ctx) {
    T('What works?', 540, 390, 96, A(0, 0), .4, { slam: true, c: INK });
    OBJ('faucet', 380, 720, A(1, 0), 1.1, { s: 1.3 });
    T('cool, not cold', 760, 560, 58, WT(ctx, 1, 'cool') - .05, .45, { c: BLUE });
    const ten = WT(ctx, 1, '10') - .06;
    N(0, 10, 760, 760, 170, ten - .5, .5, { suffix: '', c: GREEN, pulse: true, slam: true });
    T('minutes', 760, 840, 60, ten + .05, .3, { c: GREEN, pop: true });
    HERO(ten + .05, 760, 700, { r: 80, amp: 7 });
  },

  doctor(A, ctx) {
    T('See a doctor if:', 540, 400, 80, A(0, 0), .4, { c: RED });
    [['big', 'big'], ['deep', 'deep'], ['face or hands', 'face']].forEach(([s, w], i) => {
      const at = WT(ctx, 0, w) - .08, y = 560 + i * 150;
      P(rect(190, y - 55, 70, 70, 1), at, .2, { w: 6 });
      T(s, 300, y, 64, at + .05, .3, { anchor: 'start' });
      P(poly([[202, y - 20], [222, y + 2], [250, y - 44]], false, .5), at + .25, .15, { c: RED, w: 9 });
      CUE('tick', at + .35);
    });
  },

  cta(A) {
    T('What did your family use?', 540, 400, 66, A(0, 0), .6);
    P(rect(90, 500, 400, 330, 2), A(0, .1), .3, { c: GOLD });
    OBJ('butter', 290, 650, A(0, .12), .8, { s: .7 });
    T('butter', 290, 790, 56, A(0, .3), .25, { c: GOLD, pop: true });
    T('or', 540, 680, 54, A(0, .42), .1, { c: GRAY, pop: true });
    P(rect(590, 500, 400, 330, 2), A(0, .45), .3, { c: BLUE });
    T('toothpaste', 790, 690, 60, A(0, .55), .3, { c: BLUE, pop: true });
    T('Neither works. Use cool running water.', 540, 925, 40, A(0, .75), .45, { c: GREEN });
    T('General info, not medical advice.', 540, 990, 38, A(0, .8), .4, { c: GRAY });
  },
};
