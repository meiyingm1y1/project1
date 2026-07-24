"use client";

import { useEffect, useRef, useCallback, forwardRef, useImperativeHandle } from "react";
import { Terminal as Xterm } from "xterm";
import { FitAddon } from "xterm-addon-fit";
import { WebLinksAddon } from "xterm-addon-web-links";
// @ts-ignore - xterm CSS
import "xterm/css/xterm.css";

export interface TerminalRef {
  writeOutput: (output: string) => void;
}

interface TerminalProps {
  onCommand: (command: string) => void;
  disabled?: boolean;
}

const Terminal = forwardRef<TerminalRef, TerminalProps>(({ onCommand, disabled }, ref) => {
  const terminalRef = useRef<HTMLDivElement>(null);
  const xtermInstanceRef = useRef<Xterm | null>(null);
  const commandBufferRef = useRef("");
  const fitAddonRef = useRef<FitAddon | null>(null);
  const initializedRef = useRef(false);

  const handleData = useCallback(
    (data: string) => {
      if (disabled) return;

      const xterm = xtermInstanceRef.current;
      if (!xterm) return;

      // 处理退格
      if (data === "\x7f") {
        if (commandBufferRef.current.length > 0) {
          commandBufferRef.current = commandBufferRef.current.slice(0, -1);
          xterm.write("\b \b");
        }
        return;
      }

      // 处理回车
      if (data === "\r") {
        const cmd = commandBufferRef.current.trim();
        xterm.write("\r\n");
        commandBufferRef.current = "";

        if (cmd) {
          onCommand(cmd);
        } else {
          // 空命令显示新提示符
          xterm.write("$ ");
        }
        return;
      }

      // 处理 Ctrl+C
      if (data === "\x03") {
        xterm.write("^C\r\n");
        commandBufferRef.current = "";
        xterm.write("$ ");
        return;
      }

      // 普通字符
      if (data.length === 1 && data >= " ") {
        commandBufferRef.current += data;
        xterm.write(data);
      }
    },
    [onCommand, disabled]
  );

  useEffect(() => {
    if (!terminalRef.current || initializedRef.current) return;

    const container = terminalRef.current;
    let resizeObserver: ResizeObserver | null = null;

    // 等待容器有正确尺寸后再初始化
    const initWhenReady = () => {
      if (initializedRef.current) return;
      
      const parent = container.parentElement;
      if (!parent) {
        setTimeout(initWhenReady, 50);
        return;
      }

      const width = parent.offsetWidth;
      const height = parent.offsetHeight;

      // 确保容器有足够尺寸
      if (width < 100 || height < 100) {
        setTimeout(initWhenReady, 50);
        return;
      }

      // 创建 xterm 实例
      const xterm = new Xterm({
        cursorBlink: true,
        cursorStyle: "block",
        fontSize: 14,
        fontFamily: "'JetBrains Mono', 'Fira Code', 'Cascadia Code', Consolas, 'Courier New', monospace",
        theme: {
          background: "#0d1117",
          foreground: "#c9d1d9",
          cursor: "#c9d1d9",
          selectionBackground: "rgba(88, 166, 255, 0.3)",
          black: "#484f58",
          red: "#ff7b72",
          green: "#3fb950",
          yellow: "#d29922",
          blue: "#58a6ff",
          magenta: "#bc8cff",
          cyan: "#39d2c0",
          white: "#c9d1d9",
          brightBlack: "#6e7681",
          brightRed: "#ffa198",
          brightGreen: "#56d364",
          brightYellow: "#e3b341",
          brightBlue: "#79c0ff",
          brightMagenta: "#d2a8ff",
          brightCyan: "#56d4dd",
          brightWhite: "#ffffff",
        },
        allowTransparency: false,
        convertEol: true,
        scrollback: 1000,
      });

      const fitAddon = new FitAddon();
      xterm.loadAddon(fitAddon);
      xterm.loadAddon(new WebLinksAddon());
      fitAddonRef.current = fitAddon;

      // 打开终端
      xterm.open(container);
      xtermInstanceRef.current = xterm;
      initializedRef.current = true;

      // 延迟适配确保尺寸正确
      setTimeout(() => {
        try {
          fitAddon.fit();
          console.log('xterm initialized:', xterm.cols, 'cols', xterm.rows, 'rows');
        } catch (e) {
          console.warn('initial fit failed:', e);
        }
      }, 50);

      // 写入初始提示符
      xterm.writeln("");
      xterm.write("$ ");
      xterm.onData(handleData);

      // 使用 ResizeObserver 监听容器大小变化
      resizeObserver = new ResizeObserver(() => {
        try {
          fitAddon.fit();
        } catch {}
      });
      resizeObserver.observe(parent);
    };

    // 开始等待
    initWhenReady();

    // 清理函数
    return () => {
      if (resizeObserver) {
        resizeObserver.disconnect();
      }
      try {
        xtermInstanceRef.current?.dispose();
      } catch {}
      xtermInstanceRef.current = null;
      fitAddonRef.current = null;
      initializedRef.current = false;
    };
  }, [handleData]);

  // 写入输出的方法
  const writeOutput = useCallback((output: string) => {
    const xterm = xtermInstanceRef.current;
    if (xterm) {
      xterm.writeln(output);
      xterm.write("$ ");
      commandBufferRef.current = "";
    }
  }, []);

  // 暴露 writeOutput 方法给父组件
  useImperativeHandle(ref, () => ({
    writeOutput,
  }), [writeOutput]);

  return (
    <div className="terminal-container h-full w-full overflow-hidden rounded-lg border border-[#30363d] flex flex-col bg-[#0d1117]">
      <div className="flex items-center gap-2 border-b border-[#30363d] bg-[#161b22] px-4 py-2 shrink-0">
        <div className="h-3 w-3 rounded-full bg-[#f85149]" />
        <div className="h-3 w-3 rounded-full bg-[#d29922]" />
        <div className="h-3 w-3 rounded-full bg-[#3fb950]" />
        <span className="ml-2 text-xs text-[#8b949e]">终端 - root@training-server</span>
      </div>
      <div ref={terminalRef} className="flex-1 w-full h-full min-h-0" />
    </div>
  );
});

Terminal.displayName = "Terminal";

export default Terminal;
