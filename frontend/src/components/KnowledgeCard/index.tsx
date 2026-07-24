"use client";

import { X, AlertTriangle, Shield, BookOpen } from "lucide-react";
import type { KnowledgePoint } from "@/types/training";

interface KnowledgeCardProps {
  card: KnowledgePoint;
  onDismiss: () => void;
}

const severityColors: Record<string, string> = {
  critical: "border-[#f85149] bg-[#f85149]/10",
  high: "border-[#d29922] bg-[#d29922]/10",
  medium: "border-[#58a6ff] bg-[#58a6ff]/10",
  low: "border-[#8b949e] bg-[#8b949e]/10",
  info: "border-[#30363d] bg-[#21262d]",
};

const severityIcons: Record<string, React.ReactNode> = {
  critical: <AlertTriangle className="h-5 w-5 text-[#f85149]" />,
  high: <AlertTriangle className="h-5 w-5 text-[#d29922]" />,
  medium: <Shield className="h-5 w-5 text-[#58a6ff]" />,
  low: <BookOpen className="h-5 w-5 text-[#8b949e]" />,
  info: <BookOpen className="h-5 w-5 text-[#8b949e]" />,
};

export default function KnowledgeCard({ card, onDismiss }: KnowledgeCardProps) {
  const data = card.data;
  const severity = data.severity || "info";

  return (
    <div className="knowledge-card-overlay fixed inset-0 z-50 flex items-center justify-center p-4">
      <div
        className={`w-full max-w-lg rounded-lg border ${severityColors[severity] || severityColors.info} p-6 shadow-2xl animate-slide-in`}
      >
        {/* 头部 */}
        <div className="flex items-start justify-between">
          <div className="flex items-center gap-3">
            {severityIcons[severity]}
            <div>
              <h3 className="text-base font-semibold text-[#c9d1d9]">{data.title}</h3>
              <span className="text-xs text-[#8b949e]">{data.concept}</span>
            </div>
          </div>
          <button
            onClick={onDismiss}
            className="rounded p-1 text-[#8b949e] hover:bg-[#30363d] hover:text-[#c9d1d9]"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        {/* 内容 */}
        <div className="mt-4">
          <pre className="whitespace-pre-wrap text-sm leading-relaxed text-[#c9d1d9] font-mono">
            {data.content}
          </pre>
        </div>

        {/* 底部 */}
        <div className="mt-4 flex items-center justify-between border-t border-[#30363d] pt-3">
          <span className="text-xs text-[#8b949e]">
            安全概念: {data.concept}
          </span>
          <button
            onClick={onDismiss}
            className="rounded-md bg-[#238636] px-3 py-1 text-xs text-white hover:bg-[#2ea043]"
          >
            知道了
          </button>
        </div>
      </div>
    </div>
  );
}