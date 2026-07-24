"use client";

import { useEffect } from "react";
import { useRouter, useSearchParams } from "next/navigation";

// 重定向到新训练会话
export default function NewTrainingPage() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const username = searchParams.get("username") || "学员";
  const scenario = searchParams.get("scenario") || "webserver_hack";

  useEffect(() => {
    // 生成临时 session ID 并跳转
    const tempId = `session_${Date.now()}_${Math.random().toString(36).slice(2, 8)}`;
    router.replace(`/training/${tempId}?username=${encodeURIComponent(username)}&scenario=${scenario}`);
  }, [router, username, scenario]);

  return (
    <div className="flex min-h-screen items-center justify-center bg-[#0d1117]">
      <p className="text-sm text-[#8b949e]">正在准备训练环境...</p>
    </div>
  );
}