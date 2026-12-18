# launch-video

A Claude Code skill that makes premium, Apple-grade launch and promo videos for any software project. It covers:
- a structured intake;
- a beat-synced storyboard;
- 3D device renders (Remotion + three.js, or a Blender backplate);
- professionally sourced and mixed sound;
- automated picture and audio QA;
- a seamless loop, a thumbnail, and a social post with no AI slop.

It came out of a real launch film that took 20 versions to get right. Every rule, script and question in here exists
because one of those versions failed without it. The aim is the same quality in about 3 review rounds.

## Install

**As a plugin (recommended; teammates get updates):**
```
claude plugin marketplace add <github-user>/launch-video-skill
claude plugin install launch-video@launch-video-skills
```
**As a personal skill:** copy `plugins/launch-video/skills/launch-video` into `~/.claude/skills/`.
**For one project:** copy it into `<project>/.claude/skills/` and commit it.

## Use
Say "make a launch video for this app", "make a promo for my project", or `/launch-video`. Claude will:
1. **Ask one batch of questions:** where it will be posted, how long, the proof you can show (real numbers), tone, references (send 2-4 images you love and 1 you hate), the music file, the sound-quality bar, and the rendering stack. It asks before installing anything or spending API credits.
2. **Analyze the music** and show you a beat-mapped storyboard with 4-6 rendered stills for approval.
3. **Build the film** and run the automated checks: stutter, flicker, sharpness, loop seam, loudness, true peak, QR and facts.
4. **Send one review cut** with a QA table, then produce the final MP4s, a thumbnail (frame 0) and the post text.

## Requirements
- Node 18+ and ffmpeg
- Python 3.10+ with `numpy scipy soundfile pillow`
- For the QR check: `npm i jsqr pngjs` (once)
- An NVIDIA GPU is optional: renders take about 3 min per 1300 frames on an RTX card, and NVENC encodes in seconds
- Optional: an ElevenLabs API key (environment variable `ELEVENLABS_API_KEY`) for generated sound textures

## What's inside
```
plugins/launch-video/skills/launch-video/
  SKILL.md                  the loop, the non-negotiables, the vague-feedback → lever table
  references/               intake, storyboard, rendering, sound, craft, qa, social-post, orchestration, lessons
  scripts/                  audio_analyze, sfx_screen, elevenlabs_sfx, zip_member, mix, video_qa, qr_check, encode
  templates/remotion-r3f/   tested starter: deterministic 3D phone, UI texture, beat-grid timeline, safe post-FX
```
Every script was tested against real material from the original project. For example:
- **The music analyzer:** it found 113.2 BPM, the first downbeat within 4 ms, and the key B major, all matching the hand-made beat map.
- **The motion checker:** it flags the exact stalls that users called "stutter".

## Licenses to respect
- This repo is MIT.
- **Remotion** is free for individuals and companies of up to 3 people; a company license is needed above that.
- **Sound libraries (Sonniss GDC bundles, Mixkit)** allow commercial use in your project but forbid redistributing the raw files. The `.gitignore` blocks audio for that reason.

## Companion skills (optional)
- **Remotion API help:** `npx skills add remotion-dev/skills`
- **ElevenLabs sound effects:** `npx skills add elevenlabs/skills --skill sound-effects`
- **Anti-AI-writing passes on post copy:** `blader/humanizer`
