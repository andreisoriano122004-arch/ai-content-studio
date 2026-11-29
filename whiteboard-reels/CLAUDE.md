# Whiteboard video toolkit

Local install of six whiteboard-video projects. Setup notes, fixes and limits: `docs/INSTALL.md`.
Restore steps for a fresh container: `README.md`.

## Goal

Automated **Facebook Reels**: personal finance and wealth explainers in whiteboard animation.

**Script brief (user-set, always):** every reel script follows `skills/finance-reel-script/SKILL.md`
(Tier-1 USD audience, zero-fluff 0–3 s hook, 8–14-word sentences, curiosity loop every 10–12 s, motion
every 3–4 s, 3–5-word safe-zone text, takeaway + either/or question; deliver the 4-column table, a 2-line
Facebook caption + 5 hashtags, and a pinned comment that is not engagement bait).

Reel rules (user-set, hard):
- **Length 45–75 s.** **1080 × 1920 (9:16), MP4 H.264, 30 fps**, AAC audio. Vertical only.
- **Safe frame:** keep the top 14% (269 px), the bottom 35% (672 px) and 6% (65 px) on each side
  clear. Every animated number, chart, drawing, callout and subtitle stays inside
  **x 65–1015, y 269–1248** (950 × 979 px), so Facebook's captions and buttons never cover the math.
- **No static slideshows or looping GIFs** (Meta demonetizes them). Use animated line graphs,
  whiteboard drawings and moving text callouts; something moves on screen at all times.
- **Large word-by-word subtitles** for silent scrollers, timed to the narration, inside the safe frame.
- **Open on a bold visual hook** in the first second (e.g. `$200/mo → $1,048,000` counting up on
  screen), then explain the context.
- Finance accuracy: compute every number exactly, state the assumptions on screen (rate, years),
  check claims in two sources, no promised returns, and show "Educational only, not financial advice".

## User preferences (always apply)

- **Check errors before any final output.** Run the Pre-delivery QA in `skills/finance-reel-script/SKILL.md`
  and fix every failure before sending a reel or deliverable.
- **No politics.** No politicians, parties, elections, administrations, shutdowns or policy debates in
  scripts, captions, comments or visuals; rates and inflation are stated as neutral facts.
- **No Chinese labels.** Everything drawn into a video or preview (labels, titles, `--draw-text`,
  annotation `label` / `narrativeRole` / `storyBasis`, storyboard notes) is written in English.
- **Voice: Adam.** Reels use Kokoro `am_adam` (local, Apache-2.0). VoiceStudio's own Adam needs Apple Silicon, and its
  OmniVoice cloning is CC-BY-NC (not for monetized reels). Low music bed under every reel.
- **Sound effects always on, kept subtle under the voice; background music always on.** Since the
  2026-11-29 "10x better animation and sound" request, every visible action gets a quiet synced sound
  (`assets/sound/sfx_reel.py`, at least 10 dB under the voice) over a low bed (`assets/music/bright_bed.py`);
  `sfx_minimal.py` is the two-sound version. Animation uses motion v3 (slam, riding counters, camera drift,
  coins, sparks, one hero moment).
- **After every video, also make a photo post with captions.** A 1080 × 1350 hand-drawn infographic of the
  reel's key numbers (`photo.json` → `scripts/photo.js`), plus its own Facebook caption, hashtags and alt text.
- **Narration is always English.** Write scripts and narration in English (translate non-English
  sources) and voice them with an English voice: Edge `en-US-AvaNeural` (gnipbao default, and the
  `edge` engine of whiteboard-video), Felttip `en-US-GuyNeural`, HyperFrames Kokoro `af_heart`.
  SpeedPainter: `language: en`.
- **Always use the 4th hand model, `asian`.** gnipbao engine: `--hand asian` (its default).
  srt-whiteboard-animation: the `asian` preset (its default; pass no hand argument).

## Running things in this container

- Prefix Node commands that download models or call Edge TTS with `NODE_USE_ENV_PROXY=1`
  (HyperFrames transcribe/tts). Felttip and the Python tools handle the proxy themselves.
- gnipbao engine: `WHITEBOARD_ENGINE_PYTHON=/home/user/whiteboard-video/.venv/bin/python`, and from
  outside `gnipbao_whiteboard-video-engine/` also set `WHITEBOARD_INFORMATIVE_DRAWINGS_CMD` /
  `WHITEBOARD_ANIME2SKETCH_CMD` (see `INSTALL.md`).
- Faster HyperFrames renders: `HYPERFRAMES_BROWSER_PATH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`.
