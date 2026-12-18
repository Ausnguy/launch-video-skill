import React from "react";
import { Composition, registerRoot } from "remotion";
import { Film } from "./Film";
import { Screen } from "./Screen";
import { FRAMES, FPS } from "./timeline";

// Render Screen first (it becomes the phone's texture), then Film. Change 1080x1080 to 1080x1350 (4:5) or 1080x1920 (9:16)
// and re-frame shots and type for each format; never just crop.
const Root = () => (
  <>
    <Composition id="Screen" component={Screen} durationInFrames={FRAMES} fps={FPS} width={1760} height={3840} />
    <Composition id="Film" component={Film} durationInFrames={FRAMES} fps={FPS} width={1080} height={1080} />
  </>
);
registerRoot(Root);
