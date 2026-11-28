# Whiteboard video toolkit: what is installed

All repos are cloned in `/home/user/whiteboard-video/`. Sample renders from each tool are in `test-renders/`.
Local fixes are saved as `patches/<repo>.patch` (`git apply --binary` on a fresh clone).

| Project | Installed as | Verified |
|---|---|---|
| Matteoikarieth96/whiteboard-video-skill | skill `whiteboard-video` (`~/.claude/skills`), `npm install` in `scripts/` | 31 s 1080p example rendered with Edge TTS narration |
| brandonvant/claude-skill-whiteboard-explainer | skill `whiteboard-explainer` + HyperFrames CLI 0.9.104 and its 6 core skills | Whisper word timing, scripts, HyperFrames render |
| gnipbao/whiteboard-video-engine | editable install in `.venv` (CPU torch, Informative Drawings + Anime2Sketch weights in `tools/`) | 211 tests pass, photo-to-whiteboard render, line art |
| gnipbao/codex-whiteboard-video-skill | `~/.codex/skills/whiteboard-video`, plus Claude copy `codex-whiteboard-video` | `doctor` all OK (OpenAI/Doubao keys optional) |
| SpeedPainterOrg/explainer-video | skill `create-explainer-video` + user MCP server `explainer-video` | MCP reachable; needs a Google sign-in (not possible from a cloud session) |
| geeklee/srt-whiteboard-animation | skill `srt-whiteboard-animation`, own `.venv` | scene render, region preview, SRT parse, merge |
| shahnoormujawar/FelttipAI (real name `FelttipAI-Prompt-to-whiteboard-video-in-sec`) | `pnpm install`, `.env` from example | typecheck, Edge TTS narration, 35 s render |

`peedPainterOrg/explainer-video` does not exist; `SpeedPainterOrg/explainer-video` was installed.

## Fixes applied

- gnipbao engine: Edge TTS now passes `HTTPS_PROXY` (it was ignored); two tests cleared `MOCK` so `make test` passes; `list-styles` / `recommend-styles` print English names only.
- gnipbao skill: English `--draw-text` example, `--hand asian` everywhere, preferences section.
- geeklee: Chinese text removed from the pen in `drawing-hand.png`; new default hand `asian` (`assets/hand-asian.png`, from gnipbao, MIT) with `--tip-anchor` / `--hand-height`; preview labels English/ASCII only and font lookup works off Windows; `preview.html` UI and example annotation in English; SKILL.md requires English labels.
- FelttipAI: `msedge-tts` 2.0.6 → 2.1.1 (old token got HTTP 403); Edge TTS uses an `https-proxy-agent`; render workers register tsx via `renderWorkerEntry.mjs` (extensionless imports failed in worker threads on Node 22.18+).
- English narration everywhere: gnipbao default voice `en-US-AvaNeural` (was Chinese) and its planner writes English narration and labels; whiteboard-video gained a free `edge` voice engine (any OS) as the template default and no longer asks for a language; whiteboard-explainer, codex-whiteboard-video and create-explainer-video instructions require English narration.
- brandonvant: `scipy` installed (needed by `isolate-elements.py`, not listed).
- System Python: CPU torch, openai-whisper, scipy, kokoro-onnx, soundfile, transformers. HyperFrames built whisper.cpp; Docker daemon started.

## Still needs you

- FelttipAI planning stage: `OPENROUTER_API_KEY` in `shahnoormujawar_FelttipAI/.env`.
- gnipbao script-to-story with generated storyboards: `OPENAI_API_KEY` (or Doubao for its TTS).
- SpeedPainter: its MCP server needs a Google sign-in that cannot be done from a cloud session. Run its installer in Claude Code on your own computer (`npx --yes github:SpeedPainterOrg/explainer-video`) and sign in there.
- Matteoikarieth96 voices: macOS `say` does not exist on Linux; use Edge TTS clips as `files` voice, or ElevenLabs/OpenAI keys.
