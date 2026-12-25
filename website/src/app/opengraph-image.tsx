import { ImageResponse } from "next/og";

export const alt = "Creator Skill Generator. Turn real content into AI agent skills.";
export const size = { width: 1200, height: 630 };
export const contentType = "image/png";

export default function OpenGraphImage() {
  return new ImageResponse(
    (
      <div
        style={{
          width: "100%",
          height: "100%",
          display: "flex",
          flexDirection: "column",
          justifyContent: "space-between",
          padding: 80,
          background: "#ffffff",
          color: "#0d1221",
        }}
      >
        <div style={{ display: "flex", fontSize: 36 }}>Creator Skill Generator</div>
        <div style={{ display: "flex", flexDirection: "column", fontSize: 88, lineHeight: 1.05, letterSpacing: -3 }}>
          <span>Turn real content into</span>
          <span style={{ color: "#f75c30" }}>AI agent skills.</span>
        </div>
        <div style={{ display: "flex", fontSize: 30, color: "#37373d" }}>
          Works in Claude Code, Codex and other agents
        </div>
      </div>
    ),
    size,
  );
}
