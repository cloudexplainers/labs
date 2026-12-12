import { Composition } from "remotion";
import { Chart } from "./Chart";

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="Chart"
      component={Chart}
      durationInFrames={150}
      fps={30}
      width={1920}
      height={1080}
      defaultProps={{ suite: "api-tests", passed: 412,
        failed: 3, skipped: 12 }}
    />
  );
};
