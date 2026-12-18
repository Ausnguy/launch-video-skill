# Orchestration: a loop that converges without burning tokens

## The loop
```
G1 intake ─► (research gaps, ≤2 agents) ─► G2 board + key stills ─► build ─► QA gates ─┐
                                                                    ▲                 │ fail: fix, re-render only what changed
                                                                    └────────────────┘
                                                       QA pass ─► G3 review cut ─► one consolidated change list ─► final
```
Plan for 3 user gates. Every extra round should come from new user taste, not from a defect a gate could have caught.

## Budgets
- **Research agents:** at most 2 in parallel, each with one question, a word limit (≤700), and a file to write. Brief them
  with the context they need, because they start cold. Use a cheap, fast model for measuring and screening (sound
  screening, frame comparison) and the main model for creative decisions.
- **Sourcing agent** (sound libraries): one agent. It downloads into a fresh folder per source, screens with
  `sfx_screen.py`, keeps 4-8 per category, and writes `sources.md` with licenses. It never commits the files.
- **No agent teams or fan-outs** for this work: the creative state lives in one place, and splitting it costs more than it saves.

## Keeping context small
- Redirect every render, install and ffmpeg log to a file. Read only the tail on failure.
- Run renders in the background and wait for the completion notice. Don't poll.
- Look at contact sheets (6-9 frames), not single frames. Measure with scripts before looking.
- Partial re-renders: only the frame ranges a change touches. Keep a copy of the last good frame folder and patch it.
- Keep `brief.md` (decisions), `board.md` (storyboard) and `music.json` in the working folder. After a context reset, read
  those instead of re-deriving.
- Back up a source file before a risky edit (`Film.v12.jsx`). One-line `sed`/Python edits are fine. Re-read only what you change.

## Things that cost whole rounds last time (avoid)
- **Changing colours when asked about "shaders".** Confirm which layer the user means in one line.
- **Starting the song late, repeating it, or looping a bar.** Settle the music plan at G2.
- **Shipping without a stutter check.** Run `video_qa.py motion` on every render.
- **Generating effects with a deprecated model and mp3 output.** Screen everything; prefer library recordings.
- **A variable-name collision** (a reverb length overwrote a timing constant) that pushed every effect 12 minutes late.
  Print every event time from the mix report before encoding.
- **Partial renders with a different zero-padding width,** which left stale frames in the film. `encode.py` now refuses mixed widths.
