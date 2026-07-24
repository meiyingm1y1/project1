import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Linux 安全攻防实训平台",
  description: "AI 驱动的沉浸式 Linux 安全攻防实训系统",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="zh-CN">
      <body className="min-h-screen bg-[#0d1117] text-[#c9d1d9]">
        {children}
      </body>
    </html>
  );
}