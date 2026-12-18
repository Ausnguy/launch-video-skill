# QA gates (run after every full render; partial checks after partial renders)

Each gate prints a one-line verdict. Fix FAILs before the user sees anything.

| Gate | Command | Pass |
|---|---|---|
| Motion | `python scripts/video_qa.py motion out/frames --fps 60` | no STALL, no FLICKER; any BURST looked at and intended (the drop) |
| Sharpness | `python scripts/video_qa.py sharp out/frames --frames <ui-heavy frames> --crop <screen box> --against <previous>` | no drop over ~30 % on UI frames between versions |
| Loop seam | `python scripts/video_qa.py seam out/frames` | "OK (seamless)" |
| Audio | `python scripts/mix.py cues.json` (prints the report) | -14 ±2 LUFS, ≤ -1 dBTP, 0 clipped samples, seam jump < the 99th-percentile step; no event far below its target unless capped on purpose |
| Effects source | `python scripts/sfx_screen.py <sfx dir>` | every used file is OK (not CLIPPED, DULL, NOISY or PULSING; WAV, not lossy) |
| QR | `node scripts/qr_check.mjs film.mp4 <url> <second on end card>` | OK and decodes to the exact URL |
| Facts | a manual list: every on-screen number → source | all sourced, rounding stated |
| Timing | compare the cut and hit times with `music.json` downbeats | within 1 frame (16.7 ms at 60 fps) |
| Look | `video_qa.py sheet` at hook, inciting moment, action, rival, payoff, end card; view it | readable at 540 px; nothing cropped; no stray artifacts |
| Encode | `python scripts/encode.py ...` then `ffprobe` | duration = frames/fps; H.264 High, yuv420p, AAC 48 kHz |

## What to send at G3 (one message)
The MP4 path, one contact sheet, and the QA table (pass/fail plus numbers). Then:
"Rate hook, pacing, look, sound, words, ending: keep / change. The one change that matters most?" Also give an honest
note: "I can't hear the mix. I chose every sound from measurements, so tell me the timestamp of anything that sounds off."

## Token discipline for QA
- Never print per-frame lists. The scripts summarise.
- Look at sheets, not individual frames, unless a gate points at a specific frame.
- Re-render only the frame ranges that changed (rename padding before encoding).
