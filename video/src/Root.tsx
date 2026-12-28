import { Composition } from "remotion";
import { LorenaPromo } from "./LorenaPromo";

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="LorenaPromo"
      component={LorenaPromo}
      durationInFrames={702}
      fps={30}
      width={1080}
      height={1920}
    />
  );
};
