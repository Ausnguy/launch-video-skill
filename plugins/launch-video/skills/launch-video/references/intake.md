# Intake (gate G1)

Get every decision that changes the build in one round. Ask with the AskUserQuestion tool where available: up to 4
questions per call, 2-4 options each, the recommended option first, and an automatic "Other" for free text. Run
2-3 calls back to back, then one message asking for files. Restate the brief and get a yes before storyboarding.

## Contents
1. Questions, in four batches
2. Files to ask for
3. Defaults when the user says "you decide"
4. Restating the brief

## 1. Questions

**Batch A: purpose and audience**
- Where will it run? LinkedIn feed (1:1 or 4:5) · X/Twitter (16:9 or 1:1) · TikTok/Reels/Shorts (9:16) · Website hero (16:9, muted loop)
- How long? 15 s · 20-25 s (recommended for feeds) · 30-45 s · 60 s
- What should a viewer do after watching? Try the product (QR + link) · Follow or share · Hire me or the team · Just remember it
- Who is it for? Recruiters or professionals · Potential users · Investors · Classmates or a community

**Batch B: story and truth**
- What is the one thing they must remember? (free text; push for a single sentence)
- What real proof can we show? A real result or number · A real user flow · A before/after · A comparison with a baseline. Ask for the actual values and where they come from.
- Tone? Calm and premium (Apple-like) · Bold and fast · Witty and dry · Cinematic and dramatic
- Humor: none · one dry beat (recommended) · several jokes

**Batch C: look and motion**
- Visual world? 3D device in a dark studio (default) · Light, airy studio · Flat 2D UI motion · Real footage plus UI
- Device: generic phone (default; no real brand models) · laptop · tablet · no device, just UI
- Reference images or videos: "Send 2-4 frames or links you love, and 1 you hate." Always ask, even if they gave a style.
- Loop seamlessly? Yes for feeds (default) · No

**Batch D: sound and tools**
- Music: user supplies a licensed file (best) · they name a song and accept the license risk for a personal post · royalty-free library track · no music
- Sound effects quality bar: **pro library recordings, layered and mixed (default)** · AI-generated textures plus library hits (needs an ElevenLabs key and credits) · music only, no effects. Tell them in plain words: "I will not use the generic synthetic or 8-bit-style sounds; tell me if any sound feels cheap and I will swap it."
- Voiceover? None (default for feeds; most autoplay is muted) · AI voice · their own recording
- Rendering stack: **Remotion + three.js, already in this skill (default)** · Blender for photoreal hardware shots (larger install, slower) · use what the project already has. If something is missing, ask before installing: "This needs X (~size). Install it?"

## 2. Files to ask for (one message)
- 2-4 reference frames or links, and 1 anti-reference
- Logo (SVG), brand colours, fonts, or "use the product's own CSS"
- The product URL, or repo path plus screenshots of the 3-5 key screens. Build the screen texture from the real UI code when you can, because it stays sharper than screenshots.
- The real data behind any claim (exports, a run log, analytics), plus the link or QR target
- The music file, and its license if commercial
- People to credit, and how they want their names written

## 3. Defaults (use them, then state them in the brief)
- 1:1 at 1080, 60 fps, 20-25 s, seamless loop, dark studio, generic phone, Inter Tight + IBM Plex Mono
- Song from frame 0, muffled until the first downbeat, which carries the hook
- About 10 sound events, all real recordings, master at -14 LUFS / -1 dBTP
- Ending: product name, a one-line dare or tagline, QR plus "link below"

## 4. Restating the brief (6-8 lines, then ask "Right?")
Platform and format · length · the one thing to remember · the proof (with the real numbers) · tone and humor · look
(references) · music and sound bar · ending and CTA. Record decisions in `brief.md` in the working folder, so later
rounds re-read it instead of re-asking.
