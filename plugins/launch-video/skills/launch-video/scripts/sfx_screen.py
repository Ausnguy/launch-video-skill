"""Measure every candidate sound effect in a folder and reject the ones that will sound cheap.

Usage:  python sfx_screen.py <folder> [--sheet out.png]
Prints one line per file and writes <folder>/screen.csv. With --sheet, also a spectrogram contact sheet
(one row per file, in the CSV order) so an agent can look at the sounds without hearing them.

Rejects (verdict column):
  CLIPPED  > 0.05% of samples at |x| >= 0.98: crunchy, the main "8-bit" tell
  DULL     < -30 dB of the energy above 6 kHz for airy sounds (whoosh/swish/air/shimmer/riser in the name)
  NOISY    quietest 50 ms above -55 dBFS: hiss under everything
  PULSING  more than 2 envelope peaks in a one-shot (whoosh, hit, tick, thump): stuttery, not one clean gesture
  LOSSY    source is mp3/ogg/aac: fine to audition, re-download the WAV before using it
Nothing here replaces listening. It removes the obvious failures before a human or the final mix hears them.
"""
import csv, pathlib, subprocess, sys, tempfile
import numpy as np, soundfile as sf
from scipy.signal import find_peaks

folder = pathlib.Path(sys.argv[1]); sheet = sys.argv[sys.argv.index("--sheet") + 1] if "--sheet" in sys.argv else None
AIRY = ("whoosh", "swish", "swoosh", "air", "shimmer", "riser", "sweep", "whip")
ONESHOT = ("whoosh", "swish", "swoosh", "whip", "hit", "tick", "click", "tap", "thump", "boom", "impact")
rows, tmp = [], pathlib.Path(tempfile.mkdtemp())
for p in sorted(folder.iterdir()):
    if p.suffix.lower() not in (".wav", ".mp3", ".ogg", ".flac", ".aif", ".aiff", ".m4a"):
        continue
    w = tmp / (p.stem + ".wav")
    # decode at the file's own rate and channels (a mono fold-down sums channels and fakes clipping)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(p), "-c:a", "pcm_f32le", str(w)], check=True)
    xs, sr = sf.read(w, always_2d=True)
    if len(xs) < 480:
        continue
    pk = float(np.abs(xs).max()); clip = float((np.abs(xs) >= 0.98).any(axis=1).mean()); x = xs.mean(1)
    sp = np.abs(np.fft.rfft(x)) ** 2; fr = np.fft.rfftfreq(len(x), 1 / sr)
    hi = 10 * np.log10(sp[fr > 6000].sum() / (sp.sum() + 1e-20) + 1e-12); cen = float((sp * fr).sum() / (sp.sum() + 1e-20))
    w50 = int(0.05 * sr); rms = np.sqrt(np.convolve(x ** 2, np.ones(w50) / w50, "valid") + 1e-20)
    floor = float(20 * np.log10(rms.min()))
    w10 = int(0.01 * sr); env = np.sqrt(np.convolve(x ** 2, np.ones(w10) / w10, "same") + 1e-20); env /= env.max()
    peaks = len(find_peaks(np.concatenate([[0], env, [0]]), prominence=0.2, distance=int(0.06 * sr))[0])
    name = p.stem.lower(); why = []
    if clip > 0.0005: why.append("CLIPPED")
    if any(k in name for k in AIRY) and hi < -30: why.append("DULL")
    if floor > -55 and len(x) / sr > 0.3: why.append("NOISY")
    if any(k in name for k in ONESHOT) and peaks > 2: why.append("PULSING")
    if p.suffix.lower() in (".mp3", ".ogg", ".m4a"): why.append("LOSSY")
    rows.append(dict(file=p.name, dur=round(len(x) / sr, 2), peak=round(pk, 2), clip_pct=round(100 * clip, 3), hi6k_db=round(hi, 1),
                     centroid_hz=round(cen), floor_db=round(floor, 1), env_peaks=peaks, peak_t=round(float(np.argmax(env)) / sr, 3),
                     verdict=" ".join(why) or "OK"))
with open(folder / "screen.csv", "w", newline="") as f:
    wr = csv.DictWriter(f, fieldnames=list(rows[0].keys())); wr.writeheader(); wr.writerows(rows)
for r in rows:
    print(f"{r['verdict']:16s} {r['file'][:44]:44s} {r['dur']:5.2f}s pk{r['peak']:.2f} clip{r['clip_pct']:.3f}% hi{r['hi6k_db']:6.1f} cen{r['centroid_hz']:6d} floor{r['floor_db']:6.1f} peaks{r['env_peaks']} @{r['peak_t']}s")
if sheet and rows:
    pics = []
    for r in rows:
        png = tmp / (pathlib.Path(r["file"]).stem + ".png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp / (pathlib.Path(r["file"]).stem + ".wav")),
                        "-lavfi", "showspectrumpic=s=480x90:legend=0:scale=log:fscale=log", str(png)], check=True)
        pics.append(str(png))
    args = sum([["-i", q] for q in pics], [])
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", f"vstack=inputs={len(pics)}" if len(pics) > 1 else "null", sheet], check=True)
    print("sheet:", sheet, "(rows in the order above)")
