"use client";

import { Shield, AlertTriangle, FileText, CheckCircle, HelpCircle } from "lucide-react";
import { SCENE_LABELS, SCENE_DESCRIPTIONS, type SceneType } from "@/types/scenario";

interface ScenarioPanelProps {
  currentScene: SceneType;
  npcMessages: Array<{ npc_type: string; message: string }>;
}

const sceneIcons: Record<SceneType, React.ReactNode> = {
  SCENE_INTRO: <Shield className="h-5 w-5 text-[#58a6ff]" />,
  SCENE_INSPECT: <AlertTriangle className="h-5 w-5 text-[#d29922]" />,
  SCENE_FORENSICS: <FileText className="h-5 w-5 text-[#bc8cff]" />,
  SCENE_HARDENING: <CheckCircle className="h-5 w-5 text-[#3fb950]" />,
  SCENE_CRISIS: <AlertTriangle className="h-5 w-5 text-[#f85149] animate-pulse" />,
  SCENE_REPORT: <FileText className="h-5 w-5 text-[#58a6ff]" />,
  SCENE_COMPLETE: <CheckCircle className="h-5 w-5 text-[#3fb950]" />,
};

const npcColors: Record<string, string> = {
  leader: "border-l-[#f85149]",
  colleague: "border-l-[#58a6ff]",
  media: "border-l-[#d29922]",
};

const npcLabels: Record<string, string> = {
  leader: "领导",
  colleague: "同事",
  media: "记者",
};

export default function ScenarioPanel({ currentScene, npcMessages }: ScenarioPanelProps) {
  return (
    <div className="flex h-full flex-col rounded-lg border border-[#30363d] bg-[#161b22]">
      {/* 场景标题 */}
      <div className="border-b border-[#30363d] p-4">
        <div className="flex items-center gap-2">
          {sceneIcons[currentScene]}
          <h2 className="text-sm font-semibold text-[#c9d1d9]">
            {SCENE_LABELS[currentScene]}
          </h2>
        </div>
        <p className="mt-2 text-xs leading-relaxed text-[#8b949e]">
          {SCENE_DESCRIPTIONS[currentScene]}
        </p>
      </div>

      {/* NPC 消息列表 */}
      <div className="flex-1 overflow-y-auto p-4 space-y-3">
        {npcMessages.length === 0 && (
          <div className="flex h-full items-center justify-center">
            <div className="text-center">
              <HelpCircle className="mx-auto h-8 w-8 text-[#21262d]" />
              <p className="mt-2 text-xs text-[#484f58]">等待 NPC 消息...</p>
            </div>
          </div>
        )}
        {npcMessages.map((msg, i) => (
          <div
            key={i}
            className={`npc-message rounded border border-[#30363d] bg-[#21262d] border-l-4 ${npcColors[msg.npc_type] || "border-l-[#30363d]"} p-3`}
          >
            <div className="mb-1 text-xs font-medium text-[#8b949e]">
              [{npcLabels[msg.npc_type] || msg.npc_type}]
            </div>
            <p className="text-sm leading-relaxed text-[#c9d1d9]">{msg.message}</p>
          </div>
        ))}
      </div>
    </div>
  );
}