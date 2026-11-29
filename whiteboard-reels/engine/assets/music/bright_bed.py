"""Bright, upbeat music bed for finance reels (royalty-free, generated procedurally).

C major, vi-IV-I-V (Am, F, C, G) at 108 BPM: a warm pad, an eighth-note plucked arpeggio, a soft kick on
beats 1 and 3 and a light tick on the off-beats. Same key as calm_bed.py and the sfx_reel.py chimes.
Rendered with the sfx engine from claude-motion:

    PYTHONPATH=/path/to/claude-motion python3 -m sfx bright_bed.py --timeline music-timeline.json --out music.wav

`music-timeline.json` only needs {"duration": seconds}; render.js mixes it low under the narration
(config "music": {"file": "music.wav", "gainDb": -16, "duck": true}).
"""

from sfx.synth import blip, click, envelope, pad, pop

TARGET_LUFS = -14.0
BPM = 108
BEAT = 60 / BPM
CHORDS = [  # (pad voicing, arpeggio notes: one bar of eighths)
    ([110.00, 220.00, 261.63, 329.63, 440.00], [440.00, 523.25, 659.25, 880.00, 659.25, 523.25, 659.25, 523.25]),  # Am
    ([87.31, 174.61, 220.00, 261.63, 349.23], [349.23, 440.00, 523.25, 698.46, 523.25, 440.00, 523.25, 440.00]),   # F
    ([130.81, 196.00, 261.63, 329.63, 392.00], [392.00, 523.25, 659.25, 783.99, 659.25, 523.25, 659.25, 523.25]),  # C
    ([98.00, 196.00, 246.94, 293.66, 392.00], [392.00, 493.88, 587.33, 783.99, 587.33, 493.88, 587.33, 493.88]),   # G
]


def score(mix, tl):
    dur = tl["duration"]
    bar = 4 * BEAT
    changes, t, i = [], 0.0, 0
    while t < dur:
        changes.append((t, CHORDS[i % 4]))
        t += bar
        i += 1
    volume = envelope([(0, 0), (0.8, 1), (dur - 1.6, 1), (dur, 0)])
    left, right = pad(dur, [(t0, v) for t0, (v, _) in changes], volume=volume, tremolo=0.12)
    mix.put_stereo(0, left, right, gain=0.045)
    for t0, (_, notes) in changes:
        for k, f in enumerate(notes):
            at = t0 + k * BEAT / 2
            if 0.6 < at < dur - 1.6:
                mix.put(at, blip(f, dur=0.3, tau=0.09), 0.035 if k % 2 else 0.045, -0.3 if k % 2 else 0.3)
        for b in range(4):
            at = t0 + b * BEAT
            if 0.6 < at < dur - 1.6:
                if b % 2 == 0:
                    mix.put(at, pop(120, 45, dur=0.22), 0.16, 0.0)
                mix.put(at + BEAT / 2, click(5200, dur=0.03), 0.03, 0.2 if b % 2 else -0.2)
