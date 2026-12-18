---
name: launch-video
description: Makes premium, Apple-grade product launch and promo videos (10-60 s, 1:1 / 4:5 / 9:16) for any software project. It runs a structured intake with reference images, a beat-synced storyboard, 3D device renders with Remotion and three.js (or a Blender backplate), professionally sourced and mixed sound, automated picture and audio QA, a seamless loop, a thumbnail and a social post with no AI slop. Use when the user asks for a launch video, promo, trailer, teaser, product reel, demo video, LinkedIn or X video, "make a video for my app", or /launch-video.
license: MIT
compatibility: Needs Node 18+, Python 3.10+ with numpy, scipy, soundfile and Pillow, and ffmpeg. An NVIDIA GPU is optional (faster renders and encodes).
---

# Launch video

Make a short product film that looks and sounds like a top-tier product launch, in as few review rounds as possible.
The first project that produced this skill needed 20 versions. Nearly every one of those revisions fixed something that
a better first question, a standard, or an automated check would have caught. This skill front-loads those decisions.

## What "done" means

1. **The film:** an MP4 (H.264 High, yuv420p, AAC 320k, faststart) at 60 fps. It is in the formats the user picked and loops seamlessly if they asked for a loop.
2. **The thumbnail:** a PNG. It is frame 0 of the film, so the post preview and the first frame match.
3. **The social post:** text in the user's voice. It is saved to a file and copied to the clipboard with spacing that survives the paste (see [social-post](references/social-post.md)).
4. **The evidence:** a one-screen QA report with the motion, sharpness, loop seam, loudness, true peak, QR and fact checks, all passing.

## Rules that are never traded away

- **True on-screen claims.** Every number, name, date and feature shown must come from the product, its data or the user. Never invent a stat to make a beat land. If the honest number is weaker, change the beat.
- **No slop in picture, sound or words.** Stock trailer whooshes, generic glowing particles, "it's not X, it's Y" copy, em dashes and emoji in posts all count. [craft](references/craft.md) and [sound](references/sound.md) list what reads as cheap and why.
- **Look and measure before reporting.** Render stills or a contact sheet, run `scripts/video_qa.py` and read the numbers. Never describe a frame you have not looked at. You can't hear audio, so say so, and lean on `sfx_screen.py` and `mix.py` reports.
- **Ask before installing, spending or publishing.** Ask before installing anything, using paid APIs (ElevenLabs credits), downloading large bundles, pushing code or posting. API keys come from environment variables only. They never go in files, logs or the repo. If a user pastes a key into chat, use it for the session, never store it, and tell them to rotate it.
- **Respect licenses.** Remotion needs a company license at 4+ people. Sonniss and Mixkit forbid redistributing raw sound files, so never commit them to a public repo. Copyrighted music is fine for a personal post; flag it for anything commercial.

## The loop

Run these phases in order. **Gates** (G1-G3) are the only planned stops for user review; batch every question into them.

0. **Preflight (2 min, no user time).** Check the tools: `node -v`, `python -c "import numpy, scipy, soundfile, PIL"`, `ffmpeg -encoders | grep nvenc`, `nvidia-smi`. Note what is missing, but don't install yet.
1. **Intake (G1).** Run one batch of the structured questions in [intake](references/intake.md), using the AskUserQuestion tool when it's available. Ask for reference images and videos, brand assets, the product URL or screenshots, the real numbers, the music and the target platform. Ask the library and sound questions explicitly, then restate the brief in 6-8 lines and get a yes. If something is missing, propose a default rather than asking again.
2. **Research, only for gaps.** Skip it if the brief is complete. Otherwise use at most 2 parallel subagents with hard word limits, each writing to a file (see [orchestration](references/orchestration.md)). Typical gaps are an unfamiliar rendering need, a music license question, or a sound library for a special category.
3. **Storyboard and beat map (G2).** Analyze the music first (`scripts/audio_analyze.py`), because the beat grid decides shot lengths. Fill the template in [storyboard](references/storyboard.md): one row per bar, with time, shot, screen state, on-screen words, sound and the reason the shot exists. Render 4-6 key stills and one contact sheet, then show the board and the stills together. Get approval on the story, copy and look before any full render.
4. **Build.** Set up the stack from [rendering](references/rendering.md); the default is `templates/remotion-r3f`. Build the product UI as the screen texture from real CSS and data, then the 3D film, then the sound from [sound](references/sound.md): source → screen → mix. Render in the background and do partial re-renders for local fixes.
5. **Automated QA, every render.** Run the gates in [qa](references/qa.md) and fix every failure before showing anything. Failures the user never sees cost no review rounds.
6. **Review cut (G3).** Send one MP4, a contact sheet and the QA summary. Ask for feedback in a structured way: rate hook, pacing, look, sound, copy and ending, and ask what one thing to change. Translate vague feedback with the table below, confirm the interpretation in one line, then change it.
7. **Final.** Encode every format, set the thumbnail to frame 0, write the post, run the QA one last time, and list the deliverables with their paths. Tell the user what you could not verify (usually: how it sounds).

Stop iterating when the QA passes and the user approves G3. If feedback keeps arriving, keep each round to one consolidated list. Don't start a new version for every comment.

## Translate vague feedback into a lever

Users describe symptoms. Each row is a real piece of feedback from the original project, what caused it, and the fix.

| They say | Usually means | Do |
|---|---|---|
| "the shaders/render look worse" | post-processing changed (depth of field, bloom, grain), **not** the colours | Ask: "the lighting and colours, or the blur and glow?" Restore the post-FX only. |
| "it stutters" / "weird lag" | the camera dead-stops mid-shot, a black gap, a one-frame glint or flash | `video_qa.py motion`; keep a slow drift through every hold; remove single-frame flashes |
| "too blurry" | the depth of field focus zone is narrower than the device | Widen the focus range to cover the whole device; check with `video_qa.py sharp` |
| "sounds fake / 8-bit / Claude sounds" | clipped or lossy SFX, stock trailer whooshes, a clipped music decode | `sfx_screen.py`; real library recordings; decode music to float with headroom |
| "intro is awkward" | silence, or the music starts late; the hook arrives after 2 s | Start the song at frame 0 (muffled, opening on the first downbeat); land the hook on bar 1 |
| "it flashes too fast" | a key beat is shorter than its reading time | Hold it with `warp()` while the camera keeps drifting; extend by whole beats so the sync stays |
| "now it's too long" | the hold went past its reading time | Words ÷ 4 per second + 0.5 s is the target |
| "the song repeats / is cut wrong" | a looped bar, a restart, or an end mid-bar | One continuous pass; end on a downbeat with a ring-out; freeze the last chord across the loop |
| "X isn't emphasised" | the element has no identity, colour, motion or sound of its own | Give it a colour role, a label, a live counter, its own sound and big type beside the device |
| "not enticing" | the value proposition shows up late | Put what it is and why it matters in the first 3-4 s, and end on a dare or a question |
| "make it seamless" | a jump cut from the thumbnail, or a loop seam | Thumbnail = frame 0, rendered in the same scene; end by gliding back to the frame-0 pose |
| "sounds like AI" (copy) | stock hook shapes, triads, staged contrasts, em dashes, over-polish | Follow [social-post](references/social-post.md); keep facts specific and lines short |

## Companion skills (use them if they're installed; suggest installing, never install unasked)
- **`remotion-best-practices`** (`npx remotion skills add`): Remotion API details.
- **`elevenlabs` sound-effects:** API specifics.
- **A humanizer or stop-slop skill:** a final pass on post copy.

This skill owns the creative loop, the standards and the QA. Those skills only answer API questions.

## Files

- `scripts/audio_analyze.py`: clean float decode; tempo, downbeats and key → `music.json`
- `scripts/sfx_screen.py`: measure and reject candidate sounds, with a spectrogram sheet
- `scripts/elevenlabs_sfx.py`: generated sound textures (v3, WAV); the key comes from the environment
- `scripts/zip_member.py`: pull single files out of huge sound-bundle zips
- `scripts/mix.py`: event mixer: peak alignment, EQ, pan, room, tuning, ducking, loop pad, loudness master
- `scripts/video_qa.py`: motion (stalls, flicker, bursts), sharpness, loop seam, contact sheets
- `scripts/qr_check.mjs`: decode the end-card QR from the final MP4
- `scripts/encode.py`: NVENC or x264 social encode
- `templates/remotion-r3f/`: tested starter: deterministic 3D phone, UI texture, beat-grid timeline, hold warp, safe post-FX
- references: [intake](references/intake.md) · [storyboard](references/storyboard.md) · [rendering](references/rendering.md) · [sound](references/sound.md) · [craft](references/craft.md) · [qa](references/qa.md) · [social-post](references/social-post.md) · [orchestration](references/orchestration.md) · [lessons](references/lessons.md)
