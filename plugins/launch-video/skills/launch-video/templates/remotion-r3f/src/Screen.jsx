import React from "react";
import { AbsoluteFill, useCurrentFrame, interpolate, Easing } from "remotion";
import { warp } from "./timeline";

// The product's UI, rendered at 4x (440 x 960 CSS px -> 1760 x 3840) and used as the phone's screen texture.
// Rebuild the real product UI here from its own CSS tokens and real data (never invented numbers), or show
// real screenshots with <Img src={staticFile("ui/step1.png")} />. Story time f drives every state change.
const C = { bg: "#0f0f11", text: "#f4f4f6", muted: "#8a8c92", up: "#44a282", down: "#e5566f" };
const ease = Easing.bezier(0.16, 1, 0.3, 1);

export const Screen = () => {
  const f = warp(useCurrentFrame() / 2);
  const v = interpolate(f, [60, 90], [100000, 140267.5], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: ease });
  return (
    <AbsoluteFill style={{ background: C.bg }}>
      <div style={{ width: 440, height: 960, transform: "scale(4)", transformOrigin: "0 0", fontFamily: "Inter, system-ui, sans-serif", color: C.text, padding: "64px 24px" }}>
        <div style={{ fontSize: 13, letterSpacing: ".14em", color: C.muted }}>YOUR APP</div>
        <div style={{ fontSize: 44, fontWeight: 600, marginTop: 24, fontVariantNumeric: "tabular-nums" }}>
          ${v.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
        </div>
        <div style={{ fontSize: 16, color: v >= 100000 ? C.up : C.down, marginTop: 8 }}>Replace this with the real product UI.</div>
      </div>
    </AbsoluteFill>
  );
};
