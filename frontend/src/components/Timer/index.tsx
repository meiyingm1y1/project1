"use client";

import { useEffect, useRef } from "react";
import { Clock, AlertTriangle } from "lucide-react";
import { useTimerStore } from "@/lib/state";

interface TimerProps {
  totalMinutes?: number;
  onTimeout?: () => void;
}

export default function Timer({ totalMinutes = 120, onTimeout }: TimerProps) {
  const { remainingSeconds, isRunning, startTimer, tick } = useTimerStore();
  const intervalRef = useRef<NodeJS.Timeout | null>(null);

  useEffect(() => {
    startTimer(totalMinutes * 60);
  }, [totalMinutes, startTimer]);

  useEffect(() => {
    if (isRunning) {
      intervalRef.current = setInterval(() => {
        tick();
      }, 1000);
    }
    return () => {
      if (intervalRef.current) clearInterval(intervalRef.current);
    };
  }, [isRunning, tick]);

  useEffect(() => {
    if (remainingSeconds === 0 && onTimeout) {
      onTimeout();
    }
  }, [remainingSeconds, onTimeout]);

  const hours = Math.floor(remainingSeconds / 3600);
  const minutes = Math.floor((remainingSeconds % 3600) / 60);
  const seconds = remainingSeconds % 60;

  const timeStr = `${hours.toString().padStart(2, "0")}:${minutes.toString().padStart(2, "0")}:${seconds.toString().padStart(2, "0")}`;
  const isUrgent = remainingSeconds < 600; // 最后 10 分钟
  const isWarning = remainingSeconds < 1800; // 最后 30 分钟

  return (
    <div
      className={`flex items-center gap-2 rounded-md px-3 py-1.5 text-sm font-mono ${
        isUrgent
          ? "bg-[#f85149]/10 text-[#f85149] animate-pulse-slow"
          : isWarning
            ? "bg-[#d29922]/10 text-[#d29922]"
            : "bg-[#21262d] text-[#c9d1d9]"
      }`}
    >
      {isUrgent ? (
        <AlertTriangle className="h-4 w-4" />
      ) : (
        <Clock className="h-4 w-4" />
      )}
      <span className="font-bold tracking-wider">{timeStr}</span>
    </div>
  );
}