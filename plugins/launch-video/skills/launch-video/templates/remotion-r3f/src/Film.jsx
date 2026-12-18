import React, { useLayoutEffect, useMemo, useRef } from "react";
import * as THREE from "three";
import { AbsoluteFill, staticFile, delayRender, continueRender, cancelRender, useCurrentFrame, useVideoConfig, interpolate, Easing } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { Environment, Lightformer, MeshReflectorMaterial } from "@react-three/drei";
import { EffectComposer, Bloom, DepthOfField, ToneMapping, Vignette, SMAA } from "@react-three/postprocessing";
import { ToneMappingMode } from "postprocessing";
import { mergeVertices } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { loadFont } from "@remotion/google-fonts/InterTight";
import { warp, CUTS, SCREEN_DIR, SCREEN_PAD } from "./timeline";

const DISPLAY = loadFont("normal", { weights: ["500", "600", "700"], subsets: ["latin"] }).fontFamily;
const cl = (x) => Math.max(0, Math.min(1, x));
const mix = (a, b, k) => a + (b - a) * k;
const OUT = Easing.bezier(0.16, 1, 0.3, 1);
// punch-drift-pull: quick start, steady drift, accelerates into the cut. The camera never fully stops (stops read as lag).
const PDP = (t) => 0.30 * (1 - (1 - Math.min(t / 0.2, 1)) ** 3) + 0.55 * t + 0.15 * t ** 5;

// ---------- a generic slab phone (not modeled on any real product) ----------
const W = 0.78, H = 1.62, D = 0.075, R = 0.11, SW = 0.734, SH = 1.574, SR = 0.088, VW = 0.69, VH = 1.505, VR = 0.07;
function rrShape(w, h, r) {
  const s = new THREE.Shape(), x = -w / 2, y = -h / 2;
  s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.quadraticCurveTo(x + w, y, x + w, y + r); s.lineTo(x + w, y + h - r);
  s.quadraticCurveTo(x + w, y + h, x + w - r, y + h); s.lineTo(x + r, y + h); s.quadraticCurveTo(x, y + h, x, y + h - r);
  s.lineTo(x, y + r); s.quadraticCurveTo(x, y, x + r, y); return s;
}
function bodyGeo() {
  const b = 0.022, g = new THREE.ExtrudeGeometry(rrShape(W - 2 * b, H - 2 * b, R - b), { depth: D - 2 * b, bevelEnabled: true, bevelThickness: b, bevelSize: b, bevelSegments: 12, curveSegments: 48 });
  g.translate(0, 0, -(D - 2 * b) / 2); g.deleteAttribute("normal"); g.deleteAttribute("uv");
  const m = mergeVertices(g, 1e-5); m.computeVertexNormals(); return m; // merged: smooth bevel, no sparkly facets
}
function roundedRect(w, h, r) {
  const g = new THREE.ShapeGeometry(rrShape(w, h, r), 32), p = g.attributes.position, uv = g.attributes.uv;
  for (let i = 0; i < p.count; i++) uv.setXY(i, (p.getX(i) + w / 2) / w, (p.getY(i) + h / 2) / h);
  return g;
}

// ---------- shots: one per cut. a = azimuth (0 = facing the screen), el = height, d = distance, sx/sy = framing ----------
const SHOTS = [
  { a: [-0.5, -0.3], el: [0.2, 0.12], d: [3.6, 3.2], fov: 14, focus: [0, 0.2, 0.04], ease: PDP },   // close: the hook
  { a: [-0.6, -0.34], el: [0.36, 0.26], d: [6.4, 5.8], fov: 17, focus: [0, 0, 0], sx: -0.42, ease: PDP }, // wide, phone right: room for type
  { a: [0.44, 0.2], el: [0.45, 0.32], d: [5.5, 5.0], fov: 15, focus: [0, 0, 0.04], ease: PDP },
  { a: [-0.16, 0], el: [-0.05, 0.08], d: [6.8, 6.0], fov: 17, focus: [0, 0, 0], ease: (t) => 0.8 * OUT(t) + 0.2 * t },
];
function shotAt(f) {
  let i = 0; for (let k = 0; k < CUTS.length - 1; k++) if (f >= CUTS[k]) i = k;
  const s = SHOTS[i % SHOTS.length], k = s.ease(cl((f - CUTS[i]) / (CUTS[i + 1] - CUTS[i])));
  return { s, a: mix(s.a[0], s.a[1], k), el: mix(s.el[0], s.el[1], k), d: mix(s.d[0], s.d[1], k), fov: s.fov, focus: s.focus };
}
function CameraRig({ f }) {
  const cam = useThree((st) => st.camera); const { s, a, el, d, fov, focus } = shotAt(f);
  const P = new THREE.Vector3(...focus); cam.fov = fov;
  cam.position.set(P.x + Math.sin(a) * d, P.y + el, P.z + Math.cos(a) * d);
  const right = new THREE.Vector3(Math.cos(a), 0, -Math.sin(a)).multiplyScalar(s.sx ?? 0);
  cam.lookAt(P.clone().add(right).add(new THREE.Vector3(0, s.sy ?? 0, 0))); cam.updateProjectionMatrix();
  return null;
}

// Remotion owns time: load this frame's screen image, then render the GL frame exactly once (deterministic).
function Driver({ frame, matRef }) {
  const advance = useThree((st) => st.advance);
  useLayoutEffect(() => {
    const h = delayRender("frame " + frame);
    new THREE.TextureLoader().load(staticFile(`${SCREEN_DIR}/element-${String(frame).padStart(SCREEN_PAD, "0")}.png`), (tex) => {
      tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 16;
      const m = matRef.current, old = m.map; m.map = tex; m.needsUpdate = true; if (old) old.dispose();
      const ts = (frame / 60) * 1000; advance(ts);
      requestAnimationFrame(() => { advance(ts); requestAnimationFrame(() => continueRender(h)); });
    }, undefined, (e) => cancelRender(e));
  }, [frame, advance, matRef]);
  return null;
}

function Phone({ matRef }) {
  const body = useMemo(bodyGeo, []), glass = useMemo(() => roundedRect(SW, SH, SR), []), view = useMemo(() => roundedRect(VW, VH, VR), []);
  const z = D / 2, metal = <meshPhysicalMaterial color="#3a3d44" metalness={1} roughness={0.22} clearcoat={0.5} clearcoatRoughness={0.1} envMapIntensity={1.6} />;
  return (
    <group rotation={[0.03, 0, -0.025]}>
      <mesh geometry={body}>{metal}</mesh>
      <mesh position={[W / 2 + 0.002, 0.3, 0]}><capsuleGeometry args={[0.011, 0.15, 6, 16]} />{metal}</mesh>
      <mesh position={[-W / 2 - 0.002, 0.3, 0]}><capsuleGeometry args={[0.011, 0.11, 6, 16]} />{metal}</mesh>
      <mesh geometry={glass} position={[0, 0, z + 0.0005]}><meshPhysicalMaterial color="#020203" roughness={0.04} clearcoat={1} clearcoatRoughness={0.02} envMapIntensity={2} /></mesh>
      <mesh geometry={view} position={[0, 0, z + 0.0012]}><meshBasicMaterial ref={matRef} color={new THREE.Color(0.94, 0.94, 0.94)} toneMapped={false} /></mesh>
      <mesh geometry={glass} position={[0, 0, z + 0.0018]}><meshPhysicalMaterial color="#000" roughness={0.05} envMapIntensity={0.9} transparent blending={THREE.AdditiveBlending} depthWrite={false} /></mesh>
    </group>
  );
}

// Lights live in the world; a tall strip orbits so reflections travel along the frame. Tint the rim with the story's mood.
function Studio({ f, a }) {
  const th = a - 2.4 + 0.6 * Math.sin(f / 90);
  return (
    <Environment resolution={1024} frames={Infinity} background={false}>
      <color attach="background" args={["#000"]} />
      <Lightformer form="rect" intensity={2} color="#ffffff" position={[0, 6, 1]} rotation-x={Math.PI / 2} scale={[8, 3, 1]} />
      <Lightformer form="rect" intensity={27} color="#e4ecff" position={[Math.sin(th) * 6, 0.5, Math.cos(th) * 6]} scale={[1.1, 10, 1]} target={[0, 0, 0]} />
      <Lightformer form="rect" intensity={9} color="#ffffff" position={[Math.sin(a + 2.5) * 6, 0.6, Math.cos(a + 2.5) * 6]} scale={[1.2, 10, 1]} target={[0, 0, 0]} />
      <Lightformer form="rect" intensity={2.2} color="#ffffff" position={[3, -2, 2]} scale={[6, 0.25, 1]} target={[0, 0, 0]} />
    </Environment>
  );
}

function Scene({ f, frame }) {
  const matRef = useRef(); const { a } = shotAt(f);
  return (
    <>
      <color attach="background" args={["#000"]} />
      <fog attach="fog" args={["#000", 9, 19]} />
      <Studio f={f} a={a} />
      <CameraRig f={f} />
      <spotLight position={[0, 7, -2.2]} angle={0.3} penumbra={1} intensity={130} color="#ffffff" decay={2} />
      <Phone matRef={matRef} />
      <mesh rotation-x={-Math.PI / 2} position={[0, -0.92, 0]}>
        <planeGeometry args={[80, 80]} />
        <MeshReflectorMaterial resolution={1024} blur={[120, 40]} mixBlur={0.6} mixStrength={14} mirror={1} roughness={0.75} depthScale={0} color="#18181c" metalness={0.3} />
      </mesh>
      <EffectComposer multisampling={4} disableNormalPass>
        {/* Focus zone covers the whole phone, so only floor and background soften. A narrow zone blurs the UI text. */}
        <DepthOfField target={[0, 0, 0]} worldFocusRange={3.4} bokehScale={1.1} />
        <Bloom mipmapBlur luminanceThreshold={1.02} luminanceSmoothing={0.12} intensity={0.5} radius={0.8} />
        <ToneMapping mode={ToneMappingMode.NEUTRAL} />
        <Vignette offset={0.25} darkness={0.75} />
        <SMAA />
      </EffectComposer>
      <Driver frame={frame} matRef={matRef} />
    </>
  );
}

// Kinetic type: lands on a beat with a short blur-in. Big, few words, never more than one idea on screen.
function Words({ f, hit, children, style }) {
  const e = interpolate(f, [hit - 5, hit], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: OUT });
  return <div style={{ position: "absolute", fontFamily: DISPLAY, color: "#f2f2f4", letterSpacing: "-.035em", lineHeight: 1.02, fontWeight: 600,
    opacity: e, filter: `blur(${(1 - e) * 6}px)`, transform: `translateY(${(1 - e) * 14}px)`, ...style }}>{children}</div>;
}

const Grain = ({ frame }) => (
  <AbsoluteFill style={{ mixBlendMode: "overlay", opacity: 0.1, pointerEvents: "none" }}>
    <svg width="1080" height="1080"><filter id={`g${frame}`}><feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed={frame % 97} stitchTiles="stitch" /><feColorMatrix type="saturate" values="0" /></filter><rect width="100%" height="100%" filter={`url(#g${frame})`} /></svg>
  </AbsoluteFill>
);

export const Film = () => {
  const frame = useCurrentFrame(), f = warp(frame / 2); const { width, height } = useVideoConfig();
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <ThreeCanvas width={width} height={height} frameloop="never" dpr={2} gl={{ antialias: false, preserveDrawingBuffer: true, powerPreference: "high-performance" }} camera={{ fov: 16, near: 0.1, far: 100, position: [0, 0.5, 8] }}>
        <Scene f={f} frame={frame} />
      </ThreeCanvas>
      {f >= CUTS[2] && f < CUTS[3] && <Words f={f} hit={CUTS[2] + 12} style={{ left: 76, top: 118, fontSize: 96, width: 520 }}>Your one<br />big idea.</Words>}
      <Grain frame={frame} />
    </AbsoluteFill>
  );
};
