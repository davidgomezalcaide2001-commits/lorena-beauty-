import type React from "react";
import {
  Easing,
  Interactive,
  interpolate,
  useCurrentFrame,
  type InteractivitySchema,
} from "remotion";

const LineInner: React.FC<{
  readonly children: React.ReactNode;
  readonly delay: number;
  readonly style?: React.CSSProperties;
}> = ({ children, delay, style }) => {
  const frame = useCurrentFrame();
  return (
    <div
      style={{
        overflow: "hidden",
        // Deja sitio a tildes y descendentes dentro de la máscara
        padding: "0.16em 0.12em 0.24em",
        margin: "-0.16em -0.12em -0.24em",
        ...style,
      }}
    >
      <div
        style={{
          translate: interpolate(
            frame,
            [delay, delay + 18],
            ["0px 130%", "0px 0%"],
            {
              extrapolateLeft: "clamp",
              extrapolateRight: "clamp",
              easing: Easing.bezier(0.16, 1, 0.3, 1),
            },
          ),
        }}
      >
        {children}
      </div>
    </div>
  );
};

/** Línea de texto que emerge desde abajo. Texto, estilo y retraso editables en Studio. */
export const Line = Interactive.create({
  Component: LineInner,
  layout: "none",
  schema: {
    ...Interactive.textSchema,
    ...Interactive.childrenSchema,
    delay: {
      type: "number",
      default: 0,
      min: 0,
      step: 1,
      description: "Retraso (fotogramas)",
      hiddenFromList: false,
      keyframable: false,
    },
  } as const satisfies InteractivitySchema,
});
