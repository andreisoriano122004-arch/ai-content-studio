"""Minimal sound effects for whiteboard reels (royalty-free, generated procedurally).

Only two sounds, both soft: an air whoosh as each new board slides in, and a small pop as a counter
lands on its final number. Every board change keeps its whoosh; a pop is dropped when another sound is
within MIN_GAP seconds, so the track never gets busy. Rendered with the sfx engine from claude-motion:

    node render.js <dir> check      # writes <dir>/sound-timeline.json: {"duration", "events": [{t, kind, dur}]}
    PYTHONPATH=/path/to/claude-motion python3 -m sfx sfx_minimal.py --timeline sound-timeline.json --out sfx.wav

render.js mixes the result under the narration (config "sfx": {"file": "sfx.wav", "gainDb": -12}).
"""

from sfx.synth import pop, whoosh

TARGET_LUFS = -20.0  # sparse track: mastered quiet, the reel config sets the final level
MIN_GAP = 1.2


def score(mix, tl):
    dur = tl["duration"]
    events = [e for e in tl.get("events", []) if 0.2 <= e["t"] <= dur - 0.4]
    # Transitions first: every board change gets its whoosh. A pop plays only if no other sound is
    # within MIN_GAP seconds of it, so the track stays sparse.
    placed = []
    for i, ev in enumerate(e for e in events if e["kind"] == "whoosh"):
        d = max(0.35, ev.get("dur", 0.5) + 0.15)
        # Start slightly before the push so the air peaks while the board moves.
        mix.put(max(0.0, ev["t"] - 0.05), whoosh(d, 320, 2200, peak=0.55, q=0.8), 0.5, -0.2 if i % 2 else 0.2)
        placed.append(ev["t"])
    for ev in events:
        if ev["kind"] == "land" and all(abs(ev["t"] - p) >= MIN_GAP for p in placed):
            mix.put(ev["t"], pop(620, 930, dur=0.14), 0.35, 0.0)
            placed.append(ev["t"])
