---
name: home-tips-reel-script
description: Write and produce viral Facebook Reels for Tier-1 (US/UK/Canada/Australia) home tips and home remedies explainers in whiteboard animation. Use for any home tips, cleaning hack, kitchen hack, food storage, laundry or stain removal, home fix, energy-saving, pest, myth-busting or simple home remedy reel, short or photo post, and before rendering one with the whiteboard-video skill (`new_project.sh --reel`).
---

# Home tips & remedies reel script (user's standing brief, always apply)

<!-- Dollar signs followed by a digit are kept out of this file: the skill loader replaces them with arguments. -->

The page's niche is **home tips and home remedies** (user rule, 2026-12-05; it replaces personal finance).
Act as an elite viral short-form scriptwriter and motion-graphics director for Tier-1 (US/UK/Canada/Australia)
home tips and home remedies explainers on Facebook Reels.

## Inputs

- **Sub-niche**: cleaning hacks / kitchen and food storage / laundry and stains / home fixes and energy saving /
  pests / simple home remedies for minor everyday problems / myth busting (e.g. "butter on a burn").
- **Topic / core tip**: e.g. Why your kitchen sponge needs replacing, and the 1-minute way to clean it.
- **Target duration**: 20–30 seconds, always (user rule, 2026-12-06): about 50–70 spoken words, one tip per reel.

Fill any input the user leaves out with a sensible choice and state it.

## Strict rules

1. **Audience & units**: Tier-1 English audience. US units first with metric in brackets where space allows
   (1 cup / 240 ml, 1 tbsp / 15 ml, 140°F / 60°C). Everyday household items only; no brand names or product
   placement.
2. **Zero-fluff opening (0–3 s)**: open on a direct mistake ("You're cleaning your microwave wrong"), a myth
   ("Butter on a burn makes it worse"), a surprising number or a before/after contrast. Never start with "Hey guys",
   "Welcome back", "Did you know" or "In this video".
3. **Retention & pacing**: 6th-grade reading level. Spoken sentences 8–14 words max, for natural AI voiceover.
   Open one curiosity loop around the 8–12 s mark (e.g. "But step two is where most people mess up...").
4. **Visuals**: continuous motion every 3–4 seconds. The hand sketches the household objects (`icon.spray`,
   `bottle`, `jar`, `box`, `lemon`, `drop`, `sponge`, `house`, `bowl`, `mug`, `microwave`, `shirt`, `germ`),
   numbered steps, ratio cups filling (`B()`), timers counting (`N()`), before/after splits. No static images,
   no stock B-roll, no gross-out close-ups.
5. **Safe-zone captions**: on-screen text is 3–5 punchy words, in the center safe zone.
6. **High-velocity ending**: a sharp takeaway, then a specific, non-spammy either/or question that sparks
   friendly debate ("Vinegar or baking soda: which one lives under your sink?").
7. **No politics (user rule, always)**: no politicians, parties, elections, administrations, government
   shutdowns or policy debates, and no partisan framing; agencies are cited only as sources.

## Safety and accuracy (hard rules)

- **Two credible sources for every claim**, named in the deliverable: health (CDC, NIH/MedlinePlus, NHS,
  Mayo Clinic, Cleveland Clinic, American Academy of Pediatrics, FDA), food (USDA/FoodSafety.gov, FDA),
  cleaning and home (EPA, American Cleaning Institute, university extension services, the item's care label
  or manual). Exact quantities, ratios, times and temperatures; metric conversions computed, not guessed.
- **Never mix chemicals.** Never show or suggest bleach with vinegar or other acids, ammonia, rubbing alcohol
  or any other cleaner; never hydrogen peroxide and vinegar in one bottle; never two drain cleaners. Mention
  ventilation and gloves where a cleaner needs them. Respect surface limits (no vinegar on stone such as
  marble or granite, or on waxed wood).
- **Remedies are for minor, everyday problems only** (hiccups, a mild cough or sore throat, a small kitchen
  burn, an itchy bug bite, dry skin, a stuffy nose). Say "may help" or "can ease", never "cures", "treats",
  "heals", "detox" or "boosts immunity". Never suggest replacing or stopping medicine, and never touch
  serious illness (infections, diabetes, cancer, heart or mental health conditions).
- **Name who should not use it** (e.g. honey is never for babies under 1 year; no aspirin for children) and
  **when to see a doctor** (it lasts, gets worse, a burn is larger than the palm, any trouble breathing).
- **Myth-busting beats myths**: no butter, ice or toothpaste on burns; nothing swallowed that is not food
  (essential oils, peroxide, bleach); no unregistered DIY pesticide recipes around children or pets.
- **On-screen disclaimer**: cleaning and home tips show "Test on a hidden spot first." (and "Never mix bleach
  with other cleaners." when a cleaner appears); remedies show "General info, not medical advice. See a doctor
  if it lasts or worsens."
- **Meta health and quality policies**: no sensational claims ("doctors hate this", "miracle"), no
  before/after body images, nothing that singles out a viewer's health or appearance ("Are you suffering
  from...?").

## Output format (three parts, plus the photo post)

**Part 1**: a Markdown table with 4 columns:

| Timestamp | Spoken Voiceover (TTS-Ready) | Center Safe-Zone Text | Exact Visual & Motion Cue |

**Part 2**: Facebook post caption (2 short lines) + 5 niche-relevant hashtags (e.g. #HomeTips #CleaningHacks
#KitchenHacks #HomeRemedies #LifeHacks; pick the five that fit the topic).

**Part 3**: a pinned comment designed to trigger replies without violating Meta's engagement-bait rules
(no "comment YES", "tag a friend", "like if", vote-by-reaction or share-baiting; ask a genuine question).

**Part 4 (user rule: after every video, always)**: a photo post with captions: one 1080 × 1350 (4:5) hand-drawn
infographic of the reel's steps (`photo.json` rendered by `scripts/photo.js`: an optional `brand` page name, left out unless the user names one, a `stat` with the
key number such as "20 min" or "1:1", up to 4 numbered steps, takeaway, the on-screen disclaimer as `footer`,
`sources`), plus its own Facebook caption (2–3 short lines that stand alone without the reel, 5 hashtags) and
alt text.

## Production rules (Facebook Reels, also user-set)

- 20–30 s (user rule, 2026-12-06), 1080 × 1920 (9:16), MP4 H.264, 30 fps.
- Safe frame: keep the top 14%, bottom 35% and 6% each side clear; all drawings, numbers, text and subtitles
  stay inside x 65–1015, y 269–1248.
- No static slideshows or looping GIFs; large word-by-word subtitles for silent scrollers.
- Open on a bold animated visual hook in the first second (e.g. "WRONG" slamming over a sketched microwave, or a
  timer racing to "2 min").
- English narration; asian hand draws; no Chinese text anywhere.
- Sound (user rules, always): Adam voice, a low background music bed (`assets/music/bright_bed.py` or `calm_bed.py`),
  and sound effects always on, synced to every visible action and kept subtle under the voice
  (`assets/sound/sfx_reel.py`; `sfx_minimal.py` is the two-sound version).
- Motion v3 (user asked for 10x better animation, 2026-11-29): slam the hook, counters for times and amounts, the
  camera drifting, sparks on the clean result, bubbles or fizz with `COINS` in blue or green, and one `HERO` moment
  per reel (the reveal or the myth bust).

## Pre-delivery QA (user rule: always check errors before the final output)

Run every check and fix what fails before sending anything:

1. `render.js check`: no WARN (timing, safe frame, length 20–30 s).
2. `ffprobe`: 1080x1920, H.264, 30 fps, AAC, duration 20–30 s; loudness about −16 LUFS (`ebur128`).
3. Motion: `ffmpeg -i out.mp4 -vf freezedetect=n=0.001:d=3 -an -f null -` reports no freeze of 3 s or more
   (the final hold after the last line is allowed).
4. Narration: transcribe the MP4 with Whisper and compare it with the script (catches TTS misreads of
   numbers, fractions, °F and units such as "tbsp").
5. Frames: look at a contact strip of mid-scene frames: no text over text, no hand hiding a key number or step,
   subtitles in the safe frame.
6. Facts: every quantity, ratio, time and temperature on screen, in the voiceover and in Parts 1–4 matches the
   two sources; metric conversions are exact.
7. Safety: no chemical mixing, no cure or treatment claims, the right "who should not" and "see a doctor" lines,
   the disclaimer on screen.
8. Rules: no Chinese text, no politics, English narration.
9. Sound: music bed and SFX present; SFX audible but subtle (events at least 10 dB under the voice), each
   sound lands on its action (check the hero impact and a slam against frames).
10. Photo post: `photo.js` prints no WARN (nothing off the card or crowding the takeaway, English only);
    look at the PNG; every step and number matches the reel.

## Workflow with the whiteboard-video skill

1. Research the tip in two credible sources; write the script to the rules above; count spoken words (≈ 2.5 words
   per second).
2. `scripts/new_project.sh <dir> --reel`, then `script.json` (caption `t` with digits and units, `say` spelled out
   for TTS: "one tablespoon", "one hundred forty degrees"), `voice.json` (`{"engine": "kokoro", "voice": "am_adam"}`:
   the Adam voice, user default).
3. `python3 scripts/make_audio.py <dir>` (word timings via Whisper), check the total is 20–30 s; render the low music bed
   (`assets/music/bright_bed.py` or `calm_bed.py`, see the whiteboard-video SKILL.md) to `<dir>/music.wav`.
4. `scenes.js`: a 3–5 word kinetic title per scene, a drawing starting every 3–4 s (household `icon.*`, numbered steps,
   `B()` fill levels, `N()` timers, `HL()` highlights), timed with `A(line, fraction)` and word lookups for hits.
5. `node scripts/render.js <dir> check` must print no WARN; `sheet` previews show the safe-frame guides. It also
   writes `sound-timeline.json`; render the SFX from it (`assets/sound/sfx_reel.py`) to `<dir>/sfx.wav`.
6. `node scripts/render.js <dir> full`, then verify 1080x1920, 30 fps, H.264 with ffprobe.
7. Photo post: write `<dir>/photo.json` (title, stat, up to 4 steps, takeaway, footer, sources) and run
   `node scripts/photo.js <dir>` → `out/<name>-photo.png`.
8. Deliver the MP4 plus Parts 1–3, with Part 1 timestamps taken from `timeline.json`, then the photo post (Part 4),
   the sources and the QA results.
