"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { Shield, Terminal, Cpu } from "lucide-react";

export default function HomePage() {
  const router = useRouter();
  const [username, setUsername] = useState("");
  const [scenario, setScenario] = useState("webserver_hack");

  const handleStart = () => {
    const name = username.trim() || `学员${Math.random().toString(36).slice(2, 6)}`;
    router.push(`/training/new?username=${encodeURIComponent(name)}&scenario=${scenario}`);
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-gradient-to-br from-[#0d1117] via-[#161b22] to-[#0d1117]">
      <div className="w-full max-w-md space-y-8 rounded-xl border border-[#30363d] bg-[#161b22] p-8 shadow-2xl">
        {/* Logo 区域 */}
        <div className="text-center">
          <div className="mx-auto mb-4 flex h-16 w-16 items-center justify-center rounded-full bg-[#21262d] ring-1 ring-[#30363d]">
            <Shield className="h-8 w-8 text-[#58a6ff]" />
          </div>
          <h1 className="text-2xl font-bold text-[#c9d1d9]">
            Linux 安全攻防实训平台
          </h1>
          <p className="mt-2 text-sm text-[#8b949e]">
            AI 驱动的沉浸式安全事件应急响应训练
          </p>
        </div>

        {/* 输入表单 */}
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-[#c9d1d9]">
              学员名称
            </label>
            <input
              type="text"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              placeholder="输入你的名字（可选）"
              className="mt-1 block w-full rounded-md border border-[#30363d] bg-[#0d1117] px-3 py-2 text-sm text-[#c9d1d9] placeholder-[#484f58] focus:border-[#58a6ff] focus:outline-none focus:ring-1 focus:ring-[#58a6ff]"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-[#c9d1d9]">
              训练场景
            </label>
            <select
              value={scenario}
              onChange={(e) => setScenario(e.target.value)}
              className="mt-1 block w-full rounded-md border border-[#30363d] bg-[#0d1117] px-3 py-2 text-sm text-[#c9d1d9] focus:border-[#58a6ff] focus:outline-none focus:ring-1 focus:ring-[#58a6ff]"
            >
              <option value="webserver_hack">Web 服务器被黑事件</option>
              <option value="ransomware">
                勒索软件攻击
              </option>
              <option value="data_breach">
                数据泄露事件
              </option>
            </select>
          </div>

          {/* 场景信息 */}
          <div className="rounded-lg border border-[#30363d] bg-[#21262d] p-3">
            <div className="flex items-center gap-2 text-sm text-[#8b949e]">
              <Terminal className="h-4 w-4" />
              <span>2 小时限时挑战</span>
            </div>
            <div className="flex items-center gap-2 text-sm text-[#8b949e]">
              <Cpu className="h-4 w-4" />
              <span>AI 驱动 NPC 交互</span>
            </div>
          </div>

          <button
            onClick={handleStart}
            className="w-full rounded-md bg-[#238636] px-4 py-2 text-sm font-medium text-white hover:bg-[#2ea043] focus:outline-none focus:ring-2 focus:ring-[#238636] focus:ring-offset-2 focus:ring-offset-[#161b22] transition-colors"
          >
            开始训练
          </button>
        </div>
      </div>
    </div>
  );
}