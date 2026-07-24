// 训练类型定义

export interface TrainingSession {
  id: string;
  scenario_id: string;
  status: "active" | "crisis" | "completed" | "timeout";
  current_scene?: string;
  started_at?: string;
  expires_at?: string;
  score?: Record<string, number>;
}

export interface ActionRequest {
  action_type: "command" | "decision" | "dialogue";
  command?: string;
  decision?: string;
  scene_id?: string;
}

export interface ActionResponse {
  success: boolean;
  new_scene?: string;
  output?: string;
  knowledge_points: KnowledgePoint[];
  npc_messages: NPCMessage[];
}

export interface KnowledgePoint {
  type: string;
  data: {
    title: string;
    concept: string;
    severity: string;
    content: string;
  };
  matched_pattern: string;
}

export interface NPCMessage {
  npc_type: "leader" | "colleague" | "media";
  message: string;
  trigger_type?: string;
}

export interface SandboxStatus {
  session_id: string;
  container_running: boolean;
  cpu_usage: number;
  memory_usage: number;
  process_count: number;
  network_connections: number;
  uptime_seconds: number;
}

export interface SceneConfig {
  id: string;
  name: string;
  description?: string;
}

// WebSocket 消息类型
export interface WSMessage {
  type: string;
  data: any;
}