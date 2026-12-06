# Whiteboard video toolkit

Local install of six whiteboard-video projects. Setup notes, fixes and limits: `docs/INSTALL.md`.
Restore steps for a fresh container: `README.md`.

## Goal

Automated **Facebook Reels**: **home tips and home remedies** explainers in whiteboard animation (user rule,
2026-12-05: always this niche from now on; it replaces the earlier personal finance reels, kept in `reels/` as examples).

**Script brief (user-set, always):** every reel script follows `skills/home-tips-reel-script/SKILL.md`
(US audience in American English, a very good 0–3 s hook, 8–14-word sentences, one curiosity loop mid-reel, motion
every 3–4 s, 3–5-word safe-zone text, takeaway + either/or question; deliver the 4-column table, a 2-line
Facebook caption + 5 hashtags, and a pinned comment that is not engagement bait).

Reel rules (user-set, hard):
- **Length 15–30 s** (user rule, 2026-12-06, changed the same day from 20–30 s; was 45–75 s for the finance reels). **1080 × 1920 (9:16), MP4 H.264, 30 fps**, AAC audio. Vertical only.
- **Safe frame:** keep the top 14% (269 px), the bottom 35% (672 px) and 6% (65 px) on each side
  clear. Every animated number, chart, drawing, callout and subtitle stays inside
  **x 65–1015, y 269–1248** (950 × 979 px), so Facebook's captions and buttons never cover the content.
- **No static slideshows or looping GIFs** (Meta demonetizes them). Use animated line graphs,
  whiteboard drawings and moving text callouts; something moves on screen at all times.
- **Large word-by-word subtitles** for silent scrollers, timed to the narration, inside the safe frame.
- **Open on a bold visual hook** in the first second (e.g. "WRONG" slamming over a sketched microwave, or a
  timer racing to "2 min"), then explain the context.
- Accuracy and safety: every claim checked in two credible sources (US sources: CDC, Mayo Clinic, USDA, EPA, care
  labels...), exact quantities and temperatures with metric conversions, never mix cleaning chemicals, remedies
  only for minor everyday problems with "may help" wording, who should not use it and when to see a doctor, and the
  on-screen disclaimer ("Test on a hidden spot first." / "General info, not medical advice.").

## Content planning (installed 2026-12-06)

Skills cloned under `/home/user/reels-skills/` (reviewed; plain instructions) and linked into `~/.claude/skills/`:
- Research what works: ScrapeCreators `trend-discovery`, `outlier-post-finder`, `comment-mining`,
  `competitor-social-research`, `creator-profile-teardown`, `transcript-intelligence` and 7 more. They need a
  ScrapeCreators API key (`SCRAPECREATORS_API_KEY`, paid); ask the user before requesting one.
- Hooks and captions: `viral-hooks` (100 formulas), `instagram-marketing` (first-125-character caption hook,
  hashtags, weekly Reels plan; reading live data needs `APIFY_TOKEN`), `copywriting`, `copy-editing`, `social`,
  `marketing-psychology`, `marketing-plan`, `marketing-ideas`, `competitors` (coreyhaines31/marketingskills).
- Already connected, no install: Windsor.ai `facebook_organic` (the Page's own Reels and post insights) and vidIQ
  (outlier Reels and TikToks, trending videos).
The house brief (`home-tips-reel-script`) still wins where they disagree: US audience, safety rules, no politics,
no engagement bait.

## User preferences (always apply)

- **Always plan the content before we create** (user rule, 2026-12-06). Before any script, object or render,
  show the user a content plan (topic, hook, key claim with its two US sources, the objects it needs, posting
  date and time) and wait for their OK. Approved plans live in `whiteboard-reels/plans/`.
- **Draw everything realistic, every time** (user rule, 2026-12-06). Every object in a reel or photo post is a
  photoreal Blender Cycles render (`scripts/blender/objects.py`): real materials, real printed labels in US
  English, no blank labels, no flat toy colours. Never use the vector `icon.*` drawings or `OBJ(..., {vector: true})`.
  An object a plan needs that has no sprite yet gets modelled in Blender before the reel is built.
  "Always the content is realistic" (user, 2026-12-06): the whole reel looks and reads real: photoreal objects, real
  marker strokes on the real board, real-world situations, true numbers and claims, no cartoon props or exaggeration.
  **Everything is drawn on the whiteboard** (user, 2026-12-06): no white boxes or panels over the board, subtitles
  print straight on it with no box, and photo posts use the Cycles board too (`assets/boards/whiteboard-1080x1350.png`).
- **Always target the US audience** (user rule, 2026-12-06): US homes, US calendar, US dollars, US sources,
  posts timed for US evenings (about 7–9 pm Eastern).
- **Always a very good hook, US English, captions made for Facebook Reels** (user rule, 2026-12-06). Pick the
  best of 5 hook options (works on mute in 1 s, specific, stakes for "you", pays off with no bait); write everything
  in American spelling and words (color, mold, trash can, faucet, paper towels); burned-in word-by-word subtitles
  (one line, at most 3 words, spoken word highlighted, in the safe frame) with Facebook's auto-captions left off;
  the post caption's first line is a 40–80-character hook with search words. Details: rules 1, 2 and 5 of
  `skills/home-tips-reel-script/SKILL.md`.
- **Check errors before any final output.** Run the Pre-delivery QA in `skills/home-tips-reel-script/SKILL.md`
  and fix every failure before sending a reel or deliverable.
- **No politics.** No politicians, parties, elections, administrations, shutdowns or policy debates in
  scripts, captions, comments or visuals; agencies appear only as neutral sources.
- **No Chinese labels.** Everything drawn into a video or preview (labels, titles, `--draw-text`,
  annotation `label` / `narrativeRole` / `storyBasis`, storyboard notes) is written in English.
- **Voice: Adam.** Reels use Kokoro `am_adam` (local, Apache-2.0). VoiceStudio's own Adam needs Apple Silicon, and its
  OmniVoice cloning is CC-BY-NC (not for monetized reels). Low music bed under every reel.
- **Sound effects always on, kept subtle under the voice; background music always on.** Since the
  2026-11-29 "10x better animation and sound" request, every visible action gets a quiet synced sound
  (`assets/sound/sfx_reel.py`, at least 10 dB under the voice) over a low bed (`assets/music/bright_bed.py`);
  `sfx_minimal.py` is the two-sound version. Animation uses motion v3 (slam, riding counters, camera drift,
  coins or fizz, sparks, one hero moment).
- **After every video, also make a photo post with captions.** A 1080 × 1350 hand-drawn infographic of the
  reel's key steps (`photo.json` → `scripts/photo.js`), plus its own Facebook caption, hashtags and alt text.
- **No Sketchonomics.** The user dropped that page name and its logo (2026-12-06): never use it in reels,
  photo posts or captions. The new page name is **Home Tips Board** (@hometipsboard, user-confirmed 2026-12-06): use it as `brand` in `photo.json`.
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
