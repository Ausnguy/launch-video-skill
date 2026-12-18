# Lessons from 20 versions (one product film, Dec 2026)

Each row is a real round of feedback, its root cause, and the rule now built into this skill.

| v | Feedback | Root cause | Rule |
|---|---|---|---|
| 2-5 | "looks like AI slop", "no bounce" | generic motion, particle-style decoration | one hero object, ease-out only, real UI and data ([craft](craft.md)) |
| 6-8 | "it got worse, the shaders look lower quality" | the phone body was redesigned, and a floor pool and haze were added | small realism details only; no horizon or haze; keep a known-good material |
| 7 | "frame it as test yourself, not a 2008 story" | the pitch was a history lesson | lead with the viewer's question; a scenario is an example, not the story |
| 8 | "intro text nobody can read" | a 0.5 s super | the readable-time rule; the thumbnail is frame 0 |
| 9 | "sounds are fake, Claude sounds" | stock trailer whooshes and swells | real library recordings; restraint (~10 events) |
| 9-10 | "more emphasis on the key moment" / "it flashes too fast" | 1 s on a 12-word card | hold with `warp()` by whole beats, keeping a slow camera drift |
| 10-11 | "now too long", "the song repeats, cut at the wrong time" | a 3.2 s hold, a muffled preroll that restarted the song, a looped bar, an end mid-bar | the song plays once from frame 0; it ends on a downbeat |
| 11 | "thumbnail should flow into the video" | a 2D thumbnail jump-cut into the 3D film | the thumbnail is the film's frame 0 in the same scene; a glide into shot 1 |
| 12 | "stutters, weird lag at the end" | camera dead-stops, a 0.1 s black gap, a one-frame glint strip | camera never stops; no gaps or glints; `video_qa.py motion` |
| 12-13 | "transitions bland" → "sound 8-bit, all the same" | ElevenLabs v2 mp3 takes were hard-clipped and dull; the same whoosh everywhere | v3 PCM only after screening; vary takes, pitch and pan; library first |
| 13 | "make it loop" | no seam design | glide back to the frame-0 pose; an audio pad across the seam |
| 14 | "low quality, like slop" (sound) | a 128 kbps rip clipped by a 16-bit decode, plus a brick-wall limiter | float decode with headroom; master by gain to -14 LUFS / -1 dBTP |
| 14 | "v3 had better shaders" | depth of field had been removed after v3 | ask "lighting/colour or blur/glow?"; restore only post-FX |
| 15 | "don't change the colours" | colours were changed while restoring the look | change one layer at a time; diff the code before rendering |
| 16 | "depth of field too strong" | the focus range was narrower than the device | the focus zone covers the device; check sharpness against the previous version |
| 16 | "I miss the buzz; music at the start" | removing every effect removed character; a silent intro | keep signature diegetic sounds; never a silent open |
| 17-18 | "repeats", "intro awkward, something missing" | song material repeated; the song started 2.7 s in | re-time the picture to the song from frame 0; a muffled intro opens on the first downbeat |
| 19 | "the rival isn't emphasised" | a grey line with no identity | colour role, tag, live counter, its own sound, big stat type |
| 20 | "not enticing enough" | the value prop arrived at ~15 s | what it is goes in bar 2; the end card is a dare plus every option the product really has |
| post ×12 | "sounds like AI", "trying too hard", "not nonchalant", "thanks too long" | polish, lists, stat walls, bait CTAs | [social-post](social-post.md) |

What would have cut this to ~3 rounds: ask the intake questions up front (references, music plan, sound bar, voice),
approve a beat-mapped board with stills before rendering, and run the automated gates before every review.
