"use client";

import { Circle } from "lucide-react";

interface SandboxStatusProps {
  containerRunning: boolean;
  containerId?: string;
}

export default function SandboxStatus({ containerRunning, containerId }: SandboxStatusProps) {
  return (
    <div className="flex items-center gap-2 text-xs">
      <Circle
        className={`h-2 w-2 ${containerRunning ? "text-[#3fb950]" : "text-[#f85149]"}`}
        fill={containerRunning ? "#3fb950" : "#f85149"}
      />
      <span className="text-[#8b949e]">
        {containerRunning ? "沙箱运行中" : "沙箱已停止"}
      </span>
      {containerId && (
        <span className="text-[#484f58]">({containerId.slice(0, 12)})</span>
      )}
    </div>
  );
}