"""Event-based mixer for launch videos: music bed + layered SFX + optional seamless loop, mastered to a loudness target.

Usage:  python mix.py cues.json
Writes: <out>_float.wav (unmastered, float) and <out>.wav (24-bit master), and prints a per-event level report.

cues.json (all times in seconds of the final video):
{
  "out": "mix",                    "duration_s": 22.0,
  "music": "bed_float.wav",        "music_start_s": 0.0,          # where the track's first sample sits in the video
  "music_gain_db": 0,
  "muffle_until_s": 1.909,         # optional: low-passed (480 Hz) until this downbeat, then opens fully (the "drop-in")
  "end_button_s": 18.885,          # optional: video time of the downbeat the song ends on; it rings out with a room tail
  "loop_pad": true,                # optional: freeze that last chord into a pad that crosses the loop seam into frame 0
  "loop_pad_db": -24,
  "sfx_dir": "sfx",
  "target_lufs": -14, "true_peak_db": -1,
  "events": [
    {"file": "whoosh_a.wav", "t": 4.6, "rel": -8, "pan": [-0.6, 0.6], "st": 1, "hp": 90, "wet": 0.08, "align": "peak"},
    {"file": "tick.wav", "t": 9.2, "rel": -12, "tune_hz": 987.77, "hp": 300, "wet": 0},
    {"file": "thump.wav", "t": 17.2, "rel": -4, "duck_db": 3, "cap": 0.55, "sub": true}
  ]
}
Event fields: t = when the sound's loudest moment lands (align "peak"), or its start ("start"), or its end ("end").
rel = dB relative to the music's short-term level at t (floor -24 dBFS when the music is quiet). cap = max linear peak.
st = pitch shift in semitones; tune_hz = retune a tonal sound's main partial to this frequency (keep it in the song's key).
Every sound gets: DC removal, high-pass, -4 dB at 350 Hz (mud), +2 dB at 2 kHz (presence), +1.8 dB shelf at 10 kHz (air),
2 ms / 20 ms fades, equal-power pan automation and a short room reverb (wet). "sub": true skips EQ/reverb and adds
gentle saturation + 300 Hz low-pass so the weight survives phone speakers.
"""
import json, subprocess, sys, pathlib, re
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample, fftconvolve

SR = 48000
cfg = json.loads(pathlib.Path(sys.argv[1]).read_text()); base = pathlib.Path(sys.argv[1]).parent
DUR = float(cfg["duration_s"]); n = int(round(DUR * SR)); rng = np.random.default_rng(7)
P = lambda p: str(base / p)

def load(path):
    x, sr = sf.read(path, always_2d=True)
    if sr != SR: x = resample(x, int(len(x) * SR / sr))
    return x

# ---------- music bed ----------
music = np.zeros((n, 2))
if cfg.get("music"):
    m = load(P(cfg["music"])) * 10 ** (cfg.get("music_gain_db", 0) / 20)
    if m.shape[1] == 1: m = np.repeat(m, 2, 1)
    a = int(cfg.get("music_start_s", 0) * SR); k = min(n - a, len(m)); music[a:a + k] = m[:k]
    music[a:a + 960] *= np.linspace(0, 1, 960)[:, None]
t = np.arange(n) / SR
ramp = lambda t0, t1: np.clip((t - t0) / (t1 - t0), 0, 1)
if cfg.get("muffle_until_s"):
    T = cfg["muffle_until_s"]; mm = 1 - ramp(T - 0.16, T) ** 2
    k = 1 - np.exp(-2 * np.pi * np.exp(np.log(19000) * (1 - mm) + np.log(480) * mm) / SR); stop = int((T + 0.01) * SR)
    for ch in range(2):
        s1 = s2 = 0.0; x = music[:, ch]
        for i in range(stop):
            s1 += k[i] * (x[i] - s1); s2 += k[i] * (s1 - s2); x[i] = s2
    music *= (10 ** (-3 * mm / 20))[:, None]
raw_music = music.copy()
if cfg.get("end_button_s"):
    VB = cfg["end_button_s"]; b0 = int(VB * SR)
    hit = music[b0:b0 + int(0.3 * SR)] * np.linspace(1, 0, int(0.3 * SR))[:, None]
    music *= (1 - ramp(VB + 0.16, VB + 0.34))[:, None]
    L = int(2.2 * SR); ir = rng.standard_normal((L, 2)) * np.exp(-np.arange(L) / SR * 3.2)[:, None]
    ir = sosfilt(butter(2, [120, 6000], "band", fs=SR, output="sos"), ir, axis=0)
    rv = np.stack([fftconvolve(hit[:, c], ir[:, c]) for c in range(2)], 1); rv *= 0.35 * np.abs(hit).max() / (np.abs(rv).max() + 1e-9)
    e = min(n, b0 + len(rv)); music[b0:e] += rv[:e - b0]

# ---------- SFX ----------
def biquad(kind, f0, g=0, q=0.8):
    A = 10 ** (g / 40); w = 2 * np.pi * f0 / SR; al = np.sin(w) / (2 * q); cw = np.cos(w)
    if kind == "peak": b = [1 + al * A, -2 * cw, 1 - al * A]; a = [1 + al / A, -2 * cw, 1 - al / A]
    else:
        sA = 2 * np.sqrt(A) * al
        b = [A * ((A + 1) + (A - 1) * cw + sA), -2 * A * ((A - 1) + (A + 1) * cw), A * ((A + 1) + (A - 1) * cw - sA)]
        a = [(A + 1) - (A - 1) * cw + sA, 2 * ((A - 1) - (A + 1) * cw), (A + 1) - (A - 1) * cw - sA]
    return np.array([[*(np.array(b) / a[0]), 1, a[1] / a[0], a[2] / a[0]]])
def pitch(x, st): return x if not st else resample(x, int(len(x) / 2 ** (st / 12)))
def f0(x):
    w = min(len(x), int(0.2 * SR)); sp = np.abs(np.fft.rfft(x[:w] * np.hanning(w))); fr = np.fft.rfftfreq(w, 1 / SR); sel = fr > 150
    return fr[sel][np.argmax(sp[sel])]
L = int(0.45 * SR); IR = rng.standard_normal((L, 2)) * np.exp(-np.arange(L) / SR * 9)[:, None]
IR = sosfilt(butter(2, [300, 9000], "band", fs=SR, output="sos"), IR, axis=0); IR /= np.abs(IR).sum(0) ** 0.5 * 6
IR = np.concatenate([np.zeros((int(0.01 * SR), 2)), IR])
def short_rms(x, w=0.05):
    k = int(w * SR); return np.sqrt(np.convolve(x ** 2, np.ones(k) / k, "same"))
def music_ref(tt):
    a, b = int(max(0, tt - 0.2) * SR), int(min(DUR, tt + 0.2) * SR)
    seg = music[a:b]; return max(20 * np.log10(np.sqrt((seg ** 2).mean()) + 1e-9), -24) if len(seg) else -24

bus = np.zeros((n, 2)); duck = np.ones(n); report = []
for ev in cfg.get("events", []):
    x = load(P(str(pathlib.Path(cfg.get("sfx_dir", ".")) / ev["file"]))).mean(1)
    if ev.get("tune_hz"):
        st = 12 * np.log2(ev["tune_hz"] / f0(x)); x = pitch(x, st - 12 * np.round(st / 12) if abs(st) > 6 else st)
    x = pitch(x, ev.get("st", 0)); x = x - x.mean()
    if ev.get("sub"):
        x = sosfilt(butter(2, 300, "low", fs=SR, output="sos"), np.tanh(2.2 * x) / np.tanh(2.2))
    else:
        x = sosfilt(butter(2, ev.get("hp", 90), "high", fs=SR, output="sos"), x)
        for q in (biquad("peak", 350, -4), biquad("peak", 2000, 2, 0.7), biquad("shelf", 10000, 1.8)): x = sosfilt(q, x)
    fi, fo = int(0.002 * SR), int(0.02 * SR); x[:fi] *= np.linspace(0, 1, fi); x[-fo:] *= np.linspace(1, 0, fo)
    align = ev.get("align", "peak"); kpk = int(np.argmax(short_rms(x, 0.01))) if align == "peak" else (len(x) if align == "end" else 0)
    pan = ev.get("pan", [0, 0]); th = (np.linspace(pan[0], pan[1], len(x)) + 1) * np.pi / 4
    y = np.stack([x * np.cos(th), x * np.sin(th)], 1) * np.sqrt(2)
    wet = 0 if ev.get("sub") else ev.get("wet", 0.08)
    if wet: y = y + wet * np.stack([fftconvolve(y[:, c], IR[:, c])[:len(y)] for c in range(2)], 1)
    ref = music_ref(ev["t"]); g = 10 ** ((ref + ev.get("rel", -10)) / 20) / (short_rms(y.mean(1)).max() + 1e-12)
    y *= g; capk = min(1, ev.get("cap", 0.42) / (np.abs(y).max() + 1e-12)); y *= capk
    s0 = int(ev["t"] * SR) - kpk
    if s0 < 0: y = y[-s0:]; s0 = 0
    if ev.get("end") is not None:
        y = y[:max(0, int(ev["end"] * SR) - s0)]; z = min(len(y), int(0.03 * SR)); y[len(y) - z:] *= np.linspace(1, 0, z)[:, None]
    e = min(n, s0 + len(y)); bus[s0:e] += y[:e - s0]
    if ev.get("duck_db"):
        a0 = ev["t"] - 0.005; shape = np.clip(np.minimum((t - a0) / 0.005, (ev["t"] + 0.21 - t) / 0.15), 0, 1)
        duck *= 1 - (1 - 10 ** (-ev["duck_db"] / 20)) * shape
    rd = 20 * np.log10(short_rms(y.mean(1)).max() + 1e-12)
    report.append(f"{ev['file'][:34]:34s} t={ev['t']:7.3f}  music {ref:6.1f} dB  sfx {rd:6.1f} dB  ({rd - ref:+.1f}){'  capped' if capk < 0.99 else ''}")

# ---------- loop pad: the song's last chord, frozen, across the seam ----------
pad = np.zeros((n, 2))
if cfg.get("loop_pad") and cfg.get("end_button_s"):
    VB = cfg["end_button_s"]; seg = raw_music[int((VB + 0.15) * SR):int((VB + 0.65) * SR)]
    NF, HOP = 8192, 2048; win = np.hanning(NF); a0 = VB + 0.12; tail = DUR - a0; head = 1.3
    def freeze(ch, secs, seed):
        M = np.median([np.abs(np.fft.rfft(seg[k:k + NF, ch] * win)) for k in range(0, len(seg) - NF, 512)], 0)
        M = (M / M.max()) ** 1.6; f = np.fft.rfftfreq(NF, 1 / SR); M[f < 70] = 0; M[f > 5000] *= np.exp(-(f[f > 5000] - 5000) / 1500)
        r = np.random.default_rng(seed); N = int(secs * SR) + NF; y = np.zeros(N)
        for k in range(0, N - NF, HOP): y[k:k + NF] += np.fft.irfft(M * np.exp(2j * np.pi * r.random(len(M))), NF) * win
        return y[NF // 2:NF // 2 + int(secs * SR)]
    Pd = np.stack([freeze(0, tail + head, 11), freeze(1, tail + head, 12)], 1)
    Pd *= 10 ** (cfg.get("loop_pad_db", -24) / 20) / np.sqrt((Pd ** 2).mean()); Pd[:int(0.6 * SR)] *= (np.linspace(0, 1, int(0.6 * SR)) ** 2)[:, None]
    endp, startp = Pd[:int(tail * SR)], Pd[int(tail * SR):].copy()
    startp *= (np.clip(1 - np.arange(len(startp)) / SR / 1.3, 0, 1) ** 1.5)[:, None]
    pad[n - len(endp):] = endp[:len(endp)]; pad[:len(startp)] += startp

mix = music * duck[:, None] + bus + pad
out = cfg.get("out", "mix"); fl = P(out + "_float.wav"); sf.write(fl, mix, SR, subtype="FLOAT")

# ---------- master: loudness target without exceeding the true-peak ceiling ----------
def measure(path):
    txt = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "loudnorm=print_format=summary", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.search(r"Input Integrated:\s+(-?[\d.]+)", txt).group(1)), float(re.search(r"Input True Peak:\s+([+-]?[\d.]+)", txt).group(1))
I, TP = measure(fl)
gain = min(cfg.get("target_lufs", -14) - I, cfg.get("true_peak_db", -1) - TP)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", fl, "-af", f"volume={gain:.2f}dB", "-c:a", "pcm_s24le", P(out + ".wav")], check=True)
I2, TP2 = measure(P(out + ".wav")); final, _ = sf.read(P(out + ".wav"))
print("\n".join(report))
print(f"master: {I2:.1f} LUFS, {TP2:.1f} dBTP (gain {gain:+.1f} dB), clipped samples {(np.abs(final) > 0.999).mean():.5f}, "
      f"loop seam jump {np.abs(final[-1] - final[0]).max():.4f} (99th-percentile sample step {np.percentile(np.abs(np.diff(final, axis=0)), 99):.4f}; below it = seamless)")
if I2 < cfg.get("target_lufs", -14) - 1.5:
    print("note: a hot SFX peak is limiting loudness; lower its 'cap' rather than adding a limiter.")
