"use client";

import { useEffect, useRef, useState } from "react";
import { Play, Pause, Volume2, VolumeX } from "lucide-react";

interface VideoPlayerProps {
  src: string;
  title?: string;
}

export default function VideoPlayer({ src, title = "教学视频" }: VideoPlayerProps) {
  const videoRef = useRef<HTMLVideoElement>(null);
  const [isPlaying, setIsPlaying] = useState(false);
  const [volume, setVolume] = useState(1);
  const [isMuted, setIsMuted] = useState(false);
  const [currentTime, setCurrentTime] = useState(0);
  const [duration, setDuration] = useState(0);

  useEffect(() => {
    const video = videoRef.current;
    if (!video) return;

    const updateTime = () => setCurrentTime(video.currentTime);
    const updateDuration = () => setDuration(video.duration);
    const handleEnded = () => setIsPlaying(false);

    video.addEventListener("timeupdate", updateTime);
    video.addEventListener("loadedmetadata", updateDuration);
    video.addEventListener("ended", handleEnded);

    return () => {
      video.removeEventListener("timeupdate", updateTime);
      video.removeEventListener("loadedmetadata", updateDuration);
      video.removeEventListener("ended", handleEnded);
    };
  }, []);

  const togglePlay = () => {
    const video = videoRef.current;
    if (!video) return;

    if (isPlaying) {
      video.pause();
    } else {
      video.play();
    }
    setIsPlaying(!isPlaying);
  };

  const handleSeek = (e: React.ChangeEvent<HTMLInputElement>) => {
    const video = videoRef.current;
    if (!video) return;

    const time = parseFloat(e.target.value);
    video.currentTime = time;
    setCurrentTime(time);
  };

  const handleVolumeChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const video = videoRef.current;
    if (!video) return;

    const newVolume = parseFloat(e.target.value);
    video.volume = newVolume;
    setVolume(newVolume);
    setIsMuted(newVolume === 0);
  };

  const toggleMute = () => {
    const video = videoRef.current;
    if (!video) return;

    const newMutedState = !isMuted;
    video.muted = newMutedState;
    setIsMuted(newMutedState);
    
    if (newMutedState) {
      video.volume = 0;
      setVolume(0);
    } else {
      video.volume = 1;
      setVolume(1);
    }
  };

  const formatTime = (time: number) => {
    const minutes = Math.floor(time / 60);
    const seconds = Math.floor(time % 60);
    return `${minutes}:${seconds.toString().padStart(2, "0")}`;
  };

  return (
    <div className="rounded-lg border border-[#30363d] bg-[#161b22] overflow-hidden">
      {/* 标题 */}
      <div className="px-3 py-2 border-b border-[#30363d]">
        <h4 className="text-xs font-medium text-[#8b949e]">{title}</h4>
      </div>

      {/* 视频容器 */}
      <div className="relative bg-black aspect-video">
        <video
          ref={videoRef}
          src={src}
          className="w-full h-full object-contain"
          onClick={togglePlay}
          poster="/video_thumbnail.png"
        />

        {/* 播放/暂停按钮覆盖层 */}
        {!isPlaying && (
          <div className="absolute inset-0 flex items-center justify-center bg-black/30 cursor-pointer">
            <div className="h-12 w-12 rounded-full bg-black/60 flex items-center justify-center hover:bg-black/80 transition">
              <Play className="h-6 w-6 text-white ml-1" />
            </div>
          </div>
        )}
      </div>

      {/* 控制栏 */}
      <div className="px-3 py-2 space-y-2">
        {/* 进度条 */}
        <div className="flex items-center gap-2">
          <span className="text-[10px] text-[#8b949e] font-mono min-w-[35px]">
            {formatTime(currentTime)}
          </span>
          <input
            type="range"
            min={0}
            max={duration || 100}
            value={currentTime}
            onChange={handleSeek}
            className="flex-1 h-1 bg-[#30363d] rounded-full appearance-none cursor-pointer [&::-webkit-slider-thumb]:appearance-none [&::-webkit-slider-thumb]:h-3 [&::-webkit-slider-thumb]:w-3 [&::-webkit-slider-thumb]:rounded-full [&::-webkit-slider-thumb]:bg-[#58a6ff]"
          />
          <span className="text-[10px] text-[#8b949e] font-mono min-w-[35px] text-right">
            {formatTime(duration)}
          </span>
        </div>

        {/* 控制按钮 */}
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            {/* 播放/暂停 */}
            <button
              onClick={togglePlay}
              className="h-7 w-7 rounded flex items-center justify-center bg-[#21262d] hover:bg-[#30363d] transition"
            >
              {isPlaying ? (
                <Pause className="h-3.5 w-3.5 text-[#c9d1d9]" />
              ) : (
                <Play className="h-3.5 w-3.5 text-[#c9d1d9]" />
              )}
            </button>

            {/* 音量控制 */}
            <button
              onClick={toggleMute}
              className="h-7 w-7 rounded flex items-center justify-center bg-[#21262d] hover:bg-[#30363d] transition"
            >
              {isMuted || volume === 0 ? (
                <VolumeX className="h-3.5 w-3.5 text-[#8b949e]" />
              ) : (
                <Volume2 className="h-3.5 w-3.5 text-[#8b949e]" />
              )}
            </button>
            <input
              type="range"
              min={0}
              max={1}
              step={0.01}
              value={isMuted ? 0 : volume}
              onChange={handleVolumeChange}
              className="w-16 h-1 bg-[#30363d] rounded-full appearance-none cursor-pointer [&::-webkit-slider-thumb]:appearance-none [&::-webkit-slider-thumb]:h-3 [&::-webkit-slider-thumb]:w-3 [&::-webkit-slider-thumb]:rounded-full [&::-webkit-slider-thumb]:bg-[#58a6ff]"
            />
          </div>

          {/* 视频信息 */}
          <div className="text-[10px] text-[#484f58]">
            {Math.round(duration)}s
          </div>
        </div>
      </div>
    </div>
  );
}