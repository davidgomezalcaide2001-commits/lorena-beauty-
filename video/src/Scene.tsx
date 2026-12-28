import type React from "react";
import {
  AbsoluteFill,
  interpolate,
  Sequence,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

const Exit: React.FC<{
  readonly children: React.ReactNode;
  readonly top: number;
  readonly hold?: boolean;
}> = ({ children, top, hold }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  return (
    <AbsoluteFill
      style={{
        top,
        paddingLeft: 90,
        paddingRight: 90,
        fontFamily: "Fraunces",
        wordSpacing: "0.08em",
        fontVariationSettings: '"SOFT" 100, "WONK" 1, "opsz" 144',
        opacity: hold
          ? 1
          : interpolate(
              frame,
              [durationInFrames - 7, durationInFrames - 1],
              [1, 0],
              { extrapolateLeft: "clamp", extrapolateRight: "clamp" },
            ),
      }}
    >
      {children}
    </AbsoluteFill>
  );
};

/** Bloque de texto con entrada propia y salida corta antes de la siguiente ola. */
export const Scene: React.FC<{
  readonly children: React.ReactNode;
  readonly name: string;
  readonly from: number;
  readonly durationInFrames: number;
  readonly top: number;
  readonly hold?: boolean;
}> = ({ children, name, from, durationInFrames, top, hold }) => (
  <Sequence name={name} from={from} durationInFrames={durationInFrames}>
    <Exit top={top} hold={hold}>
      {children}
    </Exit>
  </Sequence>
);
