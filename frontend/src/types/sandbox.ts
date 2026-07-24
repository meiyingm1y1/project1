// 沙箱状态类型

export interface SandboxStatus {
  container_running: boolean;
  cpu_usage: number;
  memory_usage: number;
  process_count: number;
  network_connections: number;
}