"""Calm, warm music bed for finance reels (royalty-free, generated procedurally).

C major, I-V-vi-IV (C, G, Am, F) on a soft pad, with a quiet plucked arpeggio at 100 BPM.
Rendered with the sfx engine from claude-motion:

    PYTHONPATH=/path/to/claude-motion python3 -m sfx calm_bed.py --timeline music-timeline.json --out music.wav

`music-timeline.json` only needs {"duration": seconds}; render.js mixes the result low under the
narration (config "music": {"file": "music.wav", "gainDb": -16, "duck": true}).
"""

from sfx.synth import blip, envelope, pad

TARGET_LUFS = -14.0
BPM = 100
BEAT = 60 / BPM
CHORDS = [  # (pad voicing, arpeggio notes)
    ([130.81, 196.00, 261.63, 329.63, 392.00], [523.25, 659.25, 783.99, 659.25]),   # C
    ([98.00, 196.00, 246.94, 293.66, 392.00], [493.88, 587.33, 783.99, 587.33]),    # G
    ([110.00, 220.00, 261.63, 329.63, 440.00], [440.00, 523.25, 659.25, 523.25]),   # Am
    ([87.31, 174.61, 220.00, 261.63, 349.23], [440.00, 523.25, 698.46, 523.25]),    # F
]


def score(mix, tl):
    dur = tl["duration"]
    bar = 4 * BEAT
    changes, t, i = [], 0.0, 0
    while t < dur:
        changes.append((t, CHORDS[i % 4]))
        t += bar
        i += 1
    volume = envelope([(0, 0), (1.5, 1), (dur - 1.8, 1), (dur, 0)])
    left, right = pad(dur, [(t0, voicing) for t0, (voicing, _) in changes], volume=volume, tremolo=0.15)
    mix.put_stereo(0, left, right, gain=0.05)
    for t0, (_, notes) in changes:
        for k, f in enumerate(notes):
            at = t0 + k * BEAT
            if 1.0 < at < dur - 2.0:
                mix.put(at, blip(f, dur=0.5, tau=0.16), 0.045, -0.35 if k % 2 else 0.35)
