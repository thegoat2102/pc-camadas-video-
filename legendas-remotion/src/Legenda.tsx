// Legenda palavra por palavra do PC em Camadas, por cima do vídeo 3D (já renderizado sem legenda).
// props.json: { dur, width, height, y, groups: [{t0, t1, words: [{s, a, b, kw}]}] }
import { AbsoluteFill, OffthreadVideo, staticFile, useCurrentFrame, useVideoConfig, spring, continueRender, delayRender, CalculateMetadataFunction } from "remotion";
import { useEffect, useState } from "react";

type W = { s: string; a: number; b: number; kw: boolean };
type G = { t0: number; t1: number; y?: number; words: W[] };
type Data = { dur: number; width: number; height: number; y: number; groups: G[] };
type Props = { video: string; props: string };

export const legendaMeta: CalculateMetadataFunction<Props> = async ({ props }) => {
  const d: Data = await (await fetch(staticFile(props.props))).json();
  return { durationInFrames: Math.ceil(d.dur * 30), width: d.width, height: d.height, props };
};

const YEL = "#FFD21F", INK = "#1E1A18";

export const Legenda: React.FC<Props> = ({ video, props }) => {
  const frame = useCurrentFrame(), { fps } = useVideoConfig(), t = frame / fps;
  const [data, setData] = useState<Data | null>(null);
  const [h] = useState(() => delayRender("dados e fonte"));
  useEffect(() => {
    (async () => {
      const f = new FontFace("InterB", `url(${staticFile("fonts/Inter-Bold.otf")})`);
      await f.load(); document.fonts.add(f);
      setData(await (await fetch(staticFile(props))).json());
      continueRender(h);
    })();
  }, [h, props]);
  const gp = data?.groups.find(g => t >= g.t0 && t < g.t1);
  const pop = gp ? spring({ frame: frame - Math.round(gp.t0 * fps), fps, config: { damping: 14, stiffness: 220 } }) : 0;
  return (
    <AbsoluteFill>
      <OffthreadVideo src={staticFile(video)} muted />
      {gp && data && (
        <div style={{ position: "absolute", top: gp.y ?? data.y, left: 60, right: 60, display: "flex", flexWrap: "wrap", justifyContent: "center", columnGap: 36, rowGap: 0,
          transform: `translateY(-50%) scale(${0.85 + 0.15 * pop})`, opacity: Math.min(1, pop * 1.5) }}>
          {gp.words.map((w, i) => {
            const nx = gp.words[i + 1];
            const on = t >= w.a - 0.03 && t < Math.min(w.b + 0.05, nx ? nx.a - 0.03 : 1e9);
            return <span key={i} style={{ fontFamily: "InterB", fontSize: 84, lineHeight: 1.1, textTransform: "uppercase",
              color: w.kw || on ? YEL : "#FFFFFF", WebkitTextStroke: `10px ${INK}`, paintOrder: "stroke fill",
              textShadow: "0 6px 0 rgba(0,0,0,.35)", display: "inline-block", padding: "0 4px", transform: on ? "scale(1.1)" : "none" }}>{w.s}</span>;
          })}
        </div>
      )}
    </AbsoluteFill>
  );
};
