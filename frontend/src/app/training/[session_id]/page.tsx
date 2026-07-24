"use client";

import { useEffect, useState, useCallback, useRef } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { ArrowLeft, BookOpen, Loader2 } from "lucide-react";

import Terminal, { TerminalRef } from "@/components/Terminal";
import ScenarioPanel from "@/components/ScenarioPanel";
import Timer from "@/components/Timer";
import Dashboard from "@/components/Dashboard";
import VideoPlayer from "@/components/VideoPlayer";
import KnowledgeCard from "@/components/KnowledgeCard";
import NPCNotification from "@/components/NPCNotification";
import DecisionModal from "@/components/DecisionModal";
import SandboxStatus from "@/components/SandboxStatus";

import { useTrainingStore, useNPCStore, useKnowledgeStore } from "@/lib/state";
import { TrainingWebSocket } from "@/lib/websocket";
import { api } from "@/lib/api";
import type { SceneType } from "@/types/scenario";
import type { KnowledgePoint, NPCMessage, SandboxStatus as SandboxStatusType } from "@/types/training";

export default function TrainingPage() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const username = searchParams.get("username") || "学员";
  const scenarioId = searchParams.get("scenario") || "webserver_hack";

  const [sessionId, setSessionId] = useState<string | null>(null);
  const [sandboxStatus, setSandboxStatus] = useState<SandboxStatusType | null>(null);
  const [showDecision, setShowDecision] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const wsRef = useRef<TrainingWebSocket | null>(null);
  const terminalRef = useRef<TerminalRef>(null);

  const { currentScene, setCurrentScene, score, setScore } = useTrainingStore();
  const { messages, addMessage } = useNPCStore();
  const { currentCard, showCard, dismissCard } = useKnowledgeStore();

  // 初始化训练会话
  useEffect(() => {
    const initTraining = async () => {
      try {
        // 1. 调用 API 创建训练会话
        const session = await api.startTraining({
          scenario_id: scenarioId,
          username,
        });
        setSessionId(session.id);
        setCurrentScene(session.current_scene as SceneType || "SCENE_INTRO");

        // 2. WebSocket 连接
        const ws = new TrainingWebSocket(session.id);
        wsRef.current = ws;

        // 注册事件处理
        ws.on("terminal:output", (data: string) => {
          // 写入终端
          if (terminalRef.current) {
            terminalRef.current.writeOutput(data);
          }
        });

        ws.on("npc:message", (data: NPCMessage) => {
          addMessage(data);
        });

        ws.on("knowledge:trigger", (data: KnowledgePoint) => {
          showCard(data);
        });

        ws.on("scenario:transition", (data: { new_scene: string }) => {
          setCurrentScene(data.new_scene as SceneType);
          if (data.new_scene === "SCENE_CRISIS" || data.new_scene === "SCENE_REPORT") {
            setShowDecision(false);
          }
          if (data.new_scene === "SCENE_COMPLETE") {
            // 训练完成，延迟后跳转到报告页
            setTimeout(() => router.push(`/report/${sessionId}`), 2000);
          }
        });

        ws.on("sandbox:status", (data: SandboxStatusType) => {
          setSandboxStatus(data);
        });

        ws.on("evaluation:update", (data: { score: number }) => {
          setScore(data.score);
        });

        ws.connect();

        // 3. 模拟沙箱初始状态
        setSandboxStatus({
          session_id: session.id,
          container_running: true,
          cpu_usage: 23.5,
          memory_usage: 45.2,
          process_count: 128,
          network_connections: 23,
          uptime_seconds: 0,
        });

        setLoading(false);
      } catch (err) {
        console.error("Failed to initialize training:", err);
        setError("无法创建训练会话，请确保后端服务正在运行。");
        setLoading(false);
      }
    };

    initTraining();

    return () => {
      wsRef.current?.disconnect();
    };
  }, []);

  // 沙箱状态轮询
  useEffect(() => {
    if (!sessionId) return;
    const interval = setInterval(async () => {
      try {
        const status = await api.getSandboxStatus(sessionId);
        setSandboxStatus(status);
      } catch {}
    }, 5000);
    return () => clearInterval(interval);
  }, [sessionId]);

  // 处理终端命令
  const handleCommand = useCallback((command: string) => {
    if (wsRef.current) {
      wsRef.current.sendCommand(command);
    }
  }, []);

  // 处理剧情决策
  const handleDecision = useCallback((optionId: string) => {
    if (wsRef.current) {
      wsRef.current.sendDecision(optionId);
      setShowDecision(false);
    }
  }, []);

  // 处理超时
  const handleTimeout = useCallback(() => {
    setCurrentScene("SCENE_CRISIS");
    addMessage({
      npc_type: "leader",
      message: "时间到了！你到底在干什么？！现在立刻给我一个解释！",
      trigger_type: "timeout",
    });
  }, [setCurrentScene, addMessage]);

  // 场景切换时触发决策弹窗
  useEffect(() => {
    if (currentScene === "SCENE_INSPECT") {
      setShowDecision(true);
    }
  }, [currentScene]);

  // 加载中状态
  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-[#0d1117]">
        <div className="text-center">
          <Loader2 className="mx-auto h-8 w-8 animate-spin text-[#58a6ff]" />
          <p className="mt-4 text-sm text-[#8b949e]">正在创建训练环境...</p>
          <p className="mt-1 text-xs text-[#484f58]">启动 Docker 沙箱中</p>
        </div>
      </div>
    );
  }

  // 错误状态
  if (error) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-[#0d1117]">
        <div className="w-full max-w-md rounded-lg border border-[#f85149] bg-[#f85149]/5 p-6 text-center">
          <p className="text-sm text-[#f85149]">{error}</p>
          <button
            onClick={() => router.push("/")}
            className="mt-4 text-sm text-[#58a6ff] hover:underline"
          >
            返回首页
          </button>
        </div>
      </div>
    );
  }

  // 决策选项
  const decisionOptions = [
    {
      id: "start",
      label: "开始系统排查",
      description: "按照标准流程，从系统进程和文件权限开始排查。",
      next_scene: "SCENE_INSPECT" as SceneType,
    },
    {
      id: "assist",
      label: "先请求同事协助",
      description: "呼叫同事协助，获取更多关于事件背景的信息。",
      next_scene: "SCENE_INSPECT" as SceneType,
    },
  ];

  return (
    <div className="flex h-screen flex-col bg-[#0d1117]">
      {/* 顶部导航 */}
      <header className="flex items-center justify-between border-b border-[#30363d] bg-[#161b22] px-4 py-2">
        <div className="flex items-center gap-4">
          <button
            onClick={() => router.push("/")}
            className="rounded p-1 text-[#8b949e] hover:bg-[#21262d] hover:text-[#c9d1d9]"
          >
            <ArrowLeft className="h-4 w-4" />
          </button>
          <h1 className="text-sm font-medium text-[#c9d1d9]">
            Web 服务器被黑事件 - 应急响应
          </h1>
          <SandboxStatus
            containerRunning={sandboxStatus?.container_running || false}
            containerId={sessionId || undefined}
          />
        </div>
        <div className="flex items-center gap-4">
          <span className="text-xs text-[#8b949e]">学员: {username}</span>
          <Timer totalMinutes={120} onTimeout={handleTimeout} />
          <div className="flex items-center gap-1 rounded-md bg-[#21262d] px-3 py-1.5">
            <BookOpen className="h-4 w-4 text-[#58a6ff]" />
            <span className="text-sm font-mono font-bold text-[#c9d1d9]">
              {score}
            </span>
          </div>
        </div>
      </header>

      {/* 主体内容 */}
      <div className="flex flex-1 overflow-hidden">
        {/* 左侧 - 剧情面板 */}
        <div className="w-80 shrink-0 border-r border-[#30363d]">
          <ScenarioPanel currentScene={currentScene} npcMessages={messages} />
        </div>

        {/* 中间 - 终端 */}
        <div className="flex flex-1 flex-col p-2 min-h-0">
          <Terminal ref={terminalRef} onCommand={handleCommand} />
        </div>

        {/* 右侧 - 仪表盘和视频 */}
        <div className="w-80 shrink-0 border-l border-[#30363d] p-3 overflow-y-auto">
          <h3 className="mb-2 text-xs font-medium text-[#8b949e]">系统状态</h3>
          <Dashboard data={sandboxStatus} />
          
          <div className="mt-4">
            <h3 className="mb-2 text-xs font-medium text-[#8b949e]">教学视频</h3>
            <VideoPlayer 
              src="/video_511985559940421.mp4" 
              title="应急响应操作指南" 
            />
          </div>
        </div>
      </div>

      {/* 知识卡片弹窗 */}
      {currentCard && (
        <KnowledgeCard card={currentCard} onDismiss={dismissCard} />
      )}

      {/* 决策弹窗 */}
      {showDecision && (
        <DecisionModal
          isOpen={showDecision}
          scene={currentScene}
          options={decisionOptions}
          onDecision={handleDecision}
          onClose={() => setShowDecision(false)}
        />
      )}
    </div>
  );
}