// 全局状态管理 (zustand)
import { create } from "zustand";
import type { TrainingSession, NPCMessage, KnowledgePoint } from "@/types/training";
import type { SceneType } from "@/types/scenario";

// 训练会话状态
interface TrainingStore {
  session: TrainingSession | null;
  setSession: (session: TrainingSession) => void;
  currentScene: SceneType;
  setCurrentScene: (scene: SceneType) => void;
  remainingMinutes: number;
  setRemainingMinutes: (minutes: number) => void;
  score: number;
  setScore: (score: number) => void;
}

export const useTrainingStore = create<TrainingStore>((set) => ({
  session: null,
  setSession: (session) => set({ session }),
  currentScene: "SCENE_INTRO" as SceneType,
  setCurrentScene: (scene) => set({ currentScene: scene }),
  remainingMinutes: 120,
  setRemainingMinutes: (minutes) => set({ remainingMinutes: minutes }),
  score: 0,
  setScore: (score) => set({ score }),
}));

// NPC 消息状态
interface NPCStore {
  messages: NPCMessage[];
  addMessage: (msg: NPCMessage) => void;
  clearMessages: () => void;
}

export const useNPCStore = create<NPCStore>((set) => ({
  messages: [],
  addMessage: (msg) =>
    set((state) => ({ messages: [...state.messages, msg] })),
  clearMessages: () => set({ messages: [] }),
}));

// 知识卡片状态
interface KnowledgeStore {
  cards: KnowledgePoint[];
  currentCard: KnowledgePoint | null;
  showCard: (card: KnowledgePoint) => void;
  dismissCard: () => void;
  clearCards: () => void;
}

export const useKnowledgeStore = create<KnowledgeStore>((set) => ({
  cards: [],
  currentCard: null,
  showCard: (card) => set({ currentCard: card }),
  dismissCard: () => set({ currentCard: null }),
  clearCards: () => set({ cards: [], currentCard: null }),
}));

// 计时器状态
interface TimerStore {
  totalSeconds: number;
  remainingSeconds: number;
  isRunning: boolean;
  startTimer: (seconds: number) => void;
  tick: () => void;
  stopTimer: () => void;
}

export const useTimerStore = create<TimerStore>((set) => ({
  totalSeconds: 7200, // 2 小时
  remainingSeconds: 7200,
  isRunning: false,
  startTimer: (seconds) =>
    set({ totalSeconds: seconds, remainingSeconds: seconds, isRunning: true }),
  tick: () =>
    set((state) => ({
      remainingSeconds: Math.max(0, state.remainingSeconds - 1),
      isRunning: state.remainingSeconds > 0,
    })),
  stopTimer: () => set({ isRunning: false }),
}));