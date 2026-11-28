# Installed apps (this container)

| App | Location | How it was installed | Verified |
|---|---|---|---|
| VoiceStudio (your fork) | `/home/user/voicestudio` | `bun install --frozen-lockfile`, `OMNIVOICE_TORCH_VARIANT=cpu bun run setup:api` | backend `/health` ok (v0.5.9-beta.7), `bun run build:web` ok, working tree clean |
| Open Higgsfield (`wide-trace/open-higgsfield`) | `/home/user/open-higgsfield` | `pnpm install --frozen-lockfile`, `pnpm build` | `pnpm start` serves the studio on :3000, no console errors |
| OpenWhispr (`OpenWhispr/openwhispr`) | `/home/user/openwhispr` | Node 24 (`~/.local/node24`), `ONNXRUNTIME_NODE_INSTALL=skip npm ci`, Electron binary, native helpers, runtime binaries and models | typecheck, renderer build; tests see "OpenWhispr tests" below |
| caveman (`JuliusBrussee/caveman`) | Claude Code plugin `caveman@caveman` 4.2.0 (user scope) | `claude plugin marketplace add JuliusBrussee/caveman && claude plugin install caveman@caveman` | enabled; turns on at the next session start |

Your `higgsfield` repo is the LLM-training framework, a different project from Open Higgsfield.

## Run them

```bash
# VoiceStudio: backend on :3900, web UI dev server
cd /home/user/voicestudio && bun run dev:web
# Open Higgsfield: studio on :3000 (needs a platform key in the app, HF_API_BASE_URL, and OPEN_HIGGSFIELD_READ_WRITE_TOKEN for uploads)
cd /home/user/open-higgsfield && pnpm start
# OpenWhispr: desktop app, needs a display (Node 24 on PATH)
cd /home/user/openwhispr && PATH=$HOME/.local/node24/bin:$PATH npm start
```

## OpenWhispr tests

`better-sqlite3` is built for Electron (the app needs that). Plain-Node tests need the Node build, as upstream CI does:

```bash
cd /home/user/openwhispr && export PATH=$HOME/.local/node24/bin:$PATH
npm rebuild better-sqlite3                       # Node ABI, for npm test
npm test                                         # over 1 h on this 4-core container
node_modules/.bin/electron-rebuild -f -w better-sqlite3   # back to Electron ABI for npm start
```

With the Electron build, 4 tests in `accountScopeIpc.test.js` fail (activation storage can't open, so its uploads never start) and 2 database tests skip. After the Node rebuild, both files pass: 133/133 and 43/43. The full suite hit the 1 h limit at 3,593 tests; its only failures were those 4.

## Fixes and workarounds

- OpenWhispr needs Node 24 (system has 22): official tarball, SHA-256 checked, in `~/.local/node24`; system Node unchanged.
- onnxruntime-node tried to fetch CUDA files from NuGet (blocked, and no GPU): `ONNXRUNTIME_NODE_INSTALL=skip` keeps the bundled CPU runtime.
- Electron headers for native rebuilds: `www.electronjs.org` and `artifacts.electronjs.org` added to the environment allowlist.
- Native helpers needed `libx11-dev libxtst-dev libatspi2.0-dev` (apt).
- Release lookups go through the GitHub API, which this session only allows for its own repos (401/403). The two missing assets (qdrant v1.20.1, meeting-aec-helper v1.0.0) were downloaded directly from GitHub releases. qdrant uses the static musl build because the glibc build needs glibc 2.43 (container has 2.39).
- Model downloads (embedding model, Silero VAD) need `NODE_USE_ENV_PROXY=1`.
- OpenWhispr's `download:whisper-cpp` / `download:llama-server` (used by packaging builds, not `npm start`) hit the same GitHub API limit.
- caveman: only the Claude Code plugin (voice + skills + local hooks) is installed. The 4.0 CLI (`npx @caveman-ai/cli`) adds a local proxy in front of the agent's API traffic and was not installed in this managed session.
