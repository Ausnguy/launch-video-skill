"""Automated picture checks for a rendered film. Prints short verdicts so an agent can act without reading frames.

Usage (src = a folder of PNG frames, or a video file):
  python video_qa.py motion <src> [--fps 60] [--from N --to M]   stalls (camera dead-stops) and one-frame flickers
  python video_qa.py sharp  <src> --frames 120,480,900 [--crop x0,y0,x1,y1] [--against other_src]
  python video_qa.py seam   <src>                                 last frame vs first frame, for seamless loops
  python video_qa.py sheet  <src> --frames 0,60,120,... --out sheet.png [--cols 3] [--width 1080]

What the numbers mean (mean absolute difference per pixel, 0-255, on a 270 px grey thumbnail):
- normal camera drift: 0.1-3 per frame. A cut: 10-120. Black/hold: < 0.05.
- STALL: >= 0.4 s where motion falls under 0.05 while the frames around it move. Viewers feel it as lag. Keep a slow
  drift going through every hold (a 2-3 % push or orbit), unless the stillness is a deliberate end card.
- FLICKER: the picture jumps (> 6) and returns to where it was within 1-3 frames: a glint, flash or texture pop. A cut
  that changes the shot is listed under "cuts", not here.
- sharp: variance of the Laplacian on the crop. Compare versions of the same frame; a drop of more than ~30 % on the
  product UI means depth of field or motion blur is eating the screen text.
- seam: should be no larger than an ordinary frame-to-frame change (the "median step" it prints).
"""
import sys, pathlib, subprocess, tempfile
import numpy as np
from PIL import Image

def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default

def frames_of(src):
    p = pathlib.Path(src)
    if p.is_dir():
        return sorted(q for q in p.iterdir() if q.suffix.lower() == ".png")   # sorted by name; zero-padding varies, so glob
    tmp = pathlib.Path(tempfile.mkdtemp())
    subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-vf", "scale=270:-1", str(tmp / "f%05d.png")], check=True)
    return sorted(tmp.glob("*.png"))

def grey(path, size=270):
    im = Image.open(path).convert("L"); return np.asarray(im.resize((size, size * im.height // im.width)), dtype=np.float32)

cmd, src = sys.argv[1], sys.argv[2]
fs = frames_of(src)
if cmd == "motion":
    fps = float(arg("--fps", 60)); a = int(arg("--from", 0)); b = int(arg("--to", len(fs) - 1))
    prev, d = None, []
    for f in fs[a:b + 1]:
        g = grey(f); d.append(0.0 if prev is None else float(np.abs(g - prev).mean())); prev = g
    d = np.array(d); issues = []
    still = d < 0.05; i = 1
    while i < len(d):
        if still[i]:
            j = i
            while j < len(d) and still[j]: j += 1
            if (j - i) / fps >= 0.4 and i > 1 and j < len(d) - 1:
                issues.append(f"STALL   frames {a + i}-{a + j - 1} ({(j - i) / fps:.2f} s) with motion before and after")
            i = j
        else:
            i += 1
    # a flash/glint/flicker leaves and comes back within 1-3 frames; a cut changes the shot for good
    k = 1
    while k < len(d) - 1:
        if d[k] > 6:
            before = grey(fs[a + k - 1]); spike = max(d[k:k + 3])
            for span in (1, 2, 3):
                if a + k + span >= len(fs): break
                back = float(np.abs(grey(fs[a + k + span]) - before).mean())
                if back < 0.35 * spike:
                    issues.append(f"FLICKER frames {a + k}-{a + k + span - 1}: jumps {spike:.1f} then returns ({back:.1f} from where it started)")
                    k += span; break
        k += 1
    cuts = [a + i for i in range(1, len(d)) if d[i] > 10]
    run = 0
    for i in range(1, len(d) + 1):
        if i < len(d) and d[i] > 10: run += 1
        else:
            if run >= 4:
                issues.append(f"BURST   frames {a + i - run}-{a + i - 1}: {run} frames of heavy change in a row (flash, shake or glint?). "
                              f"Look at them: video_qa.py sheet {src} --frames {','.join(str(a + j) for j in range(i - run, i))} --out burst.png")
            run = 0
    print(f"frames {a}-{b}: median motion {np.median(d):.2f}, cuts at {cuts[:40]}")
    print("\n".join(issues) if issues else "OK: no stalls or one-frame flickers")
elif cmd == "sharp":
    from scipy.ndimage import laplace
    idx = [int(v) for v in arg("--frames").split(",")]; crop = arg("--crop"); other = arg("--against")
    ofs = frames_of(other) if other else None
    def lv(path):
        im = Image.open(path).convert("L")
        if crop: im = im.crop(tuple(int(v) for v in crop.split(",")))
        return float(laplace(np.asarray(im, dtype=np.float32)).var())
    for i in idx:
        s = lv(fs[i]); line = f"frame {i}: sharpness {s:.0f}"
        if ofs: o = lv(ofs[i]); line += f"  vs {o:.0f} ({100 * (s - o) / o:+.0f} %)"
        print(line)
elif cmd == "seam":
    first, last, second = grey(fs[0]), grey(fs[-1]), grey(fs[1])
    steps = [float(np.abs(grey(fs[i]) - grey(fs[i + 1])).mean()) for i in range(0, min(len(fs) - 1, 240), 8)]
    jump = float(np.abs(last - first).mean()); med = float(np.median(steps))
    print(f"seam jump {jump:.2f} vs median step {med:.2f}: {'OK (seamless)' if jump <= max(med, 0.5) * 1.5 else 'VISIBLE JUMP'}")
elif cmd == "sheet":
    idx = [int(v) for v in arg("--frames").split(",")]; cols = int(arg("--cols", 3)); width = int(arg("--width", 1080))
    ims = [Image.open(fs[i]).convert("RGB") for i in idx]; w = width // cols; h = ims[0].height * w // ims[0].width
    rows = (len(ims) + cols - 1) // cols; sheet = Image.new("RGB", (cols * w, rows * h))
    for k, im in enumerate(ims): sheet.paste(im.resize((w, h)), ((k % cols) * w, (k // cols) * h))
    sheet.save(arg("--out", "sheet.png")); print("wrote", arg("--out", "sheet.png"), f"({len(ims)} frames, read left-to-right)")
else:
    sys.exit(__doc__)
