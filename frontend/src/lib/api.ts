// API 客户端
import type { TrainingSession, ActionRequest, ActionResponse } from "@/types/training";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...options?.headers,
    },
    ...options,
  });
  if (!res.ok) {
    throw new Error(`API Error: ${res.status} ${res.statusText}`);
  }
  return res.json();
}

export const api = {
  // 训练会话
  startTraining: (data: { scenario_id: string; username?: string }) =>
    request<TrainingSession>("/api/training/start", {
      method: "POST",
      body: JSON.stringify(data),
    }),

  getSession: (sessionId: string) =>
    request<TrainingSession>(`/api/training/${sessionId}`),

  submitAction: (sessionId: string, action: ActionRequest) =>
    request<ActionResponse>(`/api/training/${sessionId}/action`, {
      method: "POST",
      body: JSON.stringify(action),
    }),

  getTimeline: (sessionId: string) =>
    request<any>(`/api/training/${sessionId}/timeline`),

  // 沙箱
  getSandboxStatus: (sessionId: string) =>
    request<any>(`/api/sandbox/${sessionId}/status`),

  resetSandbox: (sessionId: string) =>
    request<any>(`/api/sandbox/${sessionId}/reset`, { method: "POST" }),

  // 评估
  getEvaluation: (sessionId: string) =>
    request<any>(`/api/evaluation/${sessionId}`),

  getReport: (sessionId: string) =>
    request<any>(`/api/evaluation/report/${sessionId}`),
};