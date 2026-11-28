// "$200 a month" Facebook Reel, 1080x1920. Drawing zone (safe frame minus subtitle band): x 65-1015, y 269-1065.
// Money math: $200 at the end of every month, 10% a year compounded monthly.
const fv = (years, pmt = 200) => { const r = 0.10 / 12, n = years * 12; return pmt * (Math.pow(1 + r, n) - 1) / r; };
const X = yr => 130 + yr / 40 * 830;            // growth chart: years 0-40 -> x 130-960
const Y = bal => 940 - bal / 1.3e6 * 500;        // balance $0-1.3M -> y 940-440
const curve = (a, b) => { const pts = []; for (let y = a; y <= b + 1e-9; y += 0.5) pts.push([X(y), Y(fv(y))]); return poly(pts, false, 0); };
const dot = (x, y, c) => P(circ(x, y, 9, 9), 0, 0, { c, w: 6, fill: c, fillOp: .9 });

window.SCENES = {
  hook(A) {
    // Bold visual hook in the first second: $200/mo -> $1,264,816 counting up.
    T('$200/mo', 540, 470, 140, 0.05, .55);
    P(arrow(540, 520, 540, 650), .62, .3, { c: GOLD, w: 9 });
    N(200, 1264816, 540, 790, 130, .95, 1.4, { prefix: '$', c: GREEN });
    P(wave(260, 820, 830, 8, 70), A(0, .9), .3, { c: GREEN, w: 8 });
    T('wait 10 years?', 540, 940, 64, A(1, .05), .55, { c: RED });
    N(0, 812718, 540, 1035, 80, A(1, .45), 1.0, { prefix: '−$', c: RED });
  },

  math(A) {
    T('The simple math', 540, 360, 96, A(0, 0), .7);
    P(icon.coin(250, 520, 55), A(1, 0), .45, { c: GOLD, fill: GOLD, fillOp: .2 });
    T('$200/mo', 250, 640, 56, A(1, .15), .4, { c: GOLD });
    P(arrow(330, 520, 560, 520), A(1, .32), .35);
    P(rect(590, 440, 360, 170, 2), A(1, .45), .5, { c: BLUE, fill: BLUE, fillOp: .08 });
    T('S&P 500', 770, 515, 60, A(1, .65), .35, { c: BLUE });
    T('index fund', 770, 580, 52, A(1, .8), .35, { c: BLUE });
    T('< $7 a day', 300, 770, 70, A(2, 0), .5, { c: GREEN });
    T('× 40 years', 770, 770, 70, A(2, .5), .5);
    P(line(150, 1000, 930, 985, 1), A(3, 0), .6, { c: GRAY, w: 6 });
    T('first 10 years: flat?', 540, 940, 58, A(3, .35), .6, { c: GRAY });
  },

  graph(A) {
    T('10% a year*', 540, 365, 96, A(0, 0), .6);
    P(poly([[130, 430], [130, 940], [960, 940]], false, 1), A(0, .25), .5, { w: 6 });
    P(line(X(0), Y(0), X(40), Y(96000), .5), A(0, .5), .45, { c: GRAY, w: 6 });
    T('your money', 700, 890, 42, A(0, .72), .35, { c: GRAY });
    T('*long-run average, before inflation. Not guaranteed.', 540, 1040, 40, A(0, .85), .4, { c: GRAY });
    // Balance curve, drawn in step with the narration.
    P(curve(0, 10), A(1, 0), .6, { c: GREEN, w: 9 });
    T('10 yrs', X(10), 985, 40, A(1, .3), .25, { c: GRAY });
    N(0, Math.round(fv(10)), X(10), Y(fv(10)) - 34, 48, A(1, .45), .8, { prefix: '$', c: GREEN });
    P(curve(10, 20), A(2, 0), .6, { c: GREEN, w: 9 });
    T('20 yrs', X(20), 985, 40, A(2, .3), .25, { c: GRAY });
    N(0, Math.round(fv(20)), X(20), Y(fv(20)) - 34, 48, A(2, .45), .8, { prefix: '$', c: GREEN });
    P(curve(20, 32), A(3, 0), .7, { c: GREEN, w: 9 });
    P(circ(X(31), Y(fv(31)), 95, 70), A(3, .5), .45, { c: RED, w: 6 });
    P(curve(32, 40), A(4, 0), .5, { c: GREEN, w: 9 });
    T('40 yrs', X(40) - 20, 985, 40, A(4, .25), .25, { c: GRAY });
    N(0, Math.round(fv(40)), 900, 470, 64, A(4, .4), .9, { prefix: '$', anchor: 'end', c: GREEN });
  },

  split(A) {
    T('Where it came from', 540, 365, 90, A(0, 0), .6);
    const top = 440, base = 980, h = base - top, mine = h * 96000 / fv(40);
    P(rect(170, base - mine, 230, mine, 1.5), A(0, .3), .4, { c: GRAY, fill: GRAY, fillOp: .35 });
    T('$96,000 you', 430, 975, 52, A(0, .55), .45, { c: GRAY, anchor: 'start' });
    P(rect(170, top, 230, h - mine, 1.5), A(1, 0), .8, { c: GREEN, fill: GREEN, fillOp: .2 });
    N(0, Math.round(fv(40)) - 96000, 430, 640, 64, A(1, .3), 1.1, { prefix: '$', anchor: 'start', c: GREEN });
    T('growth', 430, 715, 56, A(1, .75), .35, { c: GREEN, anchor: 'start' });
    N(0, 92, 820, 900, 110, A(2, 0), .7, { suffix: '%', c: GREEN });
    T('the scary number…', 540, 1045, 50, A(2, .4), .5, { c: RED });
  },

  wait(A) {
    T('The cost of waiting', 540, 365, 90, A(0, 0), .6);
    // Spreadsheet: start age | monthly | balance at 65.
    const xs = [90, 310, 570, 990], ys = [430, 520, 620, 720, 820];
    let grid = '';
    ys.forEach(y => { grid += line(xs[0], y, xs[3], y, .8); });
    xs.forEach(x => { grid += line(x, ys[0], x, ys[4], .8); });
    P(grid, A(0, .28), .7, { c: GRAY, w: 4 });
    const cx = [200, 440, 780], row = i => ys[i] + 68;
    T('Start', cx[0], row(0) - 8, 48, A(0, .62), .18, { c: GRAY });
    T('Monthly', cx[1], row(0) - 8, 48, A(0, .72), .2, { c: GRAY });
    T('At 65', cx[2], row(0) - 8, 48, A(0, .83), .17, { c: GRAY });
    T('25', cx[0], row(1), 56, A(0, .93), .12);
    T('$200', cx[1], row(1), 56, A(1, 0), .2);
    N(0, Math.round(fv(40)), cx[2], row(1), 56, A(1, .1), .7, { prefix: '$', c: GREEN });
    T('35', cx[0], row(2), 56, A(1, .3), .15);
    T('$200', cx[1], row(2), 56, A(1, .42), .2);
    N(0, Math.round(fv(30)), cx[2], row(2), 56, A(1, .55), .6, { prefix: '$', c: RED });
    P(rect(xs[2] + 6, ys[2] + 6, xs[3] - xs[2] - 12, 88, .5), A(1, .78), .3, { c: RED, w: 4, fill: RED, fillOp: .12 });
    T('35', cx[0], row(3), 56, A(2, 0), .15);
    T('$400', cx[1], row(3), 56, A(2, .12), .2, { c: BLUE });
    N(0, Math.round(fv(30, 400)), cx[2], row(3), 56, A(2, .25), .6, { prefix: '$', c: RED });
    P(rect(xs[2] + 6, ys[1] + 6, xs[3] - xs[2] - 12, 88, .5), A(2, .55), .3, { c: GREEN, w: 4, fill: GREEN, fillOp: .15 });
    T('still short!', 780, 900, 60, A(2, .72), .35, { c: RED });
  },

  cta(A) {
    const b = T('Time beats amount', 540, 400, 100, A(0, 0), .8, { c: GREEN });
    P(wave(b.x + 20, b.x + b.width - 20, 435, 7, 90), A(0, .35), .3, { c: GOLD, w: 8 });
    T('start small, start now', 540, 540, 64, A(0, .55), .7);
    P(rect(80, 620, 410, 240, 2), A(1, 0), .45, { c: BLUE, fill: BLUE, fillOp: .08 });
    T('$200/mo', 285, 720, 72, A(1, .5), .4, { c: BLUE });
    T('at 25', 285, 810, 60, A(2, .05), .3, { c: BLUE });
    T('or', 540, 760, 54, A(2, .2), .15, { c: GRAY });
    P(rect(590, 620, 410, 240, 2), A(2, .3), .4, { c: GOLD, fill: GOLD, fillOp: .1 });
    T('$400/mo', 795, 720, 72, A(2, .5), .3, { c: GOLD });
    T('at 35', 795, 810, 60, A(2, .65), .25, { c: GOLD });
    T('Educational only. Not financial advice.', 540, 960, 40, A(2, .8), .4, { c: GRAY });
    T('Hypothetical 10%/yr, compounded monthly.', 540, 1020, 40, A(2, .95), .4, { c: GRAY });
  },
};
