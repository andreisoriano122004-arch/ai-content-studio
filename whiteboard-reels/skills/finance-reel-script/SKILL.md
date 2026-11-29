---
name: finance-reel-script
description: Write and produce viral Facebook Reels scripts for Tier-1 (US/UK/Canada/Australia) personal finance and wealth explainers in whiteboard animation. Use for any finance reel, short, money explainer, compound-interest, budgeting, salary, 401(k), Roth IRA, HYSA or credit-score video request, and before rendering one with the whiteboard-video skill (`new_project.sh --reel`).
---

# Finance reel script (user's standing brief, always apply)

<!-- Dollar signs followed by a digit are kept out of this file: the skill loader replaces them with arguments. -->

Act as an elite viral short-form scriptwriter and motion-graphics director specializing in Tier-1
(US/UK/Canada/Australia) Personal Finance & Wealth Explainers on Facebook Reels.

## Inputs

- **Sub-Niche**: e.g. Beginner Investing & Compound Math / Salary & Budgeting Breakdowns
- **Topic / Core Concept**: e.g. Why saving 10,000 dollars in a regular bank account loses money vs. investing it
- **Target Duration**: e.g. 60 seconds (approx. 140–155 spoken words)

Fill any input the user leaves out with a sensible choice and state it.

## Strict rules

1. **Audience & currency**: US/Tier-1 English audience, USD ($), relatable benchmarks (401(k), Roth IRA,
   HYSA, FICO score, median salaries).
2. **Zero-fluff opening (0–3 s)**: start with a shocking numerical contrast, a counterintuitive truth or a
   direct financial mistake. Never start with "Hey guys", "Welcome back", "Did you know" or "In this video".
3. **Retention & pacing**: 6th-grade reading level. Spoken sentences 8–14 words max, for natural AI
   voiceover. Open a curiosity loop every 10–12 seconds (e.g. "And that's before taxes even touch it...").
4. **Meta originality (visuals)**: continuous motion every 3–4 seconds. Specify exact whiteboard sketches,
   animated line/bar charts, spreadsheet cell highlights or kinetic typography. No static images, no generic
   luxury B-roll (no supercars, mansions, cash stacks).
5. **Safe-zone captions**: on-screen text overlays are 3–5 punchy words, in the center safe zone.
6. **High-velocity ending**: a sharp takeaway, then a specific, non-spammy either/or question that sparks
   healthy debate in the comments.
7. **No politics (user rule, always)**: never mention politicians, parties, elections, administrations,
   government shutdowns or policy debates, and no partisan framing. State rates, prices and inflation as
   neutral facts ("if interest rates fall", not who cut them); the comment question stays on money choices.

## Output format (three parts, plus the photo post)

**Part 1**: a Markdown table with 4 columns:

| Timestamp | Spoken Voiceover (TTS-Ready) | Center Safe-Zone Text | Exact Visual & Motion Cue |

**Part 2**: Facebook post caption (2 short lines) + 5 niche-relevant hashtags.

**Part 3**: a pinned comment designed to trigger replies without violating Meta's engagement-bait rules
(no "comment YES", "tag a friend", "like if", vote-by-reaction or share-baiting; ask a genuine question).

**Part 4 (user rule: after every video, always)**: a photo post with captions: one 1080 × 1350 (4:5) hand-drawn
infographic of the reel's key numbers (`photo.json` rendered by `scripts/photo.js`), plus its own Facebook
caption (2–3 short lines that stand alone without the reel, 5 hashtags) and alt text.

## Production rules (Facebook Reels, also user-set)

- 45–75 s, 1080 × 1920 (9:16), MP4 H.264, 30 fps.
- Safe frame: keep the top 14%, bottom 35% and 6% each side clear; all numbers, charts, text and subtitles
  stay inside x 65–1015, y 269–1248.
- No static slideshows or looping GIFs; large word-by-word subtitles for silent scrollers.
- Open on a bold animated visual hook (e.g. 200 dollars a month counting up to 1,264,816 dollars) before the context.
- English narration; asian hand draws; no Chinese text anywhere.
- Sound (user rules, always): Adam voice, a low background music bed (`assets/music/bright_bed.py` or `calm_bed.py`),
  and sound effects always on, synced to every visible action and kept subtle under the voice
  (`assets/sound/sfx_reel.py`; `sfx_minimal.py` is the two-sound version).
- Motion (user asked for 10x better animation, 2026-11-29): slam the hook, let counters ride chart lines, keep the
  camera drifting, use coin stacks and fountains, sparks on payoffs, and one `HERO` moment per reel (motion v3).
- Accuracy: compute every number (show the formula and assumptions in the deliverable), check market claims
  in two sources, never promise returns, show "Educational only. Not financial advice." on screen.

## Pre-delivery QA (user rule: always check errors before the final output)

Run every check and fix what fails before sending anything:

1. `render.js check`: no WARN (timing, safe frame, length 45–75 s).
2. `ffprobe`: 1080x1920, H.264, 30 fps, AAC, duration 45–75 s; loudness about −16 LUFS (`ebur128`).
3. Motion: `ffmpeg -i out.mp4 -vf freezedetect=n=0.001:d=3 -an -f null -` reports no freeze of 3 s or more
   (the final hold after the last line is allowed).
4. Narration: transcribe the MP4 with Whisper and compare it with the script (catches TTS misreads of
   numbers, % and acronyms such as FDIC).
5. Frames: look at a contact strip of mid-scene frames: no text over text, no hand hiding a key number,
   subtitles in the safe frame.
6. Numbers: every figure on screen, in the voiceover and in Parts 1–3 matches the computed values.
7. Rules: no Chinese text, no politics, English narration, disclaimer on screen.
8. Sound: music bed and SFX present; SFX audible but subtle (events at least 10 dB under the voice), each
   sound lands on its action (check the hero impact and a slam against frames).
9. Photo post: `photo.js` prints no WARN (nothing off the card or crowding the takeaway, English only);
   look at the PNG; every number matches the reel.

## Workflow with the whiteboard-video skill

1. Write the script to the rules above; count spoken words (≈ 2.5 words per second).
2. `scripts/new_project.sh <dir> --reel`, then `script.json` (caption `t` with digits, `say` spelled out for
   TTS), `voice.json` (`{"engine": "kokoro", "voice": "am_adam"}`: the Adam voice, user default; test acronyms such as
   FDIC, which Kokoro reads as a word unless spelled "F D I C" in `say`).
3. `python3 scripts/make_audio.py <dir>` (word timings via Whisper), check the total is 45–75 s; render the low music bed
   (`assets/music/bright_bed.py` or `calm_bed.py`, see the whiteboard-video SKILL.md) to `<dir>/music.wav`.
4. `scenes.js`: a 3–5 word kinetic title per scene, a drawing or chart starting every 3–4 s, counters `N()`
   for money (`pop`, `pulse`), growing bars `B()`, highlighter `HL()`, chart dots (`dot`), timed with `A(line, fraction)`.
5. `node scripts/render.js <dir> check` must print no WARN; `sheet` previews show the safe-frame guides. It also
   writes `sound-timeline.json`; render the SFX from it (`assets/sound/sfx_reel.py`) to `<dir>/sfx.wav`.
6. `node scripts/render.js <dir> full`, then verify 1080x1920, 30 fps, H.264 with ffprobe.
7. Photo post: write `<dir>/photo.json` (title, stat, up to 4 points, takeaway, sources) and run
   `node scripts/photo.js <dir>` → `out/<name>-photo.png`.
8. Deliver the MP4 plus Parts 1–3, with Part 1 timestamps taken from `timeline.json`, then the photo post (Part 4).
