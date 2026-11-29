"""Synced sound design for whiteboard reels (royalty-free, generated procedurally).

Every visible action gets a quiet, matching sound, all kept well under the narration:
marker scratch while the hand draws, a pitched pop per kinetic word (stepping up the scale), a thud
for slammed type, soft ticks while a counter rolls and a pop when it lands, an air rise for growing
bars, a swish for highlighter sweeps, a sparkle for emphasis strokes, clinks for coins, a whoosh per
board change, and for the one hero moment a riser into a low impact. Notes stay in C major, the key of
the music beds. Rendered with the sfx engine from claude-motion:

    node render.js <dir> check      # writes <dir>/sound-timeline.json
    PYTHONPATH=/path/to/claude-motion python3 -m sfx sfx_reel.py --timeline sound-timeline.json --out sfx.wav

render.js mixes the result under the narration (config "sfx": {"file": "sfx.wav", "gainDb": -10}).
For the quieter two-sound version use sfx_minimal.py instead.
"""

from sfx.synth import blip, chime, click, impact, pop, riser, scratch, whoosh

TARGET_LUFS = -18.0
SCALE = [523.25, 587.33, 659.25, 783.99, 880.00, 1046.50, 1174.66, 1318.51]  # C major, C5 to E6


def score(mix, tl):
    dur = tl["duration"]
    evs = [e for e in tl.get("events", []) if 0.05 <= e["t"] <= dur - 0.25]
    whooshes = [e["t"] for e in evs if e["kind"] == "whoosh"]
    impacts = [e["t"] for e in evs if e["kind"] == "impact"]
    busy = lambda t, w: any(abs(t - x) < w for x in whooshes + impacts)
    step, last = 0, {}

    def gap_ok(kind, t, g):
        if t - last.get(kind, -9) < g:
            return False
        last[kind] = t
        return True

    for n, e in enumerate(evs):
        k, t = e["kind"], e["t"]
        side = -0.25 if n % 2 else 0.25
        if k == "whoosh":
            mix.put(max(0.0, t - 0.05), whoosh(e.get("dur", 0.5) + 0.2, 300, 2400, peak=0.55, q=0.8), 0.55, side)
        elif k == "draw" and not busy(t, 0.2):
            mix.put(t, scratch(min(e["dur"], 2.5)), 0.05, side * 0.6)
        elif k == "pop" and not busy(t, 0.15) and gap_ok("pop", t, 0.12):
            f = SCALE[step % len(SCALE)]
            step += 1
            mix.put(t, pop(f * 0.6, f, dur=0.12), 0.2, side * 0.4)
        elif k == "slam":
            mix.put(max(0.0, t - 0.22), whoosh(0.24, 2600, 500, peak=0.85, q=1.0), 0.3, 0.0)
            mix.put(t, pop(170, 70, dur=0.22), 0.65, 0.0)
        elif k == "count":
            ticks = min(14, max(4, int(e["dur"] * 9)))
            for i in range(1, ticks + 1):
                v = i / (ticks + 1)  # equal value steps on the counter's curve
                p = {"in": v ** 0.5, "linear": v}.get(e.get("ease"), 1 - (1 - v) ** (1 / 3))
                mix.put(t + p * e["dur"], click(2500 + 35 * i, dur=0.03), 0.08, side * 0.3)
        elif k == "land" and gap_ok("land", t, 0.25):
            mix.put(t, pop(660, 990, dur=0.14), 0.26, 0.0)
        elif k == "rise":
            mix.put(t, whoosh(max(0.3, min(e["dur"], 0.9)), 250, 1400, peak=0.8, q=1.2), 0.2, side * 0.5)
        elif k == "swish":
            mix.put(t, whoosh(max(0.25, min(e["dur"], 0.5)), 1400, 4200, peak=0.4, q=1.1), 0.15, side * 0.5)
        elif k == "spark":
            mix.put(t, chime([2093.00, 2637.02], dur=0.7, tau=0.18), 0.07, 0.0)
        elif k == "coins":
            for i in range(min(e.get("n", 6), 6)):
                f = [2637.02, 2793.83, 3135.96][i % 3]
                mix.put(t + 0.06 + i * 0.07, chime([f, f * 1.5], dur=0.35, tau=0.07), 0.06, (i % 3 - 1) * 0.4)
        elif k == "clink" and gap_ok("clink", t, 0.08):
            f = [2349.32, 2637.02, 2793.83][n % 3]
            mix.put(t, chime([f, f * 1.5], dur=0.3, tau=0.06), 0.09, side * 0.3)
        elif k == "riser":
            mix.put(max(0.0, t), riser(e.get("dur", 1.0)), 0.18, 0.0)
        elif k == "impact":
            mix.put(t, impact(), 0.5, 0.0)
        elif k == "chime":
            mix.put(t, chime([523.25, 659.25, 783.99, 1046.50], dur=1.8, tau=0.6), 0.13, 0.0)
        elif k == "tick":
            mix.put(t, pop(880, 1320, dur=0.12), 0.24, 0.0)
            mix.put(t + 0.02, blip(1760.0, dur=0.25, tau=0.07), 0.05, 0.0)
