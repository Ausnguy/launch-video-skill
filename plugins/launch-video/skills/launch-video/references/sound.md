# Sound

You can't hear. So the sound is built from proven sources and a fixed processing chain, checked by measurement, and
the user is told plainly which sounds to audition. Cheap sound was the most repeated complaint in the original project
("fake", "8-bit", "slop"). Every cause below was measured.

## Contents
1. Music
2. Where effects come from (in order of preference)
3. Screening
4. Design: what each moment gets
5. Processing chain and levels (what `mix.py` does)
6. Loops, intros and endings
7. ElevenLabs prompt templates

## 1. Music
- Get the cleanest file available: a licensed WAV, then the artist's MP3, then a rip (personal posts only). Ripped
  social audio is often 128 kbps and goes above full scale. A 16-bit decode clipped 0.15 % of the samples and sounded
  crunchy under everything. **Always decode to float with -3 dB headroom and the soxr resampler** (`audio_analyze.py` does).
- **The song plays exactly once, starting at frame 0.** Users hear repeats, restarts and looped bars, and dislike them.
  Re-time the picture to the song, never the song to the picture.
- **Intro:** low-pass the song (480 Hz) under the hook frame, and open it fully on the first downbeat. That moment
  is the inciting visual. Silence at the start reads as broken.
- **Ending:** stop on a downbeat (≥1 bar before the track's end) with a short room ring-out, not a fade in the middle of a bar.
- **Automation:** pull the body down ~4.5 dB, the break ~11 dB, and back to 0 on the drop. That gives the drop its size.

## 2. Where effects come from
1. **Professional library recordings (default).**
   - **Sonniss #GameAudioGDC bundles:** free, royalty-free commercial use, no credit needed. No redistribution of the raw
     files, no AI training (https://sonniss.com/gdc-bundle-license/). Strong packs:
     - Airborne Sound: Airy and Organic Whooshes
     - Soundrangers: Whooshes and Transitions
     - SoundBits: Tiny Transitions
     - 344 Audio: booms and risers
     - 3maze and Bluezone: UI clicks
     - Glitchedtones
     The bundles are multi-GB zips, and the host refused scripted range requests in Dec 2026. Download the part in a
     browser, then run `zip_member.py list|extract <local.zip>` to pull single files.
   - **Mixkit SFX:** free for commercial use and social posts, no credit, no redistribution
     (https://mixkit.co/license/#sfxFree). Full-quality WAV at `https://assets.mixkit.co/active_storage/sfx/<id>/<id>.wav`.
     IDs that screened well:

     | Type | IDs |
     |---|---|
     | air and swish | 2637, 174, 175 (suck-in that cuts off sharply) |
     | clicks | 3124, 2582, 2568 (tonal) |
     | thump with click | 2303 |
     | riser | 1085, 164 |
     | shimmer and bell | 3108, 3083, 3060, 2867, 3109 |
     | rewind and scrub | 1092, 1093, 2631 |
   - **Avoid:**
     - Freesound previews (lossy; originals need a login)
     - Pixabay (MP3, blocks scripts)
     - BBC RemArc (non-commercial)
     - Zapsplat free (credit required)
2. **Real foley recordings the user owns** (phone taps, keyboard). These are great for touches.
3. **Generated textures (ElevenLabs)** for swishes, risers, swells and ambiences, layered under a real transient. Use v3,
   PCM 48 kHz, 4-8 takes, then screen them. Never use generated sounds for clicks, ticks, haptics or pings.
4. **Synthesized** only for a clean sub weight or a tuned sine ping, always layered, never alone.

Never commit library files to a public repo. Keep them in the working folder and list sources in `sources.md`.

## 3. Screening
Run `python scripts/sfx_screen.py <folder> --sheet sheet.png`, then look at the sheet.
- **Reject:** CLIPPED, DULL, NOISY, PULSING.
- **Re-fetch:** LOSSY (get the WAV).
- **Keep** 2-3 per role, so repeats can vary (different take, ±1-2 semitones, different pan).

## 4. Design: what each moment gets (≈ 9-11 events per 20 s)
| Moment | Layers | Level vs music |
|---|---|---|
| Rewind / count-back | dry ticks on 16th notes, pitch ±0.5 st, alternating pan ±0.15; a glass tick where it lands | -6 (in the muffled intro) |
| Notification / news slam | phone buzz-buzz just before (real or vetted take), a switch click + a boom with mid-range body on the downbeat, 2 dB duck | -2 |
| Spin into the first bar | short whip (0.25-0.4 s), peak 1 frame before the cut, pan L→R with the motion | -6 |
| Hard cuts | only every other cut; alternate 2-3 different air swishes, pan with the camera | -8 |
| A touch or confirmation | real glass tap; a soft tuned bell when an order fills | -4 / -11 |
| A rival losing | quiet ticks on 8th notes for its activity, panned to its side; a falling two-note in key on the punchline | -17 / -12 |
| Drop | an inhale that ends exactly on the drop (align "end"), then let the music's drop hit alone | -6 |
| Payoff number lands | 3 tonal ticks climbing the pentatonic scale, then a thump with a click layer + a bright tick, 3 dB duck | -13 / -4 |
| End card | whip on the cut (cap it, the music is loud here), a soft tuned chime on the logo | -9 / -12 |
| Loop-back | a quiet air swish that ends ≥150 ms before the seam | -8 |

- **Never:** trailer booms on every cut, reverse cymbals, long risers (>1 bar), shimmer pads, sub-only thumps
  (they vanish on phones), or an SFX impact stacked on the music's own downbeat kick.
- **Tune tonal sounds to the key** in `music.json`: tonic or fifth. Pentatonic steps for climbing ticks.

## 5. Processing chain and levels (`mix.py`, per event)
- DC removal → high-pass (80-100 Hz for whooshes, 150-300 Hz for ticks) → -4 dB at 350 Hz (mud) → +2 dB at 2 kHz
  → +1.8 dB shelf at 10 kHz → 2 ms / 20 ms fades → equal-power pan automation → short room (0.45 s, 8-15 % wet).
- **Subs:** `tanh` saturation plus a 300 Hz low-pass (so phones hear the weight), mono, no reverb.
- **Alignment:** the loudest 10 ms of each file lands on its time. Files with lead-ins otherwise land late.
- **Level:** each event's 50 ms peak is set relative to the music's short-term level at that moment (-24 dBFS floor), and
  then capped (`cap`). A capped event in the report means the music is loud there, which is fine. Lower `cap` rather
  than adding a limiter when one hit limits the master.
- **Master:** -14 LUFS integrated, -1 dBTP, by gain only (no brick-wall limiter pumping). A -15 to -16 result is fine
  when a deliberate hit sets the peak. Effects should change the integrated loudness by under 0.5 LU: they sit inside
  the music.

## 6. Loops, intros and endings
- **Loop:** `loop_pad: true` freezes the song's last chord (median spectrum, random phase, overlap-add) into a soft pad
  that starts under the ring-out, crosses the seam, and fades over the song's muffled intro. Seam check: jump < the
  99th-percentile sample step (`mix.py` prints it).
- Never loop by restarting the song under the thumbnail (users hear the repeat). Never put an effect within 150 ms of the seam.

## 7. ElevenLabs (only with the user's key and OK; `scripts/elevenlabs_sfx.py`)
Model `eleven_text_to_sound_v3`, `pcm_48000`, 4-8 takes, ask for 1-2 s and trim. Describe the source, gesture, mic and
context; don't use mood words. Templates (prompt · seconds · influence):
- **Air swish:** "Single soft whoosh, filtered white noise sweeping quickly upward then fading, smooth breathy air, close-mic, dry, clean modern UI sound design one-shot" · 1.0 · 0.6
- **Organic swish:** "Thin fabric strip flicked quickly past a close microphone, one short airy swoosh, crisp high frequencies, no room sound, professional foley one-shot" · 1.0 · 0.5
- **Pass-by:** "Fast sharp whoosh passing left to right, quick doppler air rush, tight attack, short tail, sleek tech product video transition" · 0.8 · 0.6
- **Riser:** "Smooth rising filtered noise riser building tension, accelerating upward sweep, cutting off cleanly, modern tech keynote transition, <BPM> BPM" · 2.0 · 0.5
- **Shimmer:** "Delicate glassy bell chime with soft shimmering tail, single bright high note, gentle attack, airy decay, elegant logo reveal" · 2.5 · 0.5
- **Scrub:** "Fast digital tape rewind, short pitch-shifted scrub, clean electronic UI sound, tight and crisp, one-shot" · 1.2 · 0.55

Don't name real brands' sounds in prompts. Run `sfx_screen.py` on every batch, because v2-era takes were often hard-clipped.
