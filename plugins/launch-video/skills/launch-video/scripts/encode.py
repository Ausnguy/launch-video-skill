"""Encode a PNG frame sequence + mastered WAV into a social-ready MP4.

Usage:  python encode.py <frames_dir> <audio.wav> <out.mp4> [--fps 60] [--cpu]
Uses NVIDIA NVENC when ffmpeg has it (fast, visually lossless at cq 16), otherwise libx264 crf 16. Always: High profile,
yuv420p (plays everywhere), AAC 320k 48 kHz, +faststart (starts playing before it finishes downloading).
Frame names are globbed, because Remotion's zero-padding width depends on the frame range rendered.
"""
import sys, pathlib, subprocess, re

frames, audio, out = pathlib.Path(sys.argv[1]), sys.argv[2], sys.argv[3]
fps = sys.argv[sys.argv.index("--fps") + 1] if "--fps" in sys.argv else "60"
pngs = sorted(frames.glob("*.png"))
if not pngs:
    sys.exit("no PNG frames in " + str(frames))
m = re.match(r"(.*?)(\d+)\.png$", pngs[0].name)
pattern = str(frames / f"{m.group(1)}%0{len(m.group(2))}d.png"); start = int(m.group(2))
widths = {len(re.match(r".*?(\d+)\.png$", p.name).group(1)) for p in pngs}
if len(widths) > 1:
    sys.exit(f"mixed zero-padding {widths}: rename frames to one width first (partial renders do this)")
nvenc = "--cpu" not in sys.argv and "h264_nvenc" in subprocess.run(["ffmpeg", "-hide_banner", "-encoders"], capture_output=True, text=True).stdout
video = ["-c:v", "h264_nvenc", "-preset", "p7", "-tune", "hq", "-rc", "vbr", "-cq", "16", "-b:v", "0"] if nvenc else ["-c:v", "libx264", "-preset", "slow", "-crf", "16"]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", fps, "-start_number", str(start), "-i", pattern, "-i", audio,
                "-map", "0:v", "-map", "1:a", *video, "-profile:v", "high", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-shortest", "-movflags", "+faststart", out], check=True)
dur = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out], capture_output=True, text=True).stdout.strip()
print(f"wrote {out} ({len(pngs)} frames, {dur} s, {'NVENC' if nvenc else 'x264'})")
