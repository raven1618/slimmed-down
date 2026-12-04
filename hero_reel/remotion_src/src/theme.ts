// theme.ts — Orizon AI Studio. Navy + white from the logo, one electric accent.
import { Easing } from "remotion";
export const theme = {
  colors: {
    bg: "#1A2F40", bgDeep: "#0B1722", bgLift: "#24425A",
    mark: "#FAFAF8", primary: "#3EE0FF", glow: "rgba(62,224,255,0.55)", glowSoft: "rgba(62,224,255,0.18)",
  },
  ease: {
    out: Easing.bezier(0.16, 1, 0.3, 1), inOut: Easing.bezier(0.83, 0, 0.17, 1), in: Easing.bezier(0.7, 0, 0.84, 0),
    whip: Easing.bezier(0.6, 0, 0.9, 0.4), trace: Easing.bezier(0.55, 0, 0.25, 1),
  },
  spring: {
    snappy: { damping: 14, stiffness: 160, mass: 0.6 }, smooth: { damping: 20, stiffness: 90, mass: 1 },
    bouncy: { damping: 9, stiffness: 190, mass: 0.7 }, punch: { damping: 12, stiffness: 260, mass: 0.5 },
  },
  // track: 143.55 BPM, first hit 1.70 s
  music: { bpm: 143.55, firstHit: 1.7 },
  // logo geometry (mark.png pixel space, 936 x 1003)
  logo: { w: 936, h: 1003, cx: 464, cy: 528.5, dotR: 150.5, ringR: 395, ringW: 152, orbitR: 378 },
} as const;
