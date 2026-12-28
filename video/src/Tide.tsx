import type React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";

const TIDES = [
  { at: 108, color: "#0d3638" },
  { at: 216, color: "#f0dfc4" },
  { at: 270, color: "#b04c2b" },
  { at: 324, color: "#0d3638" },
  { at: 378, color: "#f0dfc4" },
  { at: 432, color: "#a84526" },
  { at: 540, color: "#0d3638" },
];

/** Cada cambio de fondo entra como una ola que sube por la pantalla. */
export const Tide: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{ backgroundColor: "#b04c2b" }}>
      <svg width={1080} height={1920} viewBox="0 0 1080 1920">
        {TIDES.map(({ at, color }) => {
          if (frame < at - 10) return null;
          const y = interpolate(frame, [at - 10, at + 10], [2080, -160], {
            extrapolateRight: "clamp",
            easing: Easing.bezier(0.6, 0, 0.2, 1),
          });
          let d = "M0 1920";
          for (let x = 0; x <= 1080; x += 30) {
            d += `L${x} ${(y + Math.sin(x / 170 + frame / 5) * 70 + Math.sin(x / 75 - frame / 7) * 18).toFixed(1)}`;
          }
          return <path key={at} d={`${d}L1080 1920Z`} fill={color} />;
        })}
      </svg>
    </AbsoluteFill>
  );
};
