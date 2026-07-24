"use client";

import { useEffect, useState } from "react";
import { Cpu, HardDrive, Activity, Network } from "lucide-react";

interface DashboardProps {
  data: {
    cpu_usage: number;
    memory_usage: number;
    memory_limit?: number;
    process_count: number;
    network_connections: number;
  } | null;
}

function Gauge({ value, label, icon, color, unit = "%" }: {
  value: number;
  label: string;
  icon: React.ReactNode;
  color: string;
  unit?: string;
}) {
  const clampedValue = Math.min(100, Math.max(0, value));
  return (
    <div className="flex items-center gap-3 rounded-lg border border-[#30363d] bg-[#21262d] p-3">
      <div className={`${color}`}>{icon}</div>
      <div className="flex-1 min-w-0">
        <div className="flex items-center justify-between">
          <span className="text-xs text-[#8b949e]">{label}</span>
          <span className="text-xs font-mono text-[#c9d1d9]">
            {typeof value === "number" ? `${value.toFixed(1)}${unit}` : value}
          </span>
        </div>
        <div className="mt-1 h-1.5 w-full overflow-hidden rounded-full bg-[#30363d]">
          <div
            className={`h-full rounded-full transition-all duration-500 ${
              clampedValue > 80 ? "bg-[#f85149]" : clampedValue > 60 ? "bg-[#d29922]" : "bg-[#3fb950]"
            }`}
            style={{ width: `${clampedValue}%` }}
          />
        </div>
      </div>
    </div>
  );
}

function StatBlock({ value, label, icon, color }: {
  value: string | number;
  label: string;
  icon: React.ReactNode;
  color: string;
}) {
  return (
    <div className="flex items-center justify-between rounded-lg border border-[#30363d] bg-[#21262d] p-3">
      <div className="flex items-center gap-2">
        <div className={color}>{icon}</div>
        <span className="text-xs text-[#8b949e]">{label}</span>
      </div>
      <span className="text-sm font-mono text-[#c9d1d9]">{value}</span>
    </div>
  );
}

export default function Dashboard({ data }: DashboardProps) {
  if (!data) {
    return (
      <div className="rounded-lg border border-[#30363d] bg-[#161b22] p-4">
        <div className="flex items-center gap-2 text-sm text-[#8b949e]">
          <Activity className="h-4 w-4" />
          <span>等待沙箱状态...</span>
        </div>
      </div>
    );
  }

  // 计算内存使用率百分比
  const memLimit = data.memory_limit || 2048;
  const memPercent = (data.memory_usage / memLimit) * 100;

  return (
    <div className="flex flex-col gap-3">
      <Gauge
        value={data.cpu_usage}
        label="CPU"
        icon={<Cpu className="h-4 w-4" />}
        color="text-[#58a6ff]"
      />
      <Gauge
        value={memPercent}
        label="内存"
        icon={<HardDrive className="h-4 w-4" />}
        color="text-[#bc8cff]"
        unit="%"
      />
      <StatBlock
        value={data.process_count}
        label="进程数"
        icon={<Activity className="h-4 w-4" />}
        color="text-[#3fb950]"
      />
      <StatBlock
        value={data.network_connections}
        label="网络连接"
        icon={<Network className="h-4 w-4" />}
        color="text-[#d29922]"
      />
    </div>
  );
}