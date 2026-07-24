"use client";

import { useState } from "react";
import { AlertTriangle, X } from "lucide-react";
import type { SceneType } from "@/types/scenario";

interface DecisionModalProps {
  isOpen: boolean;
  scene: SceneType;
  options: Array<{
    id: string;
    label: string;
    description: string;
    next_scene: SceneType;
  }>;
  onDecision: (optionId: string) => void;
  onClose: () => void;
}

export default function DecisionModal({
  isOpen,
  scene,
  options,
  onDecision,
  onClose,
}: DecisionModalProps) {
  if (!isOpen) return null;

  return (
    <div className="knowledge-card-overlay fixed inset-0 z-50 flex items-center justify-center p-4">
      <div className="w-full max-w-lg rounded-lg border border-[#30363d] bg-[#161b22] p-6 shadow-2xl animate-slide-in">
        {/* 头部 */}
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <AlertTriangle className="h-5 w-5 text-[#d29922]" />
            <h3 className="text-base font-semibold text-[#c9d1d9]">
              关键决策点
            </h3>
          </div>
          <button
            onClick={onClose}
            className="rounded p-1 text-[#8b949e] hover:bg-[#30363d] hover:text-[#c9d1d9]"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        <p className="mt-3 text-sm text-[#8b949e]">
          你的选择将影响剧情走向和最终评分，请慎重决定。
        </p>

        {/* 选项列表 */}
        <div className="mt-4 space-y-3">
          {options.map((opt) => (
            <button
              key={opt.id}
              onClick={() => onDecision(opt.id)}
              className="w-full rounded-lg border border-[#30363d] bg-[#21262d] p-4 text-left transition-colors hover:border-[#58a6ff] hover:bg-[#1c2333]"
            >
              <div className="text-sm font-medium text-[#c9d1d9]">{opt.label}</div>
              <div className="mt-1 text-xs text-[#8b949e]">{opt.description}</div>
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}