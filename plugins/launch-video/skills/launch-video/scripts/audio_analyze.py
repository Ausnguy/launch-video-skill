"""Decode a music track cleanly and measure what the edit needs: tempo, beat grid, bar downbeats, key, loudness map.

Usage:  python audio_analyze.py <track.(mp3|wav|m4a)> <outdir>
Writes: <outdir>/bed_float.wav  (48 kHz float, -3 dB headroom, soxr resampler: never clips, unlike a 16-bit decode)
        <outdir>/music.json     (bpm, beat_s, bar_s, first_downbeat_s, downbeats[], key, source_overs, rms_map)

Why: social-media rips are lossy and often decode above full scale. A 16-bit decode clips them (audible crunch,
"8-bit" sound). Decoding to float with headroom fixes that. The beat grid drives every cut and every SFX time.
Check the result by ear once: tempo is estimated, and half/double-time errors are possible (see 'alt_bpm').
"""
import json, subprocess, sys, pathlib
import numpy as np, soundfile as sf

src, out = sys.argv[1], pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
SR = 48000
probe = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-f", "f32le", "-ac", "1", "-"], capture_output=True).stdout
raw = np.frombuffer(probe, np.float32)
overs = float((np.abs(raw) > 1.0).mean())
bed = out / "bed_float.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", "volume=-3dB,aresample=48000:resampler=soxr:precision=28",
                "-c:a", "pcm_f32le", str(bed)], check=True)
x, sr = sf.read(bed, always_2d=True); m = x.mean(1)

# onset strength: positive spectral flux on 1024/256 frames
N, H = 1024, 256
win = np.hanning(N)
frames = np.lib.stride_tricks.sliding_window_view(m, N)[::H] * win
S = np.abs(np.fft.rfft(frames, axis=1))
S = np.log1p(S)
flux = np.maximum(S[1:] - S[:-1], 0).sum(1); flux = np.concatenate([[0], flux])
flux = (flux - flux.mean()) / (flux.std() + 1e-9)
fps = sr / H

# tempo: autocorrelation of the onset envelope, 70-180 BPM, with a mild preference for 90-140
ac = np.correlate(flux, flux, "full")[len(flux) - 1:]
lags = np.arange(len(ac)); bpm_of = 60 * fps / np.maximum(lags, 1)
ok = (bpm_of >= 70) & (bpm_of <= 180)
weight = np.exp(-0.5 * ((bpm_of - 118) / 40) ** 2)
lag = int(np.argmax(np.where(ok, ac * weight, -np.inf)))
# refine the lag with a parabolic fit
if 1 <= lag < len(ac) - 1:
    a, b, c = ac[lag - 1], ac[lag], ac[lag + 1]; lag = lag + 0.5 * (a - c) / (a - 2 * b + c + 1e-12)
bpm = 60 * fps / lag; beat = 60 / bpm

# beat phase: the offset whose comb of beats collects the most onset energy
t = np.arange(len(flux)) / fps
phases = np.linspace(0, beat, 200, endpoint=False)
score = [np.interp(np.arange(ph, t[-1], beat), t, flux).sum() for ph in phases]
beat0 = float(phases[int(np.argmax(score))])
# downbeat: of the 4 beat positions in a bar, the one with the most low-end (kick) energy
fr = np.fft.rfftfreq(N, 1 / sr); low = S[:, (fr > 30) & (fr < 150)].sum(1)
bars = []
for k in range(4):
    times = np.arange(beat0 + k * beat, t[-1], 4 * beat)
    bars.append(np.interp(times, t, low).mean())
first_db = beat0 + int(np.argmax(bars)) * beat
downbeats = [round(float(v), 4) for v in np.arange(first_db, len(m) / sr, 4 * beat)]

# key: chroma (60 Hz - 2 kHz) against Krumhansl profiles
NF = 8192; fk = np.fft.rfftfreq(NF, 1 / sr); sel = (fk > 60) & (fk < 2000)
pc = ((np.round(12 * np.log2(fk[sel] / 440)) + 9) % 12).astype(int); C = np.zeros(12)
for i in range(0, len(m) - NF, NF // 2):
    np.add.at(C, pc, np.abs(np.fft.rfft(m[i:i + NF] * np.hanning(NF)))[sel] ** 2)
names = "C C# D D# E F F# G G# A A# B".split()
maj = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
mnr = np.array([6.33, 2.68, 3.52, 5.38, 2.6, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
cands = [(np.corrcoef(C, np.roll(maj, k))[0, 1], names[k] + " major") for k in range(12)] + \
        [(np.corrcoef(C, np.roll(mnr, k))[0, 1], names[k] + " minor") for k in range(12)]
cands.sort(reverse=True)

q = int(0.25 * sr)
rms = [round(float(20 * np.log10(np.sqrt((m[i:i + q] ** 2).mean()) + 1e-9)), 1) for i in range(0, len(m), q)]
info = {"source": src, "duration_s": round(len(m) / sr, 3), "source_overs_fraction": round(overs, 5),
        "bpm": round(bpm, 2), "alt_bpm": [round(bpm / 2, 2), round(bpm * 2, 2)], "beat_s": round(beat, 5), "bar_s": round(4 * beat, 5),
        "first_beat_s": round(beat0, 4), "first_downbeat_s": round(first_db, 4), "downbeats": downbeats,
        "key": cands[0][1], "key_runner_up": cands[1][1], "key_confidence": round(float(cands[0][0]), 2),
        "rms_db_per_0.25s": rms}
(out / "music.json").write_text(json.dumps(info, indent=1))
print(json.dumps({k: v for k, v in info.items() if k not in ("downbeats", "rms_db_per_0.25s")}))
print("downbeats:", downbeats[:12], "...")
