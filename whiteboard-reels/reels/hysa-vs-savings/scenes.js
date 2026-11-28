// "HYSA vs big-bank savings" Facebook Reel, 1080x1920. Drawing zone: x 65-1015, y 269-1065.
// Money math: $10,000, APY compounding. Big bank 0.01%, U.S. average 0.39%, HYSA 4.00%, inflation 3.7%.
// Motion: B() bars grow with overshoot, counters pop and pulse, HL() highlighter sweeps, chart dots ride the lines.
const P0 = 10000, INF = 0.037;
const grow = (apy, years) => P0 * (Math.pow(1 + apy, years) - 1);
const real1 = apy => Math.round(P0 * (1 + apy) / (1 + INF));

window.SCENES = {
  hook(A) {
    // Hook in the first second: $10,000 pops in, then $1/yr vs $400/yr.
    T('$10,000', 540, 470, 140, 0.05, .45, { pop: true });
    B(200, 960, 200, 10, .55, .3, { c: GRAY, fillOp: .6 });
    T('big bank 0.01%', 300, 1015, 46, .75, .45, { c: GRAY });
    N(0, 1, 300, 915, 80, A(0, .5), .7, { prefix: '$', suffix: '/yr', c: GRAY, pop: true, pulse: true });
    B(680, 960, 200, 320, A(1, 0), .75, { c: GREEN, fillOp: .22 });
    T('HYSA 4%', 780, 1015, 46, A(1, .3), .35, { c: GREEN });
    N(0, 400, 780, 600, 90, A(1, .35), 1.2, { prefix: '$', suffix: '/yr', c: GREEN, pop: true, pulse: true });
  },

  rates(A) {
    T('Savings rates now', 540, 365, 90, A(0, 0), .6);
    const base = 960, pct = 112.5;
    P(line(100, base, 980, base, .8), A(0, .2), .3, { w: 5 });
    B(140, base, 200, 6, A(0, .32), .25, { c: GRAY, fillOp: .6 });
    T('0.01%', 240, base - 32, 56, A(0, .42), .25, { c: RED, pop: true });
    P(circ(240, base - 50, 95, 45), A(0, .62), .35, { c: RED, w: 5 });
    T('big banks', 240, 1012, 42, A(0, .82), .25, { c: GRAY });
    B(440, base, 200, 0.39 * pct, A(1, 0), .35, { c: GRAY, fillOp: .35 });
    T('0.39%', 540, base - 0.39 * pct - 24, 52, A(1, .1), .25, { c: GRAY, pop: true });
    T('U.S. average', 540, 1012, 42, A(1, .22), .25, { c: GRAY });
    B(740, base, 200, 4 * pct, A(1, .38), .65, { c: GREEN, fillOp: .22 });
    T('~4%', 840, base - 4 * pct - 60, 70, A(1, .62), .3, { c: GREEN, pop: true });
    T('top HYSAs', 840, 1012, 42, A(1, .78), .2, { c: GREEN });
  },

  inflation(A) {
    T('The worst part', 470, 365, 90, A(0, 0), .6);
    T('?', 830, 385, 100, A(0, .6), .3, { c: RED, pop: true });
    P(poly([[160, 470], [400, 470], [470, 545], [400, 620], [160, 620]], true, 1) + circ(195, 545, 12, 12), A(1, 0), .5);
    T('prices', 290, 562, 56, A(1, .28), .3);
    P(arrow(560, 640, 560, 470), A(1, .5), .3, { c: RED, w: 8 });
    T('+3.7%', 790, 580, 100, A(1, .62), .35, { c: RED, pop: true });
    HL(250, 712, 580, 100, A(2, 0), .45, { c: RED, op: .14 });
    N(P0, real1(0.0001), 540, 790, 110, A(2, .12), 1.5, { prefix: '$', c: RED, pulse: true });
    T('buying power at 0.01%', 540, 865, 46, A(2, .6), .45, { c: GRAY });
    T('at 4%:', 330, 990, 60, A(3, 0), .3, { c: GREEN });
    N(P0, real1(0.04), 450, 990, 70, A(3, .18), .9, { prefix: '$', anchor: 'start', c: GREEN, pulse: true });
    P(icon.tick(760, 968, 30), A(3, .62), .3, { c: GREEN, fill: GREEN, fillOp: .15 });
  },

  safety(A) {
    T('Online = riskier?', 540, 365, 90, A(0, 0), .6);
    P(icon.person(250, 640, 1), A(0, .25), .5);
    P(icon.bubble(470, 480, 300, 90), A(0, .55), .3, { c: BLUE });
    T('riskier?', 470, 498, 52, A(0, .72), .2, { c: BLUE, pop: true });
    const sx = 720;
    P(poly([[sx, 560], [sx + 160, 610], [sx + 150, 790], [sx + 80, 860], [sx, 895], [sx - 80, 860], [sx - 150, 790], [sx - 160, 610]], true, 1.5),
      A(1, 0), .55, { c: BLUE, fill: BLUE, fillOp: .12 });
    T('FDIC', sx, 745, 80, A(1, .2), .3, { c: BLUE, pop: true });
    N(0, 250000, 540, 985, 80, A(1, .4), 1.0, { prefix: '$', c: GREEN, pop: true, pulse: true });
    T('per depositor, per bank', 540, 1045, 40, A(1, .78), .35, { c: GRAY });
  },

  catches(A) {
    T('Two catches', 540, 365, 90, A(0, 0), .5);
    T('1.', 140, 530, 80, A(0, .5), .15, { pop: true });
    T('2.', 140, 830, 80, A(0, .7), .15, { pop: true });
    T('rate can drop', 230, 530, 60, A(1, 0), .4, { anchor: 'start' });
    P(poly([[230, 590], [430, 590], [430, 640], [630, 640], [630, 690], [830, 690]], false, .8), A(1, .38), .5, { c: RED, w: 7, dot: 11 });
    T('rates fall', 900, 640, 44, A(1, .8), .2, { c: GRAY });
    T('taxed as income', 230, 830, 60, A(2, 0), .45, { anchor: 'start' });
    P(rect(720, 760, 190, 240, 1.5) + line(750, 810, 880, 810, .5) + line(750, 850, 880, 850, .5), A(2, .38), .4, { w: 5 });
    T('%', 815, 965, 90, A(2, .72), .2, { c: RED, pop: true });
  },

  gap(A) {
    T('The 5-year gap', 540, 365, 90, A(0, 0), .6);
    const X = y => 130 + y / 5 * 830, Y = b => 960 - b / 2300 * 480;
    P(poly([[130, 450], [130, 960], [960, 960]], false, 1), A(0, .3), .45, { w: 6 });
    T('1 yr', X(1), 1005, 40, A(0, .62), .2, { c: GRAY });
    T('5 yrs', X(5) - 20, 1005, 40, A(0, .78), .2, { c: GRAY });
    P(line(X(0), Y(0), X(5), Y(grow(0.0001, 5)), .3), A(1, 0), .45, { c: GRAY, w: 7, dot: 10 });
    T('big bank', 720, 940, 44, A(1, .12), .25, { c: GRAY });
    N(0, Math.round(grow(0.0001, 5)), 960, 930, 52, A(1, .22), .45, { prefix: '$', anchor: 'end', c: GRAY, pop: true });
    const pts = []; for (let y = 0; y <= 5.0001; y += .25) pts.push([X(y), Y(grow(0.04, y))]);
    P(poly(pts, false, 0), A(1, .38), .65, { c: GREEN, w: 9, dot: 12 });
    T('HYSA 4%', 430, 690, 48, A(1, .6), .25, { c: GREEN });
    N(0, Math.round(grow(0.04, 5)), 930, 478, 64, A(1, .62), .9, { prefix: '$', anchor: 'end', c: GREEN, pop: true, pulse: true });
  },

  cta(A) {
    T('Emergency fund', 540, 365, 90, A(0, 0), .6);
    P(rect(400, 410, 280, 36, 1) + rect(380, 446, 320, 280, 1.5), A(0, .25), .5, { c: GOLD, fill: GOLD, fillOp: .1 });
    P(icon.coin(540, 520, 34), A(0, .5), .25, { c: GOLD, fill: GOLD, fillOp: .3 });
    T('3–6 months', 540, 650, 56, A(0, .68), .3, { c: GOLD, pop: true });
    P(rect(80, 770, 410, 170, 2), A(1, 0), .35, { c: GREEN, fill: GREEN, fillOp: .08 });
    T('online bank', 285, 840, 56, A(1, .22), .25, { c: GREEN, pop: true });
    T('4%', 285, 910, 56, A(1, .35), .15, { c: GREEN, pop: true });
    T('or', 540, 865, 50, A(1, .45), .1, { c: GRAY, pop: true });
    P(rect(590, 770, 410, 170, 2), A(1, .52), .32, { c: GRAY, fill: GRAY, fillOp: .08 });
    T('big bank', 795, 840, 56, A(1, .68), .22, { c: GRAY, pop: true });
    T('0.01%', 795, 910, 56, A(1, .8), .15, { c: GRAY, pop: true });
    T('Educational only. Not financial advice.', 540, 995, 40, A(1, .95), .45, { c: GRAY });
    T('Rates as of Nov 2026 and can change.', 540, 1045, 40, A(1, .95) + .5, .4, { c: GRAY });
  },
};
