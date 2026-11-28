#!/usr/bin/env python3
"""Voiceover for a whiteboard video project.

Usage:
  make_audio.py <project>                     build narration.wav + timeline.json from script.json and voice.json
  make_audio.py <project> --list-voices       list usable voices (macOS premium/enhanced voices, ElevenLabs voices if a key is set)
  make_audio.py <project> --samples "text" --voices "say:Samantha:185" "say:Ava (Premium):180" "elevenlabs:<voice_id>"
                                              render the same sentence with several voices into <project>/voice-samples/
                                              (--instructions "Warm, clear explainer tone." applies to openai voices)

voice.json examples:
  {"engine": "edge", "voice": "en-US-AvaNeural"}            # free, any OS (pip install edge-tts); optional "rate": "+5%"
  {"engine": "kokoro", "voice": "am_adam", "speed": 1.0}     # free, local Kokoro-82M (pip install kokoro-onnx soundfile)
  {"engine": "say", "voice": "Ava (Premium)", "rate": 185}
  {"engine": "elevenlabs", "voice_id": "<id>", "model": "eleven_multilingual_v2"}
  {"engine": "openai", "voice": "coral", "model": "gpt-4o-mini-tts", "instructions": "Warm, clear explainer tone."}
  {"engine": "files"}   # your own recordings: audio/<sceneId>_<lineIndex>.wav|mp3|m4a|aiff

API keys are read from the environment or from <project>/.env (ELEVENLABS_API_KEY, OPENAI_API_KEY).
Keys are never written anywhere else and never printed.
"""
import argparse, array, difflib, json, os, re, ssl, subprocess, sys, urllib.request, urllib.error, wave

SR = 48000


def load_env(project):
    env = dict(os.environ)
    p = os.path.join(project, ".env")
    if os.path.exists(p):
        for line in open(p):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                env.setdefault(k.strip(), v.strip().strip('"').strip("'"))
    return env


def http_post(url, headers, body, ctx=None):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=120, context=ctx) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        msg = e.read().decode(errors="replace")[:400]
        sys.exit(f"TTS request failed ({e.code}): {msg}")
    except urllib.error.URLError as e:
        # python.org builds on macOS ship without CA certificates: retry with the system bundle
        if ctx is None and "CERTIFICATE_VERIFY_FAILED" in str(e) and os.path.exists("/etc/ssl/cert.pem"):
            return http_post(url, headers, body, ssl.create_default_context(cafile="/etc/ssl/cert.pem"))
        raise


_KOKORO = None  # loaded once per run


def synth(spec, text, out_base, env):
    """Write one spoken line to out_base.<ext>; return the file path."""
    eng = spec.get("engine", "say")
    if eng == "say":
        path = out_base + ".aiff"
        cmd = ["say", "-v", spec.get("voice", "Samantha"), "-r", str(spec.get("rate", 185)), "-o", path, text]
        subprocess.run(cmd, check=True)
        return path
    if eng == "edge":
        # Free Microsoft neural voices via the edge-tts CLI (pip install edge-tts); works on any OS.
        path = out_base + ".mp3"
        cmd = ["edge-tts", "--voice", spec.get("voice", "en-US-AvaNeural"), "--text", text, "--write-media", path]
        if spec.get("rate"):
            cmd.append(f"--rate={spec['rate']}")  # e.g. "+5%" or "-10%"
        proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
        if proxy:  # edge-tts ignores HTTPS_PROXY on its own
            cmd += ["--proxy", proxy]
        try:
            subprocess.run(cmd, check=True)
        except FileNotFoundError:
            sys.exit("edge-tts not found: pip install edge-tts")
        return path
    if eng == "kokoro":
        # Local Kokoro-82M (Apache-2.0) via kokoro-onnx; voices like am_adam, am_michael, af_heart.
        # Model files: KOKORO_MODEL / KOKORO_VOICES, else the cache `npx hyperframes tts` fills.
        try:
            from kokoro_onnx import Kokoro
            import soundfile
        except ImportError:
            sys.exit("kokoro engine needs: pip install kokoro-onnx soundfile")
        cache = os.path.expanduser("~/.cache/hyperframes/tts")
        model = os.environ.get("KOKORO_MODEL", os.path.join(cache, "models", "kokoro-v1.0.onnx"))
        voices = os.environ.get("KOKORO_VOICES", os.path.join(cache, "voices", "voices-v1.0.bin"))
        if not (os.path.exists(model) and os.path.exists(voices)):
            sys.exit(f"Kokoro model files not found ({model}, {voices}); run `npx hyperframes tts \"hi\"` once or set KOKORO_MODEL/KOKORO_VOICES")
        global _KOKORO
        if _KOKORO is None:
            _KOKORO = Kokoro(model, voices)
        samples, rate = _KOKORO.create(text, voice=spec.get("voice", "am_adam"), speed=float(spec.get("speed", 1.0)), lang="en-us")
        path = out_base + ".wav"
        soundfile.write(path, samples, rate)
        return path
    if eng == "elevenlabs":
        key = env.get("ELEVENLABS_API_KEY") or sys.exit("ELEVENLABS_API_KEY missing (put it in <project>/.env)")
        vid = spec.get("voice_id") or sys.exit("voice.json needs voice_id for ElevenLabs")
        body = {"text": text, "model_id": spec.get("model", "eleven_multilingual_v2")}
        if "voice_settings" in spec:
            body["voice_settings"] = spec["voice_settings"]
        data = http_post(f"https://api.elevenlabs.io/v1/text-to-speech/{vid}?output_format=mp3_44100_128",
                         {"xi-api-key": key, "Content-Type": "application/json", "Accept": "audio/mpeg"}, body)
        path = out_base + ".mp3"
        open(path, "wb").write(data)
        return path
    if eng == "openai":
        key = env.get("OPENAI_API_KEY") or sys.exit("OPENAI_API_KEY missing (put it in <project>/.env)")
        body = {"model": spec.get("model", "gpt-4o-mini-tts"), "voice": spec.get("voice", "coral"),
                "input": text, "response_format": "wav"}
        if spec.get("instructions"):
            body["instructions"] = spec["instructions"]
        data = http_post("https://api.openai.com/v1/audio/speech",
                         {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}, body)
        path = out_base + ".wav"
        open(path, "wb").write(data)
        return path
    sys.exit(f"unknown engine {eng}")


EXT = {"say": ".aiff", "edge": ".mp3", "kokoro": ".wav", "elevenlabs": ".mp3", "openai": ".wav"}
SYNTH_KEYS = ("engine", "voice", "voice_id", "model", "rate", "instructions", "voice_settings")


def cached_synth(spec, text, out_base, env):
    """Reuse the previous clip when the spoken text and voice settings are unchanged (saves paid API calls)."""
    key = json.dumps({"text": text, **{k: spec[k] for k in SYNTH_KEYS if k in spec}}, sort_keys=True, ensure_ascii=False)
    path, kfile = out_base + EXT.get(spec.get("engine", "say"), ".wav"), out_base + ".key"
    if os.path.exists(path) and os.path.exists(kfile) and open(kfile).read() == key:
        return path
    path = synth(spec, text, out_base, env)
    open(kfile, "w").write(key)
    return path


def to_raw(src, raw, trim=False, tempo=1.0):
    """Convert a clip to mono 48 kHz raw PCM; optionally trim edge silence and change speed (pitch kept)."""
    af = []
    if trim:
        edge = "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05"
        af += [edge, "areverse", edge, "areverse"]
    if abs(tempo - 1.0) > 1e-3:
        af.append(f"atempo={tempo}")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", src] + (["-af", ",".join(af)] if af else []) + ["-ar", str(SR), "-ac", "1", "-f", "s16le", raw]
    subprocess.run(cmd, check=True)
    return os.path.getsize(raw) / 2 / SR


def find_recording(audio_dir, sid, li):
    for ext in ("wav", "mp3", "m4a", "aiff", "aif"):
        p = os.path.join(audio_dir, f"{sid}_{li}.{ext}")
        if os.path.exists(p):
            return p
    sys.exit(f"missing recording {sid}_{li}.(wav|mp3|m4a|aiff) in {audio_dir}")


def _norm(w):
    return re.sub(r"[^0-9a-z]+", "", w.lower())


def spread_words(tokens, start, end):
    """Times for tokens spread over start..end by length (punctuation adds a pause)."""
    weight = [max(1, len(_norm(w))) + (2 if w[-1:] in ",.;:!?" else 0) for w in tokens]
    total, t, out = sum(weight) or 1, start, []
    for w, k in zip(tokens, weight):
        d = (end - start) * k / total
        out.append((t, t + d))
        t += d
    return out


def align_words(text, heard, start, end):
    """Give every caption token of `text` a time. Whisper's words (`heard`, absolute seconds) anchor the
    tokens they match; tokens Whisper hears differently ($200 vs "two hundred") are spread between anchors."""
    toks = text.split()
    a, b = [_norm(w) for w in toks], [_norm(h["w"]) for h in heard]
    times = [None] * len(toks)
    for m in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(m.size):
            if a[m.a + k]:
                times[m.a + k] = (heard[m.b + k]["start"], heard[m.b + k]["end"])
    i = 0
    while i < len(toks):
        if times[i]:
            i += 1
            continue
        j = i
        while j < len(toks) and not times[j]:
            j += 1
        g0 = times[i - 1][1] if i else start
        g1 = max(g0, times[j][0] if j < len(toks) else end)
        times[i:j] = spread_words(toks[i:j], g0, g1)
        i = j
    out, prev = [], start
    for w, (s, e) in zip(toks, times):
        s = max(s, prev)
        out.append({"w": w, "start": round(s, 3), "end": round(min(max(e, s + .05), end + .3), 3)})
        prev = s
    return out


def add_word_times(lines, cfg):
    """Word timings for word-by-word subtitles. Each line's clip is transcribed on its own with Whisper
    (cached next to the clip); without Whisper the words are spread by length."""
    try:
        import whisper
    except ImportError:
        whisper = None
        print("note: openai-whisper not installed, subtitle words are spread by length (pip install openai-whisper)")
    model = None
    for line, raw in lines:
        key = json.dumps({"text": line["text"], "size": os.path.getsize(raw)})
        cache, kfile = raw[:-4] + ".words.json", raw[:-4] + ".words.key"
        heard = None
        if os.path.exists(cache) and os.path.exists(kfile) and open(kfile).read() == key:
            heard = json.load(open(cache))
        elif whisper:
            if model is None:
                model = whisper.load_model(cfg.get("wordModel", "base.en"))
            wav = raw[:-4] + ".16k.wav"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", raw,
                            "-ar", "16000", wav], check=True)
            r = model.transcribe(wav, word_timestamps=True, language="en", fp16=False, condition_on_previous_text=False)
            heard = [{"w": w["word"].strip(), "start": w["start"], "end": w["end"]} for seg in r["segments"] for w in seg.get("words", [])]
            json.dump(heard, open(cache, "w"))
            open(kfile, "w").write(key)
        shifted = [{"w": h["w"], "start": line["start"] + h["start"], "end": line["start"] + h["end"]} for h in heard or []]
        line["words"] = align_words(line["text"], shifted, line["start"], line["end"])


def build(project):
    cfg = json.load(open(os.path.join(project, "config.json"))) if os.path.exists(os.path.join(project, "config.json")) else {}
    spec = json.load(open(os.path.join(project, "voice.json")))
    script = json.load(open(os.path.join(project, "script.json")))
    env = load_env(project)
    fps = cfg.get("fps", 30)
    lead, gap, tail, hold = cfg.get("lead", .35), cfg.get("gap", .22), cfg.get("tail", .55), cfg.get("endHold", .8)
    audio = os.path.join(project, "audio")
    os.makedirs(audio, exist_ok=True)
    t, clips, scenes, spoken = 0.0, [], [], []
    for si, sc in enumerate(script):
        s0, lines = t, []
        t += lead
        for li, ln in enumerate(sc["lines"]):
            base = os.path.join(audio, f"{sc['id']}_{li}")
            src = find_recording(audio, sc["id"], li) if spec.get("engine") == "files" else cached_synth(spec, ln.get("say", ln["t"]), base + ".tts", env)
            d = to_raw(src, base + ".raw", spec.get("trim", spec.get("engine") in ("openai", "elevenlabs", "edge", "kokoro")), spec.get("tempo", 1.0))
            lines.append({"text": ln["t"], "start": round(t, 3), "end": round(t + d, 3)})
            spoken.append((lines[-1], base + ".raw"))
            clips.append((t, base + ".raw"))
            t += d + (gap if li < len(sc["lines"]) - 1 else 0)
        t += tail + (hold if si == len(script) - 1 else 0)
        t = round(t * fps) / fps
        scenes.append({"id": sc["id"], "start": round(s0, 3), "end": round(t, 3), "lines": lines})
    buf = array.array("h", [0]) * (int(t * SR) + SR)
    for start, raw in clips:
        a = array.array("h"); a.frombytes(open(raw, "rb").read())
        o = int(start * SR)
        buf[o:o + len(a)] = a
    buf = buf[:int(t * SR)]
    w = wave.open(os.path.join(project, "narration.wav"), "wb")
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(buf.tobytes()); w.close()
    if cfg.get("captionMode") == "words":
        add_word_times(spoken, cfg)
    json.dump({"total": t, "scenes": scenes}, open(os.path.join(project, "timeline.json"), "w"), indent=1)
    print(f"total {t:.2f}s")
    for s in scenes:
        print(f"  {s['id']:<14} {s['start']:7.2f} -> {s['end']:7.2f}  ({s['end'] - s['start']:.2f}s, {len(s['lines'])} lines)")


def parse_voice(v):
    parts = v.split(":")
    if parts[0] == "kokoro":
        return {"engine": "kokoro", "voice": parts[1], **({"speed": float(parts[2])} if len(parts) > 2 else {})}
    if parts[0] == "edge":
        return {"engine": "edge", "voice": parts[1], **({"rate": parts[2]} if len(parts) > 2 else {})}
    if parts[0] == "say":
        return {"engine": "say", "voice": parts[1], "rate": int(parts[2]) if len(parts) > 2 else 185}
    if parts[0] == "elevenlabs":
        return {"engine": "elevenlabs", "voice_id": parts[1], "model": parts[2] if len(parts) > 2 else "eleven_multilingual_v2"}
    if parts[0] == "openai":
        return {"engine": "openai", "voice": parts[1], "model": parts[2] if len(parts) > 2 else "gpt-4o-mini-tts"}
    sys.exit(f"bad voice spec {v}")


def samples(project, text, voices, instructions=None):
    env = load_env(project)
    out = os.path.join(project, "voice-samples")
    os.makedirs(out, exist_ok=True)
    listing, gap = [], os.path.join(out, "_gap.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono", "-t", "1.2", gap], check=True)
    for i, v in enumerate(voices, 1):
        spec = parse_voice(v)
        if instructions and spec["engine"] == "openai":
            spec["instructions"] = instructions
        name = f"{i:02d}-" + "".join(c for c in v if c.isalnum() or c in "-_")[:40]
        src = synth(spec, text, os.path.join(out, name), env)
        wav = os.path.join(out, name + ".norm.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-ar", str(SR), "-ac", "1", "-af", "loudnorm=I=-16", wav], check=True)
        dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", wav]).decode())
        print(f"{i}. {v}  ({dur:.1f}s)")
        listing += [f"file '{wav}'", f"file '{gap}'"]
    lst = os.path.join(out, "_list.txt")
    open(lst, "w").write("\n".join(listing) + "\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c:a", "aac", "-b:a", "160k",
                    os.path.join(out, "all-samples.m4a")], check=True)
    print("wrote", os.path.join(out, "all-samples.m4a"))


EDGE_EN_VOICES = ("en-US-AvaNeural", "en-US-AndrewNeural", "en-US-EmmaNeural", "en-US-BrianNeural",
                  "en-GB-SoniaNeural", "en-GB-RyanNeural", "en-AU-NatashaNeural")


def list_voices(project):
    env = load_env(project)
    print("Edge neural voices (free, any OS, English; full list: edge-tts --list-voices). Use edge:<name>:")
    for v in EDGE_EN_VOICES:
        print("  ", v)
    if sys.platform == "darwin":
        out = subprocess.check_output(["say", "-v", "?"]).decode()
        good = [l for l in out.splitlines() if any(k in l for k in ("Premium", "Enhanced", "Avanzata", "Samantha", "Daniel"))]
        print("macOS voices (Premium/Enhanced sound best; download more in System Settings > Accessibility > Spoken Content):")
        for l in good:
            print("  ", l.split("#")[0].rstrip())
    if env.get("ELEVENLABS_API_KEY"):
        req = urllib.request.Request("https://api.elevenlabs.io/v1/voices", headers={"xi-api-key": env["ELEVENLABS_API_KEY"]})
        try:
            data = json.load(urllib.request.urlopen(req, timeout=60))
            print("ElevenLabs voices:")
            for v in data.get("voices", [])[:40]:
                lab = v.get("labels") or {}
                print(f"   {v['voice_id']}  {v['name']:<20} {lab.get('accent', '')} {lab.get('gender', '')} {lab.get('description', '')}")
        except urllib.error.HTTPError as e:
            print(f"ElevenLabs voice list failed ({e.code}); check the key has Voices read permission")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("--samples")
    ap.add_argument("--voices", nargs="+")
    ap.add_argument("--instructions", help="tone instruction applied to openai sample voices, as in voice.json")
    ap.add_argument("--list-voices", action="store_true")
    a = ap.parse_args()
    proj = os.path.abspath(a.project)
    if a.list_voices:
        list_voices(proj)
    elif a.samples:
        samples(proj, a.samples, a.voices or ["say:Samantha:185"], a.instructions)
    else:
        build(proj)
