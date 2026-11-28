// "The $400 test" emergency-fund Facebook Reel, 1080x1920. Drawing zone: x 65-1015, y 269-1065.
// Money math: Fed SHED 2025, 63% would cover $400 with cash (37% would not). Card APR ~21%.
// $1,500 at 21% APR paid $50/month: 43 months, $645.57 interest, $2,145.57 total.
// Fund: 3-6 months of $3,000 essentials = $9,000-$18,000. $100/week at 4% APY reaches $9,000 in 88 weeks (~20 months).
const APR = 0.21, PAY = 50, REPAIR = 1500;
const payoff = (() => {
  let b = REPAIR, m = 0, paid = 0;
  while (b > 0) { b *= 1 + APR / 12; const p = Math.min(PAY, b); b -= p; paid += p; m++; }
  return { months: m, interest: paid - REPAIR, paid };
})();
const savePath = (() => {
  const wr = Math.pow(1.04, 1 / 52) - 1, pts = [[0, 0]];
  let s = 0, w = 0;
  while (s < 9000) { s = s * (1 + wr) + 100; w++; pts.push([w, s]); }
  return { weeks: w, pts };
})();

window.SCENES = {
  hook(A) {
    // Hook in the first second: "$400 emergency" pops, a ring fills to 37% in red.
    T('$400 emergency', 540, 410, 104, 0.05, .45, { pop: true });
    P(circ(290, 700, 165, 165, -90, 365, .01), .3, .35, { c: GRAY, w: 6 });
    P(circ(290, 700, 165, 165, -90, 360 * .37, 0), .45, .9, { c: RED, w: 22 });
    N(0, 37, 290, 740, 110, .45, .9, { suffix: '%', c: RED, pop: true, pulse: true });
    T("wouldn't pay cash", 290, 940, 48, A(0, .72), .35, { c: GRAY });
    P(arrow(485, 700, 600, 700), A(1, 0), .3, { w: 6 });
    P(rect(620, 590, 340, 215, 1.5), A(1, .08), .45, { c: BLUE, fill: BLUE, fillOp: .1 });
    P(line(622, 642, 958, 642, .4), A(1, .3), .15, { c: BLUE, w: 16 });
    P(rect(655, 690, 62, 46, 1), A(1, .38), .15, { c: GOLD, fill: GOLD, fillOp: .3 });
    T('credit card', 790, 862, 50, A(1, .45), .3, { c: BLUE });
    T('expensive', 790, 965, 66, A(1, .72), .3, { c: RED, pop: true });
  },

  card(A) {
    T('Card interest', 395, 390, 84, A(0, 0), .5);
    N(0, 21, 850, 400, 110, A(0, .3), .8, { prefix: '~', suffix: '%', c: RED, pop: true, pulse: true });
    T('average APR', 850, 458, 38, A(0, .7), .3, { c: GRAY });
    // A $1,500 car repair.
    P(poly([[130, 690], [150, 615], [210, 575], [340, 575], [390, 615], [430, 620], [440, 690]], true, 1.2), A(1, 0), .5, { w: 6 });
    P(circ(200, 700, 32) + circ(370, 700, 32), A(1, .25), .25, { w: 6 });
    N(0, REPAIR, 740, 650, 100, A(1, .45), .6, { prefix: '$', c: INK, pop: true });
    T('car repair', 740, 712, 44, A(1, .62), .25, { c: GRAY });
    // Paying $50 a month: the dot crawls along 43 months.
    const X = m => 130 + m / payoff.months * 820;
    T('$50/mo', 130, 800, 50, A(2, 0), .3, { anchor: 'start', c: BLUE, pop: true });
    P(line(X(0), 850, X(payoff.months), 850, .4), A(2, .1), 1.2, { c: RED, w: 7, dot: 11 });
    for (let y = 1; y <= 3; y++) {
      P(line(X(12 * y), 835, X(12 * y), 865, .2), A(2, .1) + 1.2 * 12 * y / payoff.months, .1, { w: 4 });
      T(`yr ${y}`, X(12 * y), 905, 36, A(2, .1) + 1.2 * 12 * y / payoff.months, .15, { c: GRAY });
    }
    T('3.5 years', 950, 800, 58, A(2, .72), .3, { anchor: 'end', c: RED, pop: true });
    // Over $600 in interest.
    HL(195, 948, 690, 82, A(3, 0), .4, { c: RED, op: .14 });
    T('interest', 390, 1002, 60, A(3, .05), .3, { c: RED });
    N(0, Math.round(payoff.interest), 530, 1005, 84, A(3, .15), .8, { prefix: '+$', anchor: 'start', c: RED, pop: true, pulse: true });
    T(`$${Math.round(payoff.paid).toLocaleString('en-US')} paid in total`, 540, 1055, 34, A(3, .7), .3, { c: GRAY });
  },

  size(A) {
    T('How much', 470, 385, 96, A(0, 0), .45);
    T('?', 715, 400, 110, A(0, .45), .25, { c: RED, pop: true });
    // An empty jar with a question mark.
    P(rect(185, 480, 170, 30, 1) + rect(165, 510, 210, 230, 1.5), A(0, .3), .5, { c: GOLD, fill: GOLD, fillOp: .1 });
    T('?', 270, 680, 120, A(0, .7), .25, { c: GOLD, pop: true });
    // Essential costs pop in, then the 3-6 month rule.
    const chips = [['rent', 560, 540], ['food', 820, 540], ['insurance', 560, 640], ['transport', 820, 640]];
    chips.forEach(([s, x, y], i) => T(s, x, y, 52, A(1, .05 + i * .1), .2, { c: INK, pop: true }));
    T('x 3-6 months', 690, 755, 64, A(1, .55), .35, { c: GOLD, pop: true });
    HL(470, 705, 440, 70, A(1, .75), .3, { c: GOLD, op: .18 });
    // At $3,000 a month: $9,000 to $18,000.
    T('at $3,000/month', 540, 865, 50, A(2, 0), .35, { c: GRAY });
    N(0, 9000, 290, 990, 96, A(2, .3), .7, { prefix: '$', c: GREEN, pop: true });
    T('to', 540, 980, 56, A(2, .5), .15, { c: GRAY });
    N(0, 18000, 790, 990, 96, A(2, .5), .8, { prefix: '$', c: GREEN, pop: true, pulse: true });
  },

  where(A) {
    T('Where to keep it', 540, 380, 88, A(0, 0), .6);
    T('checking', 210, 510, 54, A(0, .55), .25);
    T('stocks', 540, 510, 54, A(0, .7), .25);
    T('HYSA', 870, 510, 54, A(0, .85), .25, { c: GREEN });
    // Checking: a sliver of a bar, ~0%.
    B(150, 800, 120, 8, A(1, 0), .3, { c: GRAY, fillOp: .6 });
    T('~0%', 210, 740, 66, A(1, .1), .25, { c: GRAY, pop: true });
    P(icon.cross(210, 900, 40), A(1, .3), .3, { c: RED });
    // Stocks: a line that falls when you need the cash.
    P(poly([[440, 600], [480, 650], [515, 620], [560, 720], [600, 690], [640, 790]], false, .5), A(1, .42), .6, { c: RED, w: 7, dot: 10 });
    P(icon.cross(540, 900, 40), A(1, .8), .3, { c: RED });
    // HYSA: a bar that grows to ~4%, easy to reach.
    B(810, 800, 120, 190, A(2, 0), .55, { c: GREEN, fillOp: .22 });
    T('~4%', 870, 585, 66, A(2, .3), .3, { c: GREEN, pop: true });
    P(icon.tick(870, 900, 40), A(2, .5), .3, { c: GREEN, fill: GREEN, fillOp: .15 });
    T('accessible', 870, 1000, 46, A(2, .65), .3, { c: GREEN });
  },

  build(A) {
    T('The shortcut', 540, 380, 90, A(0, 0), .5);
    T('$9,000', 540, 540, 120, A(0, .15), .4, { c: GOLD, pop: true });
    T('sounds like a lot', 540, 610, 50, A(0, .5), .35, { c: GRAY });
    // Automate $100 a week.
    P(icon.clock(250, 730, 70), A(1, 0), .45, { c: BLUE });
    T('$100 / week', 640, 735, 78, A(1, .3), .4, { c: GREEN, pop: true });
    T('automatic', 640, 800, 44, A(1, .55), .3, { c: GRAY });
    // The balance climbs to $9,000 in 88 weeks.
    const X = w => 140 + w / savePath.weeks * 790, Y = s => 1030 - s / 9000 * 140;
    P(line(140, 1030, 940, 1030, .4), A(2, 0), .3, { w: 5 });
    P(poly(savePath.pts.filter((_, i) => i % 4 === 0 || i === savePath.weeks).map(([w, s]) => [X(w), Y(s)]), false, 0),
      A(2, .1), .9, { c: GREEN, w: 8, dot: 11 });
    T('~20 months', 330, 935, 50, A(2, .35), .3, { c: GRAY });
    N(0, 9000, 940, 865, 64, A(2, .1), .9, { prefix: '$', anchor: 'end', c: GREEN, pop: true, pulse: true });
  },

  cta(A) {
    T('crisis', 260, 420, 84, A(0, .05), .35, { c: RED });
    P(line(150, 400, 375, 400, .5), A(0, .4), .2, { c: RED, w: 7 });
    P(arrow(410, 400, 520, 400), A(0, .55), .25, { w: 6 });
    T('inconvenience', 790, 420, 64, A(0, .7), .4, { c: GREEN, pop: true });
    P(rect(80, 560, 410, 200, 2), A(1, 0), .35, { c: GOLD, fill: GOLD, fillOp: .08 });
    T('3 months', 285, 645, 62, A(1, .2), .25, { c: GOLD, pop: true });
    T('$9,000', 285, 720, 50, A(1, .32), .15, { c: GRAY, pop: true });
    T('or', 540, 670, 54, A(1, .45), .1, { c: GRAY, pop: true });
    P(rect(590, 560, 410, 200, 2), A(1, .5), .32, { c: GREEN, fill: GREEN, fillOp: .08 });
    T('6 months', 795, 645, 62, A(1, .66), .25, { c: GREEN, pop: true });
    T('$18,000', 795, 720, 50, A(1, .78), .15, { c: GRAY, pop: true });
    T('Educational only. Not financial advice.', 540, 930, 40, A(1, .9), .45, { c: GRAY });
    T('Examples: 21% APR, 4% APY. Rates change.', 540, 985, 40, A(1, .9) + .5, .4, { c: GRAY });
  },
};
