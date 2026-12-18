// The music drives the edit. Fill these from scripts/audio_analyze.py (music.json), then check one downbeat by ear.
// All story times are in 30 fps "beats of the edit" units (f); the film renders at 60 fps, so f = frame / 2.
export const FPS = 60;
export const MUSIC = { bpm: 113.11, firstDownbeat: 1.909 }; // seconds, video time (the song starts at frame 0)
export const BEAT = 60 / MUSIC.bpm, BAR = 4 * BEAT;
export const sec = (f) => f / 30;
export const fOf = (s) => s * 30;
export const barF = (n) => fOf(MUSIC.firstDownbeat + n * BAR); // story frame of downbeat n (0 = first)
export const beatF = (n) => fOf(MUSIC.firstDownbeat + n * BEAT);

// Cuts land on downbeats. Every shot needs a reason; one bar (~2 s at 110-120 BPM) is the default length.
export const CUTS = [0, barF(0), barF(1), barF(2), barF(3), barF(4), barF(5), barF(6), barF(7)];
export const DURATION_F = barF(8);            // story length (30 fps units)
export const FRAMES = Math.round(DURATION_F * 2); // composition length at 60 fps

// Screen texture frames rendered by `npm run screens` (Remotion pads names to the width of the last frame index)
export const SCREEN_DIR = "screens";
export const SCREEN_PAD = String(FRAMES - 1).length;

// warp(g): real time -> story time. Use it to hold a moment longer (slow the story while the camera keeps drifting)
// without moving anything after it off the beat. Each hold: [storyStart, storyEnd, extraFrames].
export const HOLDS = []; // e.g. [[33, 46, 31.8]] stretches story 33-46 by one extra bar at 113 BPM
export function warp(g) {
  let shift = 0;
  for (const [a, b, extra] of HOLDS) {
    if (g < a + shift) return g - shift;
    if (g < b + shift + extra) return a + (g - a - shift) * (b - a) / (b - a + extra);
    shift += extra;
  }
  return g - shift;
}
