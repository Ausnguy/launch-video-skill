"""Generate sound-effect takes with the ElevenLabs Sound Effects API, as uncompressed 48 kHz WAV.

Usage:  ELEVENLABS_API_KEY=... python elevenlabs_sfx.py prompts.json <outdir> [--takes 4] [--model eleven_text_to_sound_v3]
prompts.json: {"air_swish": {"text": "...", "duration": 1.5, "influence": 0.6}, ...}

Rules learned the hard way:
- The key comes from the environment only. Never write it into a file, a log, or the repo.
- Ask for pcm_48000 (WAV). mp3 takes were hard-clipped and muddy.
- Use the newest model (v3 as of Nov 2026; v2 is deprecated and clipped high-frequency sounds more).
- Describe source, gesture, mic and context in sound-design words, not mood adjectives:
  "close-mic'd single air swish, fast attack, 400 ms, dry, one-shot, UI sound design" beats "soft elegant airy whoosh".
- Minimum duration is 0.5 s. Ask for 1.5-2 s and trim; very short requests come out thin.
- Generate several takes, then run sfx_screen.py and keep the best one or two. Prefer a real library recording for
  clicks, ticks, taps, haptics and pings; use generation for textures (swishes, risers, swells, ambiences).
"""
import json, os, sys, pathlib, urllib.request, urllib.error, wave

key = os.environ.get("ELEVENLABS_API_KEY")
if not key:
    sys.exit("Set ELEVENLABS_API_KEY in the environment (do not put it in a file).")
prompts = json.loads(pathlib.Path(sys.argv[1]).read_text()); out = pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
takes = int(sys.argv[sys.argv.index("--takes") + 1]) if "--takes" in sys.argv else 4
model = sys.argv[sys.argv.index("--model") + 1] if "--model" in sys.argv else "eleven_text_to_sound_v3"

def generate(text, dur, influence):
    body = {"text": text, "duration_seconds": max(0.5, min(30, dur)), "prompt_influence": influence, "model_id": model}
    req = urllib.request.Request("https://api.elevenlabs.io/v1/sound-generation?output_format=pcm_48000", data=json.dumps(body).encode(),
                                 headers={"xi-api-key": key, "Content-Type": "application/json"})
    return urllib.request.urlopen(req, timeout=180).read()

for name, p in prompts.items():
    for v in range(1, takes + 1):
        path = out / f"{name}_{v}.wav"
        if path.exists():
            continue
        try:
            pcm = generate(p["text"], p.get("duration", 1.5), p.get("influence", 0.6))
        except urllib.error.HTTPError as e:
            sys.exit(f"{name} take {v}: HTTP {e.code} {e.read()[:300]!r}")
        with wave.open(str(path), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000); w.writeframes(pcm)
        print("wrote", path.name, len(pcm) // 96000, "s")
