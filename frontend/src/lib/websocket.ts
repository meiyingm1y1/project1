// WebSocket 客户端
import type { WSMessage } from "@/types/training";

export class TrainingWebSocket {
  private ws: WebSocket | null = null;
  private sessionId: string;
  private handlers: Map<string, (data: any) => void> = new Map();
  private reconnectAttempts = 0;
  private maxReconnectAttempts = 5;

  constructor(sessionId: string) {
    this.sessionId = sessionId;
  }

  connect() {
    const wsUrl = process.env.NEXT_PUBLIC_WS_URL || "ws://localhost:8000/ws";
    this.ws = new WebSocket(`${wsUrl}/terminal/${this.sessionId}`);

    this.ws.onopen = () => {
      console.log("WebSocket connected");
      this.reconnectAttempts = 0;
    };

    this.ws.onmessage = (event) => {
      try {
        const msg: WSMessage = JSON.parse(event.data);
        const handler = this.handlers.get(msg.type);
        if (handler) {
          handler(msg.data);
        }
      } catch (e) {
        console.error("WebSocket message parse error:", e);
      }
    };

    this.ws.onclose = () => {
      console.log("WebSocket disconnected");
      if (this.reconnectAttempts < this.maxReconnectAttempts) {
        this.reconnectAttempts++;
        setTimeout(() => this.connect(), 2000 * this.reconnectAttempts);
      }
    };

    this.ws.onerror = (error) => {
      console.error("WebSocket error:", error);
    };
  }

  disconnect() {
    if (this.ws) {
      this.ws.close();
      this.ws = null;
    }
  }

  send(type: string, data: any) {
    if (this.ws?.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify({ type, data }));
    }
  }

  sendCommand(command: string) {
    this.send("terminal:input", command);
  }

  sendDecision(decision: string) {
    this.send("scenario:decision", { decision });
  }

  queryAgent(query: string) {
    this.send("agent:query", { query });
  }

  on(eventType: string, handler: (data: any) => void) {
    this.handlers.set(eventType, handler);
  }

  off(eventType: string) {
    this.handlers.delete(eventType);
  }
}