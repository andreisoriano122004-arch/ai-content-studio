# Whiteboard Reels

Facebook Reels for home tips and home remedies explainers, drawn as whiteboard animation (the niche since
2026-12-05; the earlier personal finance reels stay in `reels/` as examples).

## Contents

| Path | What it is |
|---|---|
| `CLAUDE.md` | Standing rules: reel spec, safe frame, script brief, English narration, asian hand, no Chinese labels |
| `skills/home-tips-reel-script/` | Claude Code skill with the script brief, safety rules and QA (4-column table, Facebook caption + hashtags, pinned comment, photo post) |
| `skills/finance-reel-script/` | the earlier finance brief, kept for reference (not installed) |
| `engine/` | Fork of [Matteoikarieth96/whiteboard-video-skill](https://github.com/Matteoikarieth96/whiteboard-video-skill) at `8358f53` (MIT), extended for Reels |
| `reels/200-a-month/` | First reel: script, scenes, voice, config, and `deliverable.md` (Parts 1–3, math, sources) |
| `reels/hysa-vs-savings/`, `reels/emergency-fund/`, `reels/401k-match/` | Later reels; `emergency-fund` adds SFX and a photo post (`photo.json`, Part 4); `401k-match` uses motion v3, synced SFX and the bright bed |
| `patches/` | Fixes for the other installed whiteboard tools (apply with `git apply --binary` on a fresh clone) |
| `docs/` | Install notes for the whiteboard toolkit and the other apps |

### Engine changes (vs. upstream)

- `new_project.sh --reel`: 1080×1920 at 30 fps, 15–30 s length check, safe frame, word-by-word subtitles, asian hand, the real whiteboard.
- Safe frame (`config.safe`): `render.js check` warns about any item outside x 65–1015, y 269–1248 (minus the subtitle band); preview stills shade the no-go zones.
- Word-by-word subtitles (`captionMode: "words"`): `make_audio.py` aligns each word to the narration with Whisper.
- `N(from, to, ...)`: animated counting numbers.
- `edge` voice engine (free Microsoft neural voices, any OS) as the template default.
- Asian hand cursor (`config.hand: "asian"`) from gnipbao/whiteboard-video-engine (MIT, see `engine/assets/hands/NOTICE.txt`).
- `kokoro` voice engine: the Adam voice (`am_adam`), local Kokoro-82M, Apache-2.0.
- Motion: `push` transitions (slide, scale, motion blur), growing bars `B()`, highlighter `HL()`, pop-in text and counters, counter pulse, dots riding chart lines, popping subtitle chunks, dot-grid paper.
- Music: `config.music` mixes a bed under the voice with sidechain ducking; `engine/assets/music/calm_bed.py` renders a royalty-free bed with the claude-motion `sfx` engine.
- Minimal sound effects: `render.js check` writes `sound-timeline.json` (board changes, counter landings); `engine/assets/sound/sfx_minimal.py` renders a sparse whoosh/pop track that `config.sfx` mixes under the voice.
- Motion v3: slam-in type, camera drift and `CAM` moves, counters that ride chart lines, `COINS` bursts, bouncing coin `STACK`s, `SPARK`s, `SHAKE`, one `HERO` moment, `CUE` sounds; `check` tests the safe frame under every camera state.
- Synced SFX: `engine/assets/sound/sfx_reel.py` gives every visible action a quiet matching sound; `engine/assets/music/bright_bed.py` is an upbeat bed in the same key.
- Photo post: `node engine/scripts/photo.js <reel>` renders `photo.json` as a 1080×1350 hand-drawn infographic, with auto-fit and layout/English checks.
- Photoreal objects: `OBJ(kind, x, y, at, dur)` draws a traced outline, wipes in a Blender Cycles render of the real
  object (`engine/assets/objects/`, made by `engine/scripts/blender/objects.py`), then fades the outline; 12 household
  kinds, vector shading as the fallback.
- Real whiteboard: `paper: "whiteboard"` uses a path-traced board plate (`engine/scripts/blender/board.py`;
  `board3d.js` makes it with three.js when Blender is missing).

## Restore in a fresh container

```bash
# Engine as a Claude Code skill (Node 18+, Python 3.9+, ffmpeg, Chrome)
mkdir -p ~/.claude/skills
cp -r whiteboard-reels/engine ~/.claude/skills/whiteboard-video
(cd ~/.claude/skills/whiteboard-video/scripts && npm install)
cp -r whiteboard-reels/skills/home-tips-reel-script ~/.claude/skills/
pip install kokoro-onnx soundfile openai-whisper   # Adam voice and subtitle timing
npx hyperframes tts "hi" -o /tmp/hi.wav            # one-time Kokoro model download
# Only to re-render the 3D objects or the board (the renders ship in engine/assets): Blender as a Python module
python3.13 -m venv .venv-3d && .venv-3d/bin/pip install bpy opencv-python-headless numpy
# Content planning skills (see CLAUDE.md → Content planning)
mkdir -p ~/reels-skills && cd ~/reels-skills && for r in ScrapeCreators/social-media-research-skills \
  sergebulaev/instagram-skills rediumvex/viral-hooks-skill coreyhaines31/marketingskills; do git clone --depth 1 https://github.com/$r; done
for d in social-media-research-skills/skills/*/; do ln -sfn "$PWD/$d" ~/.claude/skills/$(basename $d); done
ln -sfn "$PWD/instagram-skills" ~/.claude/skills/instagram-marketing; ln -sfn "$PWD/viral-hooks-skill" ~/.claude/skills/viral-hooks
for k in social copywriting copy-editing marketing-psychology marketing-plan marketing-ideas competitors; do
  ln -sfn "$PWD/marketingskills/skills/$k" ~/.claude/skills/$k; done
cd -

# Render the sample reel
cd whiteboard-reels/reels/hysa-vs-savings
python3 ~/.claude/skills/whiteboard-video/scripts/make_audio.py .
python3 -c "import json; json.dump({'duration': json.load(open('timeline.json'))['total']}, open('music-timeline.json','w'))"
PYTHONPATH=/path/to/claude-motion python3 -m sfx ~/.claude/skills/whiteboard-video/assets/music/calm_bed.py --timeline music-timeline.json --out music.wav
node ~/.claude/skills/whiteboard-video/scripts/render.js . check   # also writes sound-timeline.json
node ~/.claude/skills/whiteboard-video/scripts/render.js . full    # out/hysa-vs-savings.mp4
```

Behind an HTTPS proxy, `edge-tts` needs the proxy passed explicitly; `make_audio.py` does this from `HTTPS_PROXY`.
