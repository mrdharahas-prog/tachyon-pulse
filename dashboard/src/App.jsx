import { useEffect, useRef, useState } from "react";
import * as d3 from "d3";
import * as d3FlameGraph from "d3-flame-graph";
import "./d3-flamegraph.css";

const flamegraph = d3FlameGraph.flamegraph || d3FlameGraph.default;

export default function App() {
  const chartRef = useRef(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetch("/block.json")
      .then((res) => {
        if (!res.ok) throw new Error(`Failed to load sample.json (${res.status})`);
        return res.json();
      })
      .then((data) => {
        if (!chartRef.current) return;
        chartRef.current.innerHTML = "";

        const width = Math.max(chartRef.current.clientWidth || 960, 640);
        const chart = flamegraph()
          .width(width)
          .cellHeight(24)
          .transitionDuration(250)
          .minFrameSize(2)
          .selfValue(false);

        d3.select(chartRef.current).datum(data).call(chart);
      })
      .catch((err) => setError(err.message));
  }, []);

  return (
    <div style={{ padding: "24px", fontFamily: "system-ui, sans-serif" }}>
      <h1>TachyonPulse — Flamegraph UI</h1>
      <p style={{ color: "#8b949e", marginTop: "-10px" }}>
        Loaded capture: <code>block.json</code> — Hover over any frame to inspect function name and sample share. Click to zoom in.
      </p>
      {error && <p style={{ color: "crimson" }}>{error}</p>}
      <div ref={chartRef} style={{ width: "100%", marginTop: "16px" }} />
    </div>
  );
}