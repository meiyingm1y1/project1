"use client";

import { useEffect } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { MessageCircle, User, Volume2 } from "lucide-react";

interface NPCNotificationProps {
  npcType: "leader" | "colleague" | "media";
  message: string;
  onDismiss: () => void;
}

const npcConfig: Record<string, { icon: React.ReactNode; color: string; label: string }> = {
  leader: {
    icon: <User className="h-4 w-4" />,
    color: "border-l-[#f85149] bg-[#f85149]/5",
    label: "领导",
  },
  colleague: {
    icon: <MessageCircle className="h-4 w-4" />,
    color: "border-l-[#58a6ff] bg-[#58a6ff]/5",
    label: "同事",
  },
  media: {
    icon: <Volume2 className="h-4 w-4" />,
    color: "border-l-[#d29922] bg-[#d29922]/5",
    label: "记者",
  },
};

export default function NPCNotification({ npcType, message, onDismiss }: NPCNotificationProps) {
  const config = npcConfig[npcType] || npcConfig.colleague;

  useEffect(() => {
    const timer = setTimeout(onDismiss, 8000);
    return () => clearTimeout(timer);
  }, [onDismiss]);

  return (
    <div
      className={`npc-message fixed bottom-4 right-4 z-40 w-80 rounded-lg border border-[#30363d] border-l-4 ${config.color} p-4 shadow-2xl`}
      onClick={onDismiss}
    >
      <div className="flex items-center gap-2">
        <span className={npcType === "leader" ? "text-[#f85149]" : npcType === "colleague" ? "text-[#58a6ff]" : "text-[#d29922]"}>
          {config.icon}
        </span>
        <span className="text-xs font-medium text-[#8b949e]">[{config.label}]</span>
      </div>
      <p className="mt-2 text-sm leading-relaxed text-[#c9d1d9]">{message}</p>
    </div>
  );
}