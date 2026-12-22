import { Composition, staticFile } from "remotion";
import { Legenda, legendaMeta } from "./Legenda";

export const RemotionRoot: React.FC = () => (
  <Composition id="Legenda" component={Legenda} fps={30} width={1080} height={1920}
    durationInFrames={300} defaultProps={{ video: "video.mp4", props: "props.json" }}
    calculateMetadata={legendaMeta} />
);
