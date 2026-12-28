import type React from "react";
import {
  Easing,
  interpolate,
  interpolateColors,
  random,
  useCurrentFrame,
} from "remotion";

/**
 * Las mismas 72 hebras durante todo el vídeo. Cada "figura" dice dónde está
 * el punto s (0..1) de la hebra k; entre figuras se interpola punto a punto.
 */
const COUNT = 72;
const POINTS = 150;
const TAU = Math.PI * 2;

type Point = [number, number];
type Figure = (k: number, s: number, t: number) => Point;
type Look = {
  figure: Figure;
  root: string[];
  tip: string[];
  width: number;
  band?: number;
};

const mix = (a: number, b: number, p: number) => a + (b - a) * p;
const r = (seed: string, k: number) => random(`${seed}-${k}`);

// Rizo indomable: bucles sueltos, cada uno a su aire
const wild: Figure = (k, s, t) => {
  const size = mix(26, 92, r("size", k));
  const turns = mix(5, 10, r("turns", k));
  const a =
    TAU * (turns * s + r("phase", k)) + t * mix(-0.9, 0.9, r("spin", k));
  const swell = 0.55 + 0.45 * Math.sin(TAU * (s * 1.7 + r("swell", k)) + t);
  const drift =
    Math.sin(
      TAU * (s * mix(0.5, 1.4, r("freq", k)) + r("drift", k)) + t * 0.7,
    ) * 95;
  return [
    mix(-140, 1220, s) + Math.cos(a) * size * swell,
    mix(860, 1850, k / COUNT) + drift + Math.sin(a) * size * swell,
  ];
};

const sea = (row: number, s: number, t: number, top: number): Point => {
  const amp = mix(20, 46, row);
  return [
    mix(-60, 1140, s),
    mix(top, 1960, row) +
      Math.sin(TAU * (s * 1.25 + row * 0.55) - t * 1.3) * amp +
      Math.sin(TAU * (s * 2.3 - row * 0.4) - t * 0.8) * amp * 0.3,
  ];
};

// La ola: un mechón que sube, rompe y se enrolla sobre sí mismo
const wave: Figure = (k, s, t) => {
  if (k % 4 === 0) return sea(k / COUNT, s, t, 1560);
  const u = k / COUNT;
  const radius = mix(400, 120, u);
  const cx = 610;
  const cy = 1130 + Math.sin(t * 1.2) * 10;
  const split = 0.42;
  if (s < split) {
    const p = s / split;
    const q = 1 - p;
    const from: Point = [-90, mix(1500, 1880, u)];
    const c1: Point = [mix(80, 260, u), mix(1530, 1860, u)];
    const c2: Point = [cx - radius, cy + mix(260, 480, u)];
    const to: Point = [cx - radius, cy];
    const at = (i: 0 | 1) =>
      q ** 3 * from[i] +
      3 * q * q * p * c1[i] +
      3 * q * p * p * c2[i] +
      p ** 3 * to[i];
    return [at(0), at(1)];
  }
  const p = (s - split) / (1 - split);
  const angle =
    Math.PI + p * (mix(4.1, 6.6, r("curl", k)) + Math.sin(t * 1.1 + u) * 0.16);
  const rad = radius * (1 - 0.6 * p);
  return [cx + Math.cos(angle) * rad, cy + Math.sin(angle) * rad];
};

// Color: melena suelta con degradado de raíz a puntas
const balayage: Figure = (k, s, t) => {
  const u = (k + 0.5) / COUNT;
  const spread = mix(0.8, 1.04, s);
  return [
    540 +
      (u - 0.5) * 960 * spread +
      Math.sin(TAU * (s * 1.1 + u * 0.35) - t * 1.4) * 44 * s +
      (r("fly", k) - 0.5) * 26 * s,
    mix(760, 1840 + r("len", k) * 170, s),
  ];
};

// Rizos definidos: ocho tirabuzones
const ringlets: Figure = (k, s, t) => {
  const lock = k % 8;
  const strand = Math.floor(k / 8) / 9;
  const a = TAU * (s * 5.5 + lock * 0.37) + strand * 0.75 + t * 1.1;
  const open = Math.min(1, s * 5);
  return [
    124 +
      lock * 119 +
      Math.cos(a) * 50 * open +
      Math.sin(s * 3 + t + lock) * 14 * s,
    mix(760, 1780 + (lock % 3) * 70, s) + Math.sin(a) * 58 * open,
  ];
};

// Tratamientos: una cinta lisa que entra por la derecha y cae
const silk: Figure = (k, s, t) => {
  const u = (k + 0.5) / COUNT - 0.5;
  const sway = Math.sin(t * 1.3) * 26;
  const x = [1260, 560, 60 + sway, 640 - sway];
  const y = [960, 660, 1330, 2060];
  const q = 1 - s;
  const at = (v: number[]) =>
    q ** 3 * v[0] + 3 * q * q * s * v[1] + 3 * q * s * s * v[2] + s ** 3 * v[3];
  const slope = (v: number[]) =>
    q * q * (v[1] - v[0]) + 2 * q * s * (v[2] - v[1]) + s * s * (v[3] - v[2]);
  const dx = slope(x);
  const dy = slope(y);
  const len = Math.hypot(dx, dy);
  const width = mix(300, 520, s) * u;
  return [at(x) + (dy / len) * width, at(y) - (dx / len) * width];
};

// Cejas: 52 pelos dibujan la ceja y 20 el párpado con sus pestañas
const brow: Figure = (k, s, t) => {
  const settle = Math.sin(t * 1.5 + k) * 1.5;
  if (k < 52) {
    const u = k / 51;
    const x = mix(170, 890, u);
    const y = 1080 - Math.sin(Math.PI * u ** 0.72) * 150 + u * 50;
    const thick = mix(92, 14, u ** 1.4);
    const lane = (k % 3) / 2 - 0.5;
    const lean = mix(0.35, 1.15, Math.min(1, u * 1.5));
    const len = mix(118, 74, u);
    return [
      x + Math.sin(lean) * len * s,
      y +
        lane * thick * 0.6 +
        40 -
        Math.cos(lean) * len * s +
        34 * s * s +
        settle,
    ];
  }
  const lid = (u: number): Point => [
    mix(230, 850, u),
    1330 + Math.sin(Math.PI * u) * 120,
  ];
  if (k < 55) {
    const p = lid(s);
    return [p[0], p[1] + (k - 53) * 3];
  }
  const u = mix(0.08, 0.97, (k - 55) / 16);
  const base = lid(u);
  const fan = (u - 0.45) * 1.7;
  const len = mix(70, 112, Math.sin(Math.PI * u));
  return [
    base[0] + Math.sin(fan) * len * s + fan * 22 * s * s,
    base[1] + Math.cos(fan) * len * s - 16 * s * s + settle,
  ];
};

// Reseñas: hebras concéntricas en forma de estrella
const star: Figure = (k, s, t) => {
  const scale =
    mix(1, 0.64, Math.floor(k / 3) / 23) *
    (1 + Math.sin(t * 1.6 - k * 0.05) * 0.012);
  const a = s * TAU;
  const point = (0.5 + 0.5 * Math.cos(5 * a)) ** 1.5;
  const rad = mix(318, 500, point) * scale;
  const turn = a - Math.PI / 2 + Math.sin(t * 0.8) * 0.03;
  return [540 + Math.cos(turn) * rad, 850 + Math.sin(turn) * rad];
};

const calm: Figure = (k, s, t) => sea(k / COUNT, s, t, 1500);

const LOOKS: { at: number; look: Look }[] = [
  {
    at: 0,
    look: {
      figure: wild,
      root: ["#3a1710", "#f3e4cc", "#5a2415", "#e2a94b"],
      tip: ["#3a1710", "#f3e4cc", "#5a2415", "#e2a94b"],
      width: 6,
    },
  },
  {
    at: 108,
    look: {
      figure: wave,
      root: ["#4f9a93", "#f3e4cc", "#d9a441", "#8fc4b7"],
      tip: ["#2f7a76", "#e9d3b0", "#c97f45", "#5fa8a0"],
      width: 6,
      band: 7,
    },
  },
  {
    at: 216,
    look: {
      figure: balayage,
      root: ["#2c140e", "#3b1a11", "#4a2215", "#2c140e"],
      tip: ["#d9a441", "#c4622f", "#e6bd6c", "#b5502f"],
      width: 8,
    },
  },
  {
    at: 270,
    look: {
      figure: ringlets,
      root: ["#f3e4cc", "#3a1710", "#e8b85c", "#f3e4cc"],
      tip: ["#f3e4cc", "#3a1710", "#e8b85c", "#f3e4cc"],
      width: 5,
    },
  },
  {
    at: 324,
    look: {
      figure: silk,
      root: ["#d9a441", "#e6bd6c", "#c98a3c", "#f3e4cc"],
      tip: ["#c4622f", "#d9a441", "#a94c2a", "#e6bd6c"],
      width: 7,
    },
  },
  {
    at: 378,
    look: {
      figure: brow,
      root: ["#2c140e", "#3b1a11", "#4a2215", "#2c140e"],
      tip: ["#3b1a11", "#4a2215", "#5a2b1a", "#3b1a11"],
      width: 9,
    },
  },
  {
    at: 432,
    look: {
      figure: star,
      root: ["#f3e4cc", "#e8b85c", "#f0cf8a", "#e8b85c"],
      tip: ["#e8b85c", "#f3e4cc", "#e8b85c", "#f0cf8a"],
      width: 4.5,
      band: 3,
    },
  },
  {
    at: 540,
    look: {
      figure: calm,
      root: ["#2f7a76", "#4f9a93", "#d9a441", "#1f625f"],
      tip: ["#4f9a93", "#2f7a76", "#e6bd6c", "#2f7a76"],
      width: 5,
    },
  },
];

const MORPH = 24;

export const Strands: React.FC = () => {
  const frame = useCurrentFrame();
  const t = frame / 30;

  return (
    <svg
      width={1080}
      height={1920}
      viewBox="0 0 1080 1920"
      style={{ position: "absolute", inset: 0 }}
    >
      {new Array(COUNT).fill(0).map((_, k) => {
        // Cada hebra sale con un pequeño retraso: el cambio recorre la melena
        const lag = r("lag", k) * 8 - 8;
        let index = 0;
        LOOKS.forEach(({ at }, i) => {
          if (i > 0 && frame >= at + lag) index = i;
        });
        const next = LOOKS[index].look;
        const prev = LOOKS[Math.max(0, index - 1)].look;
        const p =
          index === 0
            ? 1
            : interpolate(frame - LOOKS[index].at - lag, [0, MORPH], [0, 1], {
                extrapolateRight: "clamp",
                easing: Easing.bezier(0.6, 0, 0.12, 1),
              });

        let d = "";
        for (let i = 0; i < POINTS; i++) {
          const s = i / (POINTS - 1);
          const b = next.figure(k, s, t);
          const a = p < 1 ? prev.figure(k, s, t) : b;
          d += `${i ? "L" : "M"}${mix(a[0], b[0], p).toFixed(1)} ${mix(a[1], b[1], p).toFixed(1)}`;
        }
        const from = Math.floor(k / (prev.band ?? 1)) % 4;
        const to = Math.floor(k / (next.band ?? 1)) % 4;
        const root = interpolateColors(
          p,
          [0, 1],
          [prev.root[from], next.root[to]],
        );
        const tip = interpolateColors(
          p,
          [0, 1],
          [prev.tip[from], next.tip[to]],
        );
        return (
          <g key={k}>
            <linearGradient
              id={`hebra-${k}`}
              gradientUnits="userSpaceOnUse"
              x1={0}
              y1={900}
              x2={0}
              y2={1700}
            >
              <stop offset="0" stopColor={root} />
              <stop offset="1" stopColor={tip} />
            </linearGradient>
            <path
              d={d}
              fill="none"
              stroke={`url(#hebra-${k})`}
              strokeWidth={mix(prev.width, next.width, p)}
              strokeLinecap="round"
              strokeLinejoin="round"
            />
          </g>
        );
      })}
    </svg>
  );
};
