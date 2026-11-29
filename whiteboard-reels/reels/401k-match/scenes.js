// "Free money: the 401(k) match" Facebook Reel, 1080x1920. Drawing zone: x 65-1015, y 269-1065
// (config drift 1.02 shrinks it to about x 75-1005, y 277-1057; the hook's camera push shrinks it more).
// Money math: $60,000 salary, 6% contribution = $3,600/yr; 50% match = $1,800/yr ($150/month).
// $150/month for 30 years at 7%/yr (monthly rate 1.07^(1/12) - 1) = $175,418; contributed $54,000; growth $121,418.
// Fidelity Q2 2026: 81% of 401(k) savers contribute enough for the full match (about 1 in 5 do not).
const SAL = 60000, YOU = .06 * SAL, MATCH = .5 * YOU, MR = Math.pow(1.07, 1 / 12) - 1;
const fv = years => { let s = 0; for (let m = 0; m < years * 12; m++) s = s * (1 + MR) + MATCH / 12; return s; };
const FV30 = Math.round(fv(30)), PUT = MATCH * 30;
// Start time of the first word in line `li` that begins with `w` (Whisper word timings in timeline.json),
// so hits stay on the spoken word when the narration is regenerated.
const WT = (ctx, li, w) => {
  const hit = (ctx.scene.lines[li].words || []).find(x => x.w.replace(/[^0-9a-z$%]/gi, '').toLowerCase().startsWith(w.toLowerCase()));
  if (!hit) throw new Error(`word "${w}" not found in ${ctx.scene.id} line ${li}`);
  return hit.start;
};

window.SCENES = {
  hook(A, ctx) {
    // First frame: "401(k) match" slams in, then the loss counter races to $175,418 as Adam says it.
    T('401(k) match', 540, 375, 80, 0.05, .3, { slam: true });
    const say = WT(ctx, 0, '$175');
    CAM(0.3, say - .4, 1.06, 540, 600);
    N(0, FV30, 540, 610, 150, 0.3, say + .1 - .3, { prefix: '$', c: RED, slam: true, pulse: true });
    COINS(540, 680, say + .15, { n: 8, spread: 1.1, speed: 420, r: 26 });
    T('lost by skipping it', 540, 700, 52, say + .2, .45, { c: GRAY });
    // About 1 in 5 savers leave part of it behind.
    [220, 380, 540, 700, 860].forEach((x, i) =>
      P(icon.person(x, 860, .7), A(1, .02 + i * .1), .3, { c: i === 4 ? RED : INK, w: 6 }));
    P(circ(860, 860, 80), A(1, .58), .3, { c: RED, w: 6 });
    T('1 in 5 miss part of it', 540, 1000, 50, A(1, .62), .45, { c: RED });
  },

  deal(A, ctx) {
    T('How the match works', 540, 370, 80, A(0, 0), .6);
    // You and your employer, each paying coins into a stack below.
    P(icon.person(300, 610, .62), A(0, .4), .35, { w: 6 });
    P(rect(700, 545, 120, 125, 1.2) + rect(722, 568, 26, 24, .5) + rect(772, 568, 26, 24, .5) + rect(722, 612, 26, 24, .5) + rect(772, 612, 26, 24, .5),
      A(0, .62), .4, { c: GREEN, w: 6 });
    T('50¢ per $1', 540, 470, 92, WT(ctx, 1, '50') - .06, .3, { slam: true, c: GREEN });
    T('up to 6% of pay', 540, 530, 44, A(1, .45), .35, { c: GRAY });
    STACK(300, 905, 6, A(1, .05), 1.3, { c: GOLD, rx: 80, th: 22, fromY: 705 });
    T('you: 6% of pay', 300, 965, 46, A(1, .38), .35, { c: INK });
    STACK(760, 905, 3, A(1, .55), .8, { c: GREEN, rx: 80, th: 22, fromY: 705 });
    T('employer: +3% free', 760, 965, 46, A(1, .78), .25, { c: GREEN, pop: true });
    SPARK(760, 815, 95, A(1, .8), { c: GREEN });
    CUE('chime', A(1, .8));
  },

  math(A, ctx) {
    N(0, SAL, 540, 380, 84, A(0, 0), .8, { prefix: '$', suffix: ' salary', pop: true });
    HL(250, 330, 580, 70, A(0, .2), .4, { c: GOLD, op: .2 });
    // Your $3,600, then the employer's $1,800 stacked on top.
    B(150, 1000, 180, 300, A(0, .45), .6, { c: BLUE, fillOp: .25 });
    N(0, YOU, 380, 870, 70, A(0, .55), .7, { prefix: '$', anchor: 'start', c: BLUE, pop: true });
    T('you, 6%', 380, 925, 44, A(0, .8), .3, { anchor: 'start', c: GRAY });
    const add = WT(ctx, 1, '$1800') - .06;
    B(150, 700, 180, 150, add - .1, .5, { c: GREEN, fillOp: .3 });
    N(0, MATCH, 380, 640, 76, add, .5, { prefix: '+$', anchor: 'start', c: GREEN, slam: true, pulse: true });
    T('employer, free', 380, 695, 44, A(1, .4), .35, { anchor: 'start', c: GREEN });
    T('year 1', 240, 1035, 40, A(1, .75), .25, { c: GRAY });
    // An instant 50% return.
    const fifty = WT(ctx, 2, '50%') - .07;
    T('+50%', 800, 800, 140, fifty, .35, { slam: true, c: GOLD });
    SPARK(800, 755, 90, fifty + .3, { c: GOLD });
    SHAKE(fifty + .25, .3, 6);
    HL(640, 845, 320, 55, A(2, .45), .35, { c: GOLD, op: .2 });
    T('instant return', 800, 885, 48, A(2, .45), .4, { c: INK });
  },

  growth(A, ctx) {
    T('30 years later', 360, 370, 80, A(0, 0), .5);
    const X = y => 130 + y / 30 * 800, Y = v => 990 - v / 180000 * 500;
    P(poly([[130, 470], [130, 990], [950, 990]], false, 1), A(0, .25), .45, { w: 6 });
    [10, 20, 30].forEach((y, i) => T(y === 30 ? '30 yrs' : `${y}`, X(y) - (y === 30 ? 25 : 0), 1030, 36, A(0, .45 + i * .1), .15, { c: GRAY }));
    // What the employer put in: a straight gray line to $54,000.
    P(line(X(0), Y(0), X(30), Y(PUT), .2), A(0, .6), .9, { c: GRAY, w: 6 });
    // The match compounding at 7%: the curve draws as the counter rides its tip, landing on the hero hit.
    const pts = []; for (let y = 0; y <= 30.001; y += 1) pts.push([X(y), Y(fv(y))]);
    const hit = WT(ctx, 1, '$175') + .05, c0 = A(1, .02);
    const curve = P(poly(pts, false, 0), c0, hit - c0, { c: GREEN, w: 9, dot: 12 });
    // The counter joins the tip at year 14 (about 46% of the drawing) and rides it, easing in like the curve.
    N(Math.round(fv(14) / 1000) * 1000, FV30, 130, 990, 62, c0 + .46 * (hit - c0), .54 * (hit - c0), { prefix: '$', anchor: 'end', c: GREEN, pulse: true, ease: 'in', follow: { path: curve, dx: -16, dy: -34 } });
    HERO(hit, 880, 503, { r: 60, amp: 9 });
    T('the match, at 7%/yr', 170, 560, 46, A(1, .1), .45, { anchor: 'start', c: GREEN });
    // Only $54,000 went in; growth did the rest.
    // Legend in the empty top-left of the chart, colour-matched to the two lines.
    N(0, PUT, 170, 650, 56, A(2, .55), .6, { prefix: '$', suffix: ' put in', anchor: 'start', c: GRAY, pop: true });
    P(arrow(965, 830, 965, 535), A(2, .7), .3, { c: GREEN, w: 6 });
    N(0, FV30 - PUT, 170, 740, 58, A(2, .72), .5, { prefix: '+$', suffix: ' growth', anchor: 'start', c: GREEN, pop: true });
  },

  catch(A) {
    T('The catch', 540, 375, 90, A(0, 0), .35, { slam: true, c: RED });
    // A padlock: the match is locked until it vests.
    P('M 455 600 L 455 535 A 85 85 0 0 1 625 535 L 625 600', A(0, .25), .45, { c: RED, w: 9 });
    P(rect(400, 600, 280, 210, 1.5), A(0, .45), .45, { c: RED, fill: RED, fillOp: .1 });
    P(circ(540, 680, 22) + line(540, 702, 540, 750, .3), A(0, .75), .25, { c: RED, w: 7 });
    T('vesting', 540, 870, 60, A(1, .05), .3, { pop: true, c: INK });
    const bar = P(line(170, 960, 910, 960, .2), A(1, .2), 2.2, { c: GREEN, w: 10, dot: 13 });
    T('start', 170, 1010, 38, A(1, .2), .2, { c: GRAY });
    T('fully yours', 910, 1010, 38, A(1, .62), .3, { anchor: 'end', c: GREEN });
    N(0, 100, 170, 960, 46, A(1, .2), 2.2, { suffix: '%', anchor: 'middle', c: GREEN, follow: { path: bar, dx: 0, dy: -32 } });
    P(icon.tick(790, 560, 44), A(1, .8), .3, { c: GREEN, fill: GREEN, fillOp: .15 });
    SPARK(790, 560, 52, A(1, .8) + .15, { c: GREEN, n: 7 });
  },

  action(A) {
    T('Do this today', 540, 375, 84, A(0, 0), .35, { slam: true });
    const rows = [['find your match formula', 520, 0], ['contribute at least the match', 700, 1], ['check your vesting schedule', 880, 2]];
    rows.forEach(([s, y, li]) => {
      P(rect(105, y - 52, 72, 72, 1), A(li, .1), .3, { w: 6 });
      T(s, 215, y + 4, 56, A(li, .25), .55, { anchor: 'start' });
      P(poly([[118, y - 18], [138, y + 6], [168, y - 42]], false, .5), A(li, .85), .2, { c: GREEN, w: 10 });
      CUE('tick', A(li, .85) + .2);
    });
  },

  cta(A, ctx) {
    T('Free money:', 540, 400, 80, A(0, 0), .45);
    const take = WT(ctx, 0, 'take') - .07;
    T('take it', 540, 510, 120, take, .35, { slam: true, c: GREEN });
    COINS(540, 600, take + .25, { n: 8, spread: 1.1, speed: 420, r: 26 });
    CUE('chime', take + .2);
    P(rect(80, 610, 410, 180, 2), A(1, 0), .35, { c: GREEN, fill: GREEN, fillOp: .08 });
    T('full match', 285, 690, 58, A(1, .2), .25, { c: GREEN, pop: true });
    T('first', 285, 755, 50, A(1, .3), .15, { c: GREEN, pop: true });
    T('or', 540, 710, 54, A(1, .45), .1, { c: GRAY, pop: true });
    P(rect(590, 610, 410, 180, 2), A(1, .5), .32, { c: GOLD, fill: GOLD, fillOp: .08 });
    T('debt', 795, 690, 58, A(1, .66), .22, { c: GOLD, pop: true });
    T('first', 795, 755, 50, A(1, .76), .15, { c: GOLD, pop: true });
    T('Example: $60k salary, 50% match up to 6%,', 540, 890, 36, A(1, .9), .4, { c: GRAY, weight: 400 });
    T('7% a year for 30 years. Returns vary.', 540, 935, 36, A(1, .9) + .45, .35, { c: GRAY, weight: 400 });
    T('Educational only. Not financial advice.', 540, 990, 38, A(1, .9) + .85, .4, { c: GRAY });
  },
};
