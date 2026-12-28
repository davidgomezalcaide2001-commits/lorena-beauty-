import type React from "react";
import { loadFont } from "@remotion/fonts";
import { Audio } from "@remotion/media";
import { AbsoluteFill, staticFile } from "remotion";
import { Line } from "./Line";
import { Scene } from "./Scene";
import { Strands } from "./Strands";
import { Tide } from "./Tide";

loadFont({
  family: "Fraunces",
  url: staticFile("fraunces-latin-full-normal.woff2"),
  weight: "100 900",
});
loadFont({
  family: "Fraunces",
  url: staticFile("fraunces-latin-full-italic.woff2"),
  weight: "100 900",
  style: "italic",
});
loadFont({
  family: "Work Sans",
  url: staticFile("work-sans-latin-wght-normal.woff2"),
  weight: "100 900",
});

// 100 ppm en compás de 3/4: un compás = 54 fotogramas, y cada corte cae en compás.
export const LorenaPromo: React.FC = () => (
  <AbsoluteFill>
    <Tide />
    <Strands />
    <Audio name="Guitarra y oleaje" src={staticFile("musica.mp3")} />

    <Scene
      name="Del rizo indomable"
      from={-14}
      durationInFrames={118}
      top={270}
    >
      <Line
        name="Del rizo"
        delay={0}
        style={{
          fontSize: 190,
          lineHeight: 0.98,
          fontWeight: 400,
          color: "#fbf1df",
          letterSpacing: "-0.03em",
        }}
      >
        Del rizo
      </Line>
      <Line
        name="indomable"
        delay={6}
        style={{
          fontSize: 190,
          lineHeight: 0.98,
          fontWeight: 400,
          color: "#fbf1df",
          letterSpacing: "-0.03em",
          fontStyle: "italic",
        }}
      >
        indomable
      </Line>
    </Scene>

    <Scene name="A la ola perfecta" from={114} durationInFrames={96} top={270}>
      <Line
        name="a la ola"
        delay={0}
        style={{
          fontSize: 190,
          lineHeight: 0.98,
          fontWeight: 400,
          color: "#fbf1df",
          letterSpacing: "-0.03em",
        }}
      >
        a la ola
      </Line>
      <Line
        name="perfecta"
        delay={6}
        style={{
          fontSize: 190,
          lineHeight: 0.98,
          fontWeight: 400,
          color: "#e8b85c",
          letterSpacing: "-0.03em",
          fontStyle: "italic",
        }}
      >
        perfecta.
      </Line>
    </Scene>

    <Scene name="Color y mechas" from={218} durationInFrames={48} top={300}>
      <Line
        name="Color"
        delay={0}
        style={{
          fontSize: 176,
          lineHeight: 1,
          fontWeight: 400,
          color: "#2c140e",
          letterSpacing: "-0.03em",
        }}
      >
        Color
      </Line>
      <Line
        name="y mechas"
        delay={4}
        style={{
          fontSize: 176,
          lineHeight: 1,
          fontWeight: 400,
          color: "#2c140e",
          letterSpacing: "-0.03em",
        }}
      >
        y mechas
      </Line>
    </Scene>

    <Scene
      name="Especialista en rizos"
      from={272}
      durationInFrames={48}
      top={300}
    >
      <Line
        name="Especialista"
        delay={0}
        style={{
          fontSize: 160,
          lineHeight: 1.08,
          fontWeight: 400,
          color: "#fbf1df",
          letterSpacing: "-0.03em",
        }}
      >
        Especialista
      </Line>
      <Line
        name="en rizos"
        delay={4}
        style={{
          fontSize: 160,
          lineHeight: 1.08,
          fontWeight: 400,
          color: "#fbf1df",
          letterSpacing: "-0.03em",
        }}
      >
        en rizos
      </Line>
    </Scene>

    <Scene
      name="Tratamientos capilares"
      from={326}
      durationInFrames={48}
      top={300}
    >
      <Line
        name="Tratamientos"
        delay={0}
        style={{
          fontSize: 150,
          lineHeight: 1.12,
          fontWeight: 400,
          color: "#fbf1df",
          letterSpacing: "-0.03em",
        }}
      >
        Tratamientos
      </Line>
      <Line
        name="capilares"
        delay={4}
        style={{
          fontSize: 150,
          lineHeight: 1.12,
          fontWeight: 400,
          color: "#fbf1df",
          letterSpacing: "-0.03em",
        }}
      >
        capilares
      </Line>
    </Scene>

    <Scene
      name="Cejas y microblading"
      from={380}
      durationInFrames={48}
      top={300}
    >
      <Line
        name="Cejas y"
        delay={0}
        style={{
          fontSize: 150,
          lineHeight: 1.12,
          fontWeight: 400,
          color: "#2c140e",
          letterSpacing: "-0.03em",
        }}
      >
        Cejas y
      </Line>
      <Line
        name="microblading"
        delay={4}
        style={{
          fontSize: 150,
          lineHeight: 1.12,
          fontWeight: 400,
          color: "#2c140e",
          letterSpacing: "-0.03em",
        }}
      >
        microblading
      </Line>
    </Scene>

    <Scene name="Nota en Google" from={440} durationInFrames={94} top={700}>
      <Line
        name="4,9"
        delay={0}
        style={{
          fontSize: 270,
          lineHeight: 1,
          fontWeight: 400,
          color: "#fbf1df",
          letterSpacing: "-0.04em",
          textAlign: "center",
        }}
      >
        4,9
      </Line>
    </Scene>
    <Scene name="Reseñas" from={440} durationInFrames={94} top={1400}>
      <Line
        name="33 reseñas en Google"
        delay={10}
        style={{
          fontSize: 84,
          lineHeight: 1.15,
          fontWeight: 400,
          color: "#fbf1df",
          letterSpacing: "-0.02em",
          textAlign: "center",
        }}
      >
        33 reseñas en Google
      </Line>
    </Scene>

    <Scene name="Cierre" from={546} durationInFrames={156} top={290} hold>
      <Line
        name="Lorena"
        delay={0}
        style={{
          fontSize: 200,
          lineHeight: 0.96,
          fontWeight: 400,
          color: "#fbf1df",
          letterSpacing: "-0.03em",
        }}
      >
        Lorena
      </Line>
      <Line
        name="Sánchez"
        delay={4}
        style={{
          fontSize: 200,
          lineHeight: 0.96,
          fontWeight: 400,
          color: "#fbf1df",
          letterSpacing: "-0.03em",
        }}
      >
        Sánchez
      </Line>
      <Line
        name="Hair & Beauty"
        delay={9}
        style={{
          fontSize: 84,
          lineHeight: 1.4,
          fontWeight: 400,
          color: "#e8b85c",
          fontStyle: "italic",
        }}
      >
        {"Hair & Beauty"}
      </Line>
      <div style={{ height: 110 }} />
      <Line
        name="Pide tu cita"
        delay={20}
        style={{
          fontSize: 52,
          lineHeight: 1.3,
          fontWeight: 500,
          color: "#fbf1df",
          fontFamily: "Work Sans",
        }}
      >
        Pide tu cita
      </Line>
      <Line
        name="Teléfono"
        delay={24}
        style={{
          fontSize: 134,
          lineHeight: 1.1,
          fontWeight: 400,
          color: "#e8b85c",
          letterSpacing: "0em",
        }}
      >
        611 39 19 20
      </Line>
      <div style={{ height: 50 }} />
      <Line
        name="Dirección"
        delay={32}
        style={{
          fontSize: 46,
          lineHeight: 1.35,
          fontWeight: 400,
          color: "#fbf1df",
          fontFamily: "Work Sans",
        }}
      >
        Calle Rda., 24, Rincón de la Victoria
      </Line>
      <Line
        name="Horario"
        delay={36}
        style={{
          fontSize: 46,
          lineHeight: 1.35,
          fontWeight: 400,
          color: "#fbf1df",
          fontFamily: "Work Sans",
        }}
      >
        Lunes a viernes, de 9:00 a 14:00
      </Line>
    </Scene>
  </AbsoluteFill>
);
