# Drawing API for scenes.js

`scenes.js` assigns `window.SCENES`, an object with one function per scene id from `script.json`:

```js
window.SCENES = {
  intro(A, { W, H }) {
    const b = T('Big title', W / 2, 400, 150, A(0, 0), .9);
    P(wave(b.x, b.x + b.width, 450), A(0, .5), .3, { c: GOLD, w: 9 });
  },
};
```

## Timing

- `A(line, fraction)` returns the moment `fraction` of the way through spoken line `line` of this scene. `A(0, 0)` is when the first sentence starts; `A(1, .5)` is halfway through the second sentence.
- Every item has a start (`at`) and a duration in seconds. Typical durations: short word 0.3, title 0.6 to 1.0, icon 0.4 to 0.6, big diagram 0.8 to 1.2.
- Items in the same scene should not overlap in time; the marker can only be in one place. Stagger them.
- Everything must finish before the board slides away, about 0.45 s before the scene ends. `render.js check` warns about anything that ends too late.
- Time drawings to the word they illustrate. Listen for the word's position in the sentence and pick the fraction accordingly.

## Drawing items

| Call | Draws |
|---|---|
| `P(d, at, dur, {c, w, fill, fillOp})` | a path, stroked progressively. `c` color, `w` stroke width (default 7), `fill` color that fades in after the stroke, `fillOp` its opacity (default 0.3). Returns the SVG element. |
| `N(from, to, x, y, size, at, dur, {c, anchor, prefix, suffix, decimals})` | an animated number counting from `from` to `to` (ease-out), e.g. `N(200, 1264816, W/2, 790, 130, 1, 1.4, {prefix: '$'})`. The marker does not trace it, so it may overlap other items in time. Returns the bbox of the final value. |
| `B(x, baseY, w, h, at, dur, {c, fillOp})` | a bar that grows up from `baseY` with a slight overshoot (bar charts). The hand rides its top. |
| `HL(x, y, w, h, at, dur, {c, op})` | a highlighter sweep behind what is already drawn there (spreadsheet-style cell highlight). |
| `T(text, x, y, size, at, dur, {c, anchor, weight, font})` | handwritten text, revealed left to right. `anchor`: `middle` (default), `start`, `end`. `y` is the baseline. Returns the text's bounding box `{x, y, width, height}`, useful for placing things next to it. |

## Path builders (return path strings; concatenate with `+`)

| Builder | Shape |
|---|---|
| `line(x1, y1, x2, y2, jitter)` | wobbly straight line |
| `poly([[x,y], ...], closed, jitter)` | polyline or polygon |
| `rect(x, y, w, h, jitter)` | rectangle (top-left corner, width, height) |
| `circ(cx, cy, rx, ry, startDeg, sweepDeg)` | circle or ellipse, slightly overshooting like a real marker |
| `arc(cx, cy, r, fromDeg, toDeg, move)` | arc; pass `move=false` to continue the current path (pie slices) |
| `arrow(x1, y1, x2, y2)` / `head(x1, y1, x2, y2, size)` | arrow, or just an arrowhead pointing at x2,y2 |
| `wave(x1, x2, y, amp, period)` | wavy underline or sound wave |

Ready-made icons: `icon.tick(x,y,r)`, `icon.cross(x,y,r)`, `icon.coin(x,y,r)`, `icon.clock(x,y,r)`, `icon.bubble(x,y,w,h)` (speech bubble), `icon.person(x,y,scale)`, `icon.building(x,y,w)` (columned institution), `icon.bars(x,baseY,[values],barW,gap,maxH)` (bar chart with axes).
Household icons for home tips and remedies, centred on (x, y), `s` scales (1 is about 200–260 px): `icon.spray(x,y,s)` (spray bottle), `icon.bottle(x,y,s)`, `icon.jar(x,y,s)`, `icon.box(x,y,s)` (baking-soda style carton), `icon.lemon(x,y,r)` (citrus slice), `icon.drop(x,y,s)` (water drop), `icon.sponge(x,y,s)`, `icon.house(x,y,s)`, `icon.bowl(x,y,s)`, `icon.mug(x,y,s)` (steaming), `icon.microwave(x,y,s)`, `icon.shirt(x,y,s)`, `icon.germ(x,y,r)` (microbe).

### 3D objects and the real whiteboard

`OBJ(kind, x, y, at, dur, {s, split, w, outline, vector, c, c2, steam})` draws a real object. The hand sketches its
outline for the first `split` (default .62) of `dur`, the photoreal render wipes in under the pen, then the outline fades
to `outline` (default 0, so only the real object stays; `outline: .35` keeps a faint line). Kinds: `jar` (honey),
`mug` (tea), `glass` (water), `bottle` (vinegar), `lemon`, `lemonHalf`, `drop`, `box` (carton), `sponge`, `bowl` (broth),
`spray`, `germ`. At `s: 1` one sprite pixel is one board pixel, the object is about 200-250 px tall and centred on
(x, y). `steam` draws gray steam wisps above the object after its outline (on by default for `mug`; `steam: true`
for a hot `bowl` or anything else; the wisps stay when the outline fades). The colouring sounds like marker scratch in
`sound-timeline.json`.

The objects are modelled and path traced in Blender Cycles by `scripts/blender/objects.py` (PBR materials: glass and
water with real refraction, honey and lemon with subsurface light, ceramic and lids with a clear coat; a studio
softbox from the upper left like the board's window; real contact shadows). Each kind gives
`assets/objects/<kind>.webp` (800x800 with alpha) and `<kind>.json` (outline polylines traced with OpenCV from a
flat-colour pass, tight bounds, base for the contact shadow); `render.js` hands them to the page as `OBJ_ASSETS`.
Re-render with `<venv-3d>/bin/python scripts/blender/objects.py [kind ...]` (Blender as a Python module: `pip install
bpy` in a Python 3.13 venv, plus `opencv-python-headless`; about 1-2 min per object on 4 CPU cores), or
`objects.py --retrace [kind ...]` after changing only the tracing. `vector: true` (or a kind without a sprite) uses the
older vector shading, where `c` and `c2` pick colours.

`paper: "whiteboard"` puts the drawing on a real dry-erase board: glossy melamine with faint ghosting, a brushed
aluminium frame with a rubber gasket, corner caps, and a tray with markers and an eraser, seen from slightly above.
`assets/boards/whiteboard-<width>x<height>.png` is path traced by `<venv-3d>/bin/python scripts/blender/board.py
<width> <height>` (1080x1920 ships); `node scripts/board3d.js <width> <height>` makes the same board with three.js when
Blender is not installed; without a plate for the size, a vector board is drawn.

A pie slice: `circ(cx, cy, r) ` for the outline, then a second path `` `M ${cx} ${cy} L ${cx} ${cy - r} ` + arc(cx, cy, r, -90, -90 + share * 360, false) + ` L ${cx} ${cy}` `` with a fill.

Topic-specific logos: write a small helper at the top of `scenes.js` that returns path strings (see `eth()` in `examples/rwa-on-ethereum/scenes.js`).

## Colors and board

`INK`, `BLUE`, `GOLD`, `RED`, `GREEN`, `GRAY`; override them in `config.json` under `palette`. `W` and `H` are the board size.

## Layout rules that keep boards readable

- Safe area: stay 60 px from the edges. Keep everything above `H - 150` so the captions never cover a drawing.
- Text sizes on a 1920x1080 board: title 110 to 170, labels 56 to 70, small notes 42 to 50. Below 40 is unreadable on a phone.
- Caveat at size S is roughly 0.45 x S px per character wide. Check long labels against the space you give them; `check` warns when text leaves the board, not when it overlaps a shape.
- Every board gets a title at the top (size 90 to 110, around `y = 150`), drawn at the start of its first line. Without one the viewer loses track of where they are, especially with the sound off. The cover and a pure title card are the only exceptions, because the title is the whole board. Leave room for it: start the rest of the content around `y = 260`.
- Give each scene one focal point. Three to six drawn elements per board is plenty.
- Position with fractions of `W` and `H` if the same project may be rendered vertically.
- Dashed lines are not available (the reveal animation uses the dash pattern). Use a lighter color or thinner stroke instead.
- Do not put text inside a shape without measuring: the `T` return value tells you the width.


## Motion options

- `T(..., {pop: true})`: kinetic type that pops in (scale with overshoot) instead of being handwritten. Use for numbers, labels and callouts; keep titles handwritten.
- `N(..., {pop: true, pulse: true})`: a counter that pops in and pulses once when it lands.
- `P(..., {dot: 11})`: a dot rides the stroke head (line charts, step lines).
- Config `transition: "push"`: boards slide with scale, fade and horizontal motion blur (`pan` sets the length, 0.5 s in reels).
- Config `paper: "grid"`: faint dot-grid paper.
- Config `music: {file, gainDb, duck}`: a music bed mixed under the narration (default −16 dB) with sidechain ducking; render a bed with `assets/music/calm_bed.py` and the claude-motion `sfx` engine.
- Config `sfx: {file, gainDb}`: a sound-effects track mixed under the narration (default −6 dB; the reel preset uses −10). `render.js check` writes `sound-timeline.json` with one event per visible action: `whoosh` (board change), `draw` (stroke or handwriting), `pop` / `slam` (kinetic type), `count` + `land` (counters), `rise` (bar), `swish` (highlighter), `spark`, `coins`, `clink` (stack coin), plus `CUE()` kinds (`riser`, `impact`, `chime`, `tick`). Cues: `assets/sound/sfx_reel.py` gives each a quiet matching sound (the reel default); `assets/sound/sfx_minimal.py` keeps only whooshes and sparse counter pops.
- Music beds: `assets/music/bright_bed.py` (upbeat, 108 BPM, soft pulse) or `assets/music/calm_bed.py` (calm, 100 BPM), both C major.

### Motion v3

- `T(..., {slam: true})` / `N(..., {slam: true})`: type slams in from 2.6x scale and fades up (sound: whoosh + thud). Use for hooks and payoffs.
- `N(..., {ease: 'in' | 'linear' | 'out'})`: counter easing; `'in'` keeps pace with a compounding curve.
- `N(..., {follow: {path: P(...), dx, dy}})`: the number rides the tip of a line as it draws. Pass `x, y` = the line's start point.
- `CAM(at, dur, s, x, y)`: ease this board's camera to scale `s` around (x, y); `CAM(at, dur, 1)` eases back. Config `drift` (reel preset 0.02) adds a slow push-in on every board so nothing is ever still. `check` tests every item under each camera state, so leave margin: with drift 0.02 keep content inside about x 75-1005, y 277-1057.
- `SPARK(x, y, r, at, {c, n})`: emphasis strokes burst out of a ring and vanish (0.55 s).
- `COINS(x, y, at, {n, spread, speed})`: a fountain of spinning coins that arcs and fades (0.9 s); `check` measures its arc.
- `STACK(x, baseY, n, at, dur, {c, rx, th})`: coins drop one by one, bouncing, onto a stack (one clink each).
- `SHAKE(at, dur, amp)`: a short board shake. `HERO(at, x, y, {r, amp})`: the one big moment per reel (sparks, shake, riser into an impact).
- `CUE(kind, at)`: a sound with no picture, e.g. `CUE('chime', at)` on a payoff, `CUE('tick', at)` on a checklist tick.

## Reels (`--reel` projects)

- Drawing zone: x 65-1015, y 269 to `captionY - captionBand/2` (1065 with the preset). `check` names every item that leaves it.
- Titles: size 90-100 with the baseline at y 360 or lower, or tall letters cross y 269.
- Something must move every 3-4 s: stagger drawings and counters across each line.

## Common fixes

| Symptom in the preview | Fix |
|---|---|
| Text overlaps a drawing | move it, shrink it, or split the label into two `T` calls on two baselines |
| Scene looks empty for seconds while the voice talks | add a drawing timed to that part of the line, or split the line |
| Everything appears at once | stagger `at` values across the line with different fractions |
| Warning "ends after the scene cut" | start earlier, shorten `dur`, or move it to the next scene |
