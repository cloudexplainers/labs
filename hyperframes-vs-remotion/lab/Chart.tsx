import {
  AbsoluteFill, Easing, interpolate, useCurrentFrame,
} from "remotion";

export type ChartProps = {
  suite: string;
  passed: number;
  failed: number;
  skipped: number;
};

const keys = ["passed", "failed", "skipped"] as const;
const colors = ["#4ade80", "#f87171", "#94a3b8"];
const ease = { easing: Easing.out(Easing.quad),
  extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

export const Chart: React.FC<ChartProps> = (props) => {
  const frame = useCurrentFrame();
  const max = Math.max(props.passed, props.failed, props.skipped);
  const total = props.passed + props.failed + props.skipped;
  const pct = interpolate(frame, [30, 90],
    [0, (100 * props.passed) / total], ease);
  return (
    <AbsoluteFill style={{ background: "#0f172a", color: "#fff",
      fontFamily: "Helvetica", padding: "140px 160px" }}>
      <h1 style={{ fontSize: 96, margin: 0 }}>{props.suite}</h1>
      <div style={{ fontSize: 200, fontWeight: 900 }}>
        {pct.toFixed(1)}%
      </div>
      {keys.map((k, i) => {
        const grow = interpolate(frame,
          [30 + i * 9, 60 + i * 9], [0, 1], ease);
        return (
          <div key={k} style={{ fontSize: 48, marginTop: 28 }}>
            <div style={{ height: 28, marginBottom: 8,
              background: colors[i], width: (1600 * props[k]) / max,
              transform: `scaleX(${grow})`,
              transformOrigin: "left" }} />
            {k} {props[k]}
          </div>
        );
      })}
    </AbsoluteFill>
  );
};
