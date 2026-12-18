# Rendering

## Contents
1. Choosing the stack
2. Remotion + three.js patterns that keep it deterministic and sharp
3. Look recipe (lights, materials, post-FX)
4. Camera and motion
5. Formats, thumbnail and loop
6. Render and encode commands, and their gotchas
7. Blender: when, and how safely

## 1. Choosing the stack (research, Dec 2026)
| The user wants | Use |
|---|---|
| App UI on a device, kinetic type, a 10-60 s social cut (default) | **Remotion 4 + @remotion/three** (`templates/remotion-r3f`) |
| Photoreal hardware hero (glass, caustics, real CAD) | Blender Cycles renders a backplate or device clip (PNG with alpha), composited in Remotion |
| An agent hand-building a 3D scene interactively | Blender MCP (`uvx mcp-for-blender setup`), localhost only, `BLENDER_MCP_SAFE_MODE=1` |
| A team of 4+ at a company with no budget for Remotion | HyperFrames (HTML + GSAP, Apache-2.0): `npx hyperframes init` |
| Diagram or explainer animation | Motion Canvas |
| Designer-made vector animation | Lottie or Rive inside Remotion |

**Remotion license:** free for individuals and companies of up to 3 people. 4+ need a Company License
(https://www.remotion.dev/docs/license/pricing). Ask about team size if the user is a company.

**Official Remotion agent skills:** run `npx remotion skills add` inside the project, or `npx skills add remotion-dev/skills`.
Docs index: https://www.remotion.dev/llms.txt. Use them for API questions; this file holds the hard-won
project-level choices.

**Install:** copy `templates/remotion-r3f`, then `npm i`. The versions are pinned to a combination tested in production
(Remotion 4.0.250, three 0.169, r3f 8.17, drei 9.114, postprocessing 2.16/6.36). Upgrade deliberately, never mid-project.

## 2. Deterministic and sharp
- **Time comes only from `useCurrentFrame()`.** No `useFrame` deltas, no `Date.now()`, no unseeded `Math.random`.
  `ThreeCanvas frameloop="never"` and a `Driver` that calls `advance()` once per frame, after its texture loads
  (see `Film.jsx`). Otherwise frames render with the previous frame's screen.
- **The product UI is its own composition** (`Screen`, 440×960 CSS px at 4× scale = 1760×3840), rendered to a PNG
  sequence first, then loaded per frame as the device texture with anisotropy 16. Build it from the product's real CSS
  tokens and data, so the text stays crisp at any angle.
- **Story time vs real time:** compositions run at 60 fps, and the story is written in 30 fps units (`f = frame / 2`).
  `warp()` maps real time to story time, which lets you hold a beat longer (story slows, camera keeps drifting) without
  moving anything after it off the music grid. Extend holds by whole beats.
- **Cutting a bar out:** to keep the music aligned after adding a hold, skip a redundant bar in the story (in `warp`)
  instead of compressing motion.
- **Partial renders** (`--frames=A-B`) name files with the zero-padding of B. Renaming to the full width is mandatory
  before encoding. `encode.py` refuses mixed widths.
- **Merged vertices** on extruded bevels (`mergeVertices` then `computeVertexNormals`). Without it the bevel sparkles with
  faceted highlights.

## 3. Look recipe (dark studio; matches Apple-like product films)
- **Environment-only reflections** (drei `Environment` with `Lightformer`s, `frames={Infinity}`): a large soft key overhead,
  one tall thin rim strip (intensity ~27-40) that orbits slowly so highlights travel along the frame, a back kicker,
  and a thin floor-level strip for the bottom chamfer. Tint the rim strip with the story's mood (red trouble → cold
  → green win), but keep the key white.
- **Body:** `meshPhysicalMaterial` metalness 1, roughness 0.22, clearcoat 0.5, envMapIntensity 1.6, graphite #3a3d44.
  Black glass layer, an emissive display (`toneMapped={false}`, about 0.94 white, so UI whites just reach bloom), and an
  additive glass-sheen layer on top. Small side buttons and a punch-hole sell the realism; a full redesign of the body
  made it look worse.
- **Floor:** `MeshReflectorMaterial`, blur [120,40], mixStrength 14, roughness 0.75, color #18181c, plus fog 9-19 so the
  floor dissolves. No visible horizon, no haze walls, no floor light pools (both read as cheap).
- **Post-FX, in order:**
  - `DepthOfField target=[0,0,0] worldFocusRange≈3.4 bokehScale≈1.1` keeps the whole device sharp and softens the floor and background. A focus range under the device's depth blurred the UI text (sharpness fell to ~30 %), and users notice.
  - `Bloom` luminanceThreshold 1.02, smoothing 0.12, intensity ~0.5
  - `ToneMapping NEUTRAL`
  - `Vignette` offset 0.25, darkness 0.75
  - `SMAA`
  - multisampling 4, plus an SVG film grain overlay at 10 % opacity
- **Never change the colour grade when asked to "fix the look"** unless they said colour. Ask which layer they mean.

## 4. Camera and motion
- **Every shot keeps moving.** The ease is punch-drift-pull (`PDP` in `Film.jsx`): a quick start, a steady drift, then speeding up into the cut.
  A camera that eases to a dead stop reads as lag ("it stutters"). Holds get a 2-3 % push or a slow orbit.
- **Cut on downbeats.** Whips use a horizontal blur (SVG `feGaussianBlur` with stdDeviation "N 0") for 6-7 frames before the cut and 2-3 after.
- **One violent moment only** (the drop): a short decaying camera shake (≤7 frames) and a soft white flash (≤0.22 opacity).
  No single-frame glint strips. They read as glitches.
- **Touch:** show the user acting with a fingertip dot plus a ripple, a 1-2 % device recoil and a real sound.
- Lights live in the world. During an orbit they lag the camera, so reflections slide across the body.

## 5. Formats, thumbnail and loop
- Re-frame each format; don't crop. 4:5 (1080×1350) gives more feed height on phones; 9:16 needs the type stacked
  above and below the device.
- **The thumbnail is frame 0 of the film:** the hero pose plus the headline, rendered in the same scene. The film starts
  by lifting the headline and gliding into shot 1, so there's no jump cut from thumbnail to video.
- **Loop:** after the end card holds (QR readable for ≥1.5 s), blend the camera from the last shot to the exact
  frame-0 pose (smootherstep over ~20 story frames), crossfade the screen back to the hero state, and fade the
  headline in. Check it with `video_qa.py seam` (the jump should be ≤ an ordinary frame step).

## 6. Commands and gotchas
- Screens (CPU, many threads): `npx remotion render src/index.jsx Screen public/screens --sequence --image-format=png --concurrency=8`
- Film (GPU): `npx remotion render src/index.jsx Film out/frames --sequence --image-format=png --gl=angle --concurrency=1`.
  About 3 min per 1300 frames on an RTX-class card. Use `--gl=angle-egl` on Linux GPUs; `swangle` is CPU-only and slow.
- Run renders in the background with logs redirected to a file. `--log=error` still prints progress, so redirect.
- Encode: `python scripts/encode.py out/frames mix.wav film.mp4` (NVENC if present, else x264 crf 16).
- ANGLE leaks memory on very long renders, so render in chunks if it grows.
- If Chrome shows a black canvas for a "still" made by freezing the 3D comp, render the still from the real film frame.

## 7. Blender (only when photoreal hardware is a must)
- Prefer headless and reproducible: `blender -b scene.blend --python build.py -o //bg_#### -a -- --cycles-device OPTIX`.
  Use a fixed seed with "animated seed" off, 64-256 samples plus OIDN denoise, and render 3 keyframes at low samples
  to check before the full run.
- Composite the Blender plate under the Remotion UI and type layers, so revisions to words and timing never need Blender.
- Blender MCP has an unauthenticated socket that runs arbitrary code. Keep it on localhost, use safe mode, and ask the
  user before installing.
