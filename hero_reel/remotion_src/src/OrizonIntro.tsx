import React from "react";
import { AbsoluteFill, Audio, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Trail } from "@remotion/motion-blur";
import { theme } from "./theme";

const C = theme.colors, L = theme.logo;
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

// beat grid -> frames
const useBeats = () => {
  const { fps } = useVideoConfig();
  const spb = (60 / theme.music.bpm) * fps;
  const b = (n: number) => theme.music.firstHit * fps + n * spb;
  return { b, spb };
};
const kick = (f: number, at: number, len: number) => (f < at ? 0 : Math.exp(-(f - at) / len));

// ---------- background: mesh + drifting dust ----------
const BgMesh: React.FC<{ push: number }> = ({ push }) => {
  const f = useCurrentFrame();
  const d1 = Math.sin(f / 50) * 60, d2 = Math.cos(f / 65) * 50;
  return (
    <AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 45%, ${C.bgLift} 0%, ${C.bg} 45%, ${C.bgDeep} 100%)` }}>
      <div style={{ position: "absolute", width: 1400, height: 1400, borderRadius: "50%", top: -500, left: -400 + d1, filter: "blur(60px)",
        background: `radial-gradient(circle, ${C.glowSoft}, transparent 62%)`, opacity: 0.6 + push * 0.6 }} />
      <div style={{ position: "absolute", width: 1100, height: 1100, borderRadius: "50%", bottom: -450, right: -350 - d2, filter: "blur(80px)",
        background: `radial-gradient(circle, ${C.glowSoft}, transparent 65%)`, opacity: 0.5 + push * 0.5 }} />
    </AbsoluteFill>
  );
};
const Dust: React.FC<{ push: number }> = ({ push }) => {
  const f = useCurrentFrame();
  const pts = Array.from({ length: 70 }, (_, i) => {
    const a = (i * 137.5) % 360, r0 = 120 + ((i * 53) % 900);
    const r = r0 + f * (0.6 + (i % 5) * 0.25) + push * 260;
    const x = 540 + Math.cos((a * Math.PI) / 180) * r, y = 900 + Math.sin((a * Math.PI) / 180) * r * 1.3;
    const s = 2 + (i % 4);
    return <div key={i} style={{ position: "absolute", left: x, top: y, width: s, height: s, borderRadius: s,
      background: C.primary, opacity: 0.18 + 0.25 * Math.abs(Math.sin(f / 9 + i)) }} />;
  });
  return <AbsoluteFill>{pts}</AbsoluteFill>;
};
const Grade: React.FC = () => (
  <AbsoluteFill style={{ pointerEvents: "none" }}>
    <AbsoluteFill style={{ backgroundColor: C.primary, mixBlendMode: "soft-light", opacity: 0.08 }} />
    <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,0.25), transparent 25%, transparent 75%, rgba(0,0,0,0.3))" }} />
  </AbsoluteFill>
);
const Grain: React.FC = () => {
  const f = useCurrentFrame();
  const noise = `url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='220' height='220'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='2'/%3E%3C/filter%3E%3Crect width='220' height='220' filter='url(%23n)' opacity='0.5'/%3E%3C/svg%3E")`;
  return <AbsoluteFill style={{ backgroundImage: noise, backgroundSize: "220px", backgroundPosition: `${(f * 7) % 220}px ${(f * 13) % 220}px`, opacity: 0.09, mixBlendMode: "overlay" }} />;
};
const Vignette: React.FC = () => (
  <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, transparent 50%, rgba(0,0,0,0.45) 100%)" }} />
);

// ---------- hit effects ----------
const Shockwaves: React.FC<{ at: number; x: number; y: number; r: number; n: number }> = ({ at, x, y, r, n }) => {
  const f = useCurrentFrame();
  return <>{Array.from({ length: n }, (_, i) => {
    const t = f - at - i * 4; if (t < 0 || t > 22) return null;
    const p = interpolate(t, [0, 22], [0, 1], { ...clamp, easing: theme.ease.out });
    const rr = r * (1 + 3.4 * p);
    return <div key={i} style={{ position: "absolute", left: x - rr, top: y - rr, width: rr * 2, height: rr * 2, borderRadius: "50%",
      border: `${interpolate(p, [0, 1], [10, 1.5])}px solid ${C.primary}`, opacity: 1 - p, boxShadow: `0 0 40px ${C.glow}` }} />;
  })}</>;
};
const Rays: React.FC<{ at: number; x: number; y: number; r: number }> = ({ at, x, y, r }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  return <>{Array.from({ length: 14 }, (_, i) => {
    const p = spring({ frame: f - at - i * 0.6, fps, config: theme.spring.snappy });
    const out = interpolate(f - at, [8, 18], [1, 0], { ...clamp, easing: theme.ease.in });
    const len = r * 1.1 * p, ang = (360 / 14) * i + 8;
    return <div key={i} style={{ position: "absolute", left: x - 4, top: y, width: 8, height: len, borderRadius: 8,
      background: `linear-gradient(${C.primary}, transparent)`, transformOrigin: "50% 0%",
      transform: `rotate(${ang}deg) translateY(${r * 1.15}px)`, opacity: out * (f >= at ? 1 : 0) }} />;
  })}</>;
};

// ---------- the logo, drawn in SVG from its real geometry ----------
const Logo: React.FC<{ traceAng: number; topScale: number; topStretch: number; cenScale: number; ringOn: boolean; holeImg: number; breathe: number; shapeOp: number }> =
  ({ traceAng, topScale, topStretch, cenScale, ringOn, holeImg, breathe, shapeOp }) => {
  const circ = 2 * Math.PI * L.ringR;
  const drawn = Math.min(traceAng, 2 * Math.PI) / (2 * Math.PI);
  const a = traceAng; const dx = L.cx + L.orbitR * Math.sin(a), dy = L.cy - L.orbitR * Math.cos(a);
  const rot = (a * 180) / Math.PI;
  return (
    <svg viewBox={`0 0 ${L.w} ${L.h}`} width={L.w} height={L.h} style={{ overflow: "visible", filter: `drop-shadow(0 0 28px ${C.glow}) drop-shadow(0 0 90px ${C.glowSoft})`, transform: `scale(${breathe})` }}>
      <defs><clipPath id="hole"><circle cx={L.cx} cy={L.cy} r={L.ringR - L.ringW / 2 - 1} /></clipPath></defs>
      {holeImg > 0 && (
        <g clipPath="url(#hole)" opacity={holeImg}>
          <image href={staticFile("sphere.jpg")} x={L.cx - 700} y={L.cy - 1000} width={1400} height={2100} preserveAspectRatio="xMidYMid slice" />
        </g>
      )}
      <g opacity={shapeOp}>{ringOn && <circle cx={L.cx} cy={L.cy} r={L.ringR} fill="none" stroke={C.mark} strokeWidth={L.ringW}
        strokeDasharray={`${circ * drawn} ${circ}`} transform={`rotate(-90 ${L.cx} ${L.cy})`} strokeLinecap="butt" />}
      {cenScale > 0 && holeImg < 0.99 && <circle cx={L.cx} cy={L.cy} r={L.dotR * cenScale} fill={C.mark} opacity={1 - holeImg} />}
      {topScale > 0 && <ellipse cx={0} cy={0} rx={L.dotR * topScale / Math.sqrt(topStretch)} ry={L.dotR * topScale * topStretch}
        fill={C.mark} transform={`translate(${dx} ${dy}) rotate(${rot + 90})`} />}</g>
    </svg>
  );
};

export const OrizonIntro: React.FC = () => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig(); const { b, spb } = useBeats();
  const T_TOP = b(0), T_TR1 = b(6), T_CEN = b(8), T_P0 = b(12), T_HIT = b(16);

  // trace: snappy launch, carve, whip back, overshoot past top and settle (spring)
  const u = interpolate(f, [T_TOP + 2, T_TR1], [0, 1], { ...clamp, easing: theme.ease.trace });
  const settle = spring({ frame: f - T_TR1, fps, config: theme.spring.bouncy });
  const traceAng = f < T_TR1 ? 2 * Math.PI * u : 2 * Math.PI + 0.35 * (1 - settle) * Math.cos((f - T_TR1) / 2.2) * Math.exp(-(f - T_TR1) / 10);
  const vel = Math.abs(interpolate(f + 1, [T_TOP + 2, T_TR1], [0, 1], { ...clamp, easing: theme.ease.trace }) - u) * 2 * Math.PI;
  const topStretch = 1 + Math.min(0.85, vel * 9);
  const topScale = f < T_TOP - 6 ? 0 : f < T_TOP ? interpolate(f, [T_TOP - 6, T_TOP], [0.05, 0.12], { ...clamp, easing: theme.ease.in })
    : spring({ frame: f - T_TOP, fps, config: theme.spring.bouncy });
  const cenScale = f < T_CEN - 3 ? 0 : f < T_CEN ? 0.08 : spring({ frame: f - T_CEN, fps, config: theme.spring.bouncy });

  // beat pulses before the portal
  let breathe = 1;
  for (let k = 9; k < 12; k++) breathe += 0.045 * kick(f, b(k), 4);
  breathe += 0.012 * Math.sin(f / 6);

  // camera: zoom punches on each beat into the portal, whip on the last beat
  let zoom = 1;
  if (f >= T_P0) {
    const n = Math.min(3, Math.floor((f - T_P0) / spb)); const steps = [1, 1.6, 2.6, 4.2];
    const local = f - T_P0 - n * spb;
    if (n < 3) zoom = steps[n] + (steps[n + 1] - steps[n]) * spring({ frame: local, fps, config: theme.spring.punch });
    else zoom = 4.2 * Math.pow(18, interpolate(local, [0, spb], [0, 1], { ...clamp, easing: theme.ease.whip }));
  }
  const whipBlur = f >= T_P0 + 3 * spb && f < T_HIT ? interpolate(f, [T_P0 + 3 * spb, T_HIT], [0, 26], { ...clamp, easing: theme.ease.in }) : 0;
  const shake = 18 * kick(f, T_TOP, 4) + 12 * kick(f, T_TR1, 4) + 20 * kick(f, T_CEN, 4) + [12, 13, 14, 15].reduce((s, k) => s + 8 * kick(f, b(k), 3), 0);
  const sx = shake * Math.sin(f * 2.7), sy = shake * Math.cos(f * 3.3);
  const holeImg = interpolate(f, [T_P0 - 6, T_P0 + 2], [0, 1], { ...clamp, easing: theme.ease.out });
  const push = kick(f, T_TOP, 8) + 1.3 * kick(f, T_CEN, 8);

  // logo placement: centred, 600 px wide; the centre of the ring is the zoom origin
  const S = 600 / L.w; const cx = 540, cy = 880;
  const logoX = cx - L.cx * S, logoY = cy - L.cy * S;
  const after = f >= T_HIT;
  const land = spring({ frame: f - T_HIT, fps, config: theme.spring.smooth });
  const flash = kick(f, T_HIT, 5);
  const pop = Math.max(0.22 * kick(f, T_TOP, 2.5), 0.26 * kick(f, T_CEN, 2.5));
  const logoFade = interpolate(zoom, [3, 9], [1, 0], { ...clamp, easing: theme.ease.out });

  return (
    <AbsoluteFill style={{ background: C.bgDeep, overflow: "hidden" }}>
      <Audio src={staticFile("track.mp3")} />
      {!after && <AbsoluteFill style={{ transform: `translate(${sx}px, ${sy}px) scale(${Math.min(zoom, 3)})`, transformOrigin: `${cx}px ${cy}px` }}>
        <BgMesh push={push} /><Dust push={push} />
      </AbsoluteFill>}
      {!after && (
        <AbsoluteFill style={{ transform: `translate(${sx}px, ${sy}px) scale(${zoom})`, transformOrigin: `${cx}px ${cy}px`, filter: whipBlur > 0 ? `blur(${whipBlur * 0.25}px)` : undefined }}>
          <div style={{ position: "absolute", left: logoX, top: logoY, transform: `scale(${S})`, transformOrigin: "0 0" }}>
            <Trail layers={6} lagInFrames={0.6} trailOpacity={0.9}>
              <Logo traceAng={f < T_TOP ? 0 : traceAng} topScale={topScale} topStretch={f < T_TR1 ? topStretch : 1} cenScale={cenScale}
                ringOn={f > T_TOP + 2} holeImg={holeImg} breathe={breathe} shapeOp={logoFade} />
            </Trail>
          </div>
          <Shockwaves at={T_TOP} x={cx} y={cy - L.orbitR * S} r={L.dotR * S} n={2} />
          <Rays at={T_TOP} x={cx} y={cy - L.orbitR * S} r={L.dotR * S} />
          <Shockwaves at={T_TR1} x={cx} y={cy - L.orbitR * S} r={L.dotR * S} n={1} />
          <Shockwaves at={T_CEN} x={cx} y={cy} r={L.dotR * S} n={3} />
          <Rays at={T_CEN} x={cx} y={cy} r={L.dotR * S} />
        </AbsoluteFill>
      )}
      {after && (
        <AbsoluteFill style={{ transform: `translate(${sx * 0.6}px, ${sy * 0.6}px) scale(${interpolate(land, [0, 1], [1.25, 1.04]) + 0.02 * interpolate(f, [T_HIT, 300], [0, 1], { ...clamp, easing: theme.ease.inOut })})` }}>
          <Img src={staticFile("sphere.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
        </AbsoluteFill>
      )}
      <Grade />
      <AbsoluteFill style={{ background: "#fff", opacity: flash }} />
      <AbsoluteFill style={{ background: `radial-gradient(circle at ${cx}px ${cy}px, ${C.primary}, transparent 55%)`, opacity: pop, mixBlendMode: "screen" }} />
      <Grain /><Vignette />
    </AbsoluteFill>
  );
};
