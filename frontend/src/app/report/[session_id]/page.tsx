"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import { FileText, Download, Loader2, ArrowLeft, CheckCircle, AlertTriangle, XCircle } from "lucide-react";
import { useRouter } from "next/navigation";
import { api } from "@/lib/api";
import VideoPlayer from "@/components/VideoPlayer";

interface ReportData {
  title: string;
  generated_at: string;
  incident_summary: {
    event_type: string;
    severity: string;
    response_time: number;
  };
  timeline: Array<{
    timestamp: string;
    action: string;
    type: string;
  }>;
  findings: Array<{
    type: string;
    severity: string;
    description: string;
  }>;
  recommendations: string[];
  score: {
    overall: number;
    completeness: number;
    correctness: number;
    efficiency: number;
    mindset: number;
  };
}

export default function ReportPage() {
  const router = useRouter();
  const params = useParams();
  const sessionId = params.session_id as string;
  const [loading, setLoading] = useState(true);
  const [report, setReport] = useState<ReportData | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchReport = async () => {
      try {
        const data = await api.getReport(sessionId);
        setReport(data as ReportData);
      } catch (err) {
        console.error("Failed to fetch report:", err);
        setError("无法加载报告数据");
      } finally {
        setLoading(false);
      }
    };
    fetchReport();
  }, [sessionId]);

  const handleExportPDF = () => {
    window.print();
  };

  const getSeverityColor = (severity: string) => {
    switch (severity.trim().toLowerCase()) {
      case "critical": return "text-[#f85149] border-[#f85149] bg-[#f85149]/10";
      case "high": return "text-[#d29922] border-[#d29922] bg-[#d29922]/10";
      case "medium": return "text-[#58a6ff] border-[#58a6ff] bg-[#58a6ff]/10";
      default: return "text-[#8b949e] border-[#30363d] bg-[#21262d]";
    }
  };

  const getScoreColor = (score: number) => {
    if (score >= 85) return "text-[#3fb950]";
    if (score >= 70) return "text-[#d29922]";
    return "text-[#f85149]";
  };

  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-[#0d1117]">
        <Loader2 className="h-8 w-8 animate-spin text-[#58a6ff]" />
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-[#0d1117]">
        <div className="w-full max-w-md rounded-lg border border-[#f85149] bg-[#f85149]/5 p-6 text-center">
          <XCircle className="mx-auto h-8 w-8 text-[#f85149]" />
          <p className="mt-2 text-sm text-[#f85149]">{error}</p>
          <button onClick={() => router.push("/")} className="mt-4 text-sm text-[#58a6ff] hover:underline">
            返回首页
          </button>
        </div>
      </div>
    );
  }

  if (!report) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-[#0d1117]">
        <p className="text-sm text-[#8b949e]">暂无报告数据</p>
      </div>
    );
  }

  const overallScore = report.score?.overall || 0;
  const dimensions = report.score || {};

  return (
    <div className="min-h-screen bg-[#0d1117] p-4 print:p-0 sm:p-8">
      <div className="mx-auto">
        {/* 返回按钮（打印时隐藏） */}
        <button
          onClick={() => router.push("/")}
          className="mb-6 flex items-center gap-2 text-sm text-[#8b949e] hover:text-[#c9d1d9] print:hidden"
        >
          <ArrowLeft className="h-4 w-4" />
          返回首页
        </button>

        <div className="flex gap-6">
          {/* 报告区域 */}
          <div className="flex-1 min-w-0">
            <div className="rounded-lg border border-[#30363d] bg-[#161b22] p-6 print:border-none print:p-0 sm:p-8">
          {/* 头部 */}
          <div className="flex items-center justify-between border-b border-[#30363d] pb-4 print:border-b-2 print:border-black">
            <div className="flex items-center gap-3">
              <FileText className="h-6 w-6 text-[#58a6ff] print:text-black" />
              <h1 className="text-xl font-bold text-[#c9d1d9] print:text-black">安全事件应急响应报告</h1>
            </div>
            <button
              onClick={handleExportPDF}
              className="flex items-center gap-2 rounded-md bg-[#238636] px-4 py-2 text-sm text-white hover:bg-[#2ea043] print:hidden"
            >
              <Download className="h-4 w-4" />
              导出 PDF
            </button>
          </div>

          {/* 评分概览 */}
          <div className="mt-6 grid grid-cols-2 gap-4 sm:grid-cols-5">
            <div className="rounded-lg border border-[#30363d] bg-[#21262d] p-3 text-center">
              <div className={`text-2xl font-bold ${getScoreColor(overallScore)}`}>
                {Math.round(overallScore)}
              </div>
              <div className="text-xs text-[#8b949e]">综合评分</div>
            </div>
            {[
              { key: "completeness", label: "完整度", weight: "40%" },
              { key: "correctness", label: "正确性", weight: "30%" },
              { key: "efficiency", label: "效率", weight: "20%" },
              { key: "mindset", label: "安全意识", weight: "10%" },
            ].map((dim) => (
              <div key={dim.key} className="rounded-lg border border-[#30363d] bg-[#21262d] p-3 text-center">
                <div className={`text-lg font-bold ${getScoreColor((dimensions as any)[dim.key] || 0)}`}>
                  {Math.round((dimensions as any)[dim.key] || 0)}
                </div>
                <div className="text-xs text-[#8b949e]">{dim.label}</div>
                <div className="text-[10px] text-[#484f58]">{dim.weight}</div>
              </div>
            ))}
          </div>

          {/* 事件摘要 */}
          <div className="mt-6 rounded-lg border border-[#30363d] bg-[#21262d] p-4">
            <h2 className="mb-3 text-sm font-medium text-[#58a6ff]">事件摘要</h2>
            <div className="space-y-2 text-sm">
              <div className="flex justify-between">
                <span className="text-[#8b949e]">事件类型</span>
                <span className="text-[#c9d1d9]">{report.incident_summary?.event_type || "未知"}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-[#8b949e]">严重程度</span>
                <span className={`font-medium ${report.incident_summary?.severity?.trim().toLowerCase() === "critical" ? "text-[#f85149]" : "text-[#d29922]"}`}>
                  {report.incident_summary?.severity?.trim() || "未知"}
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-[#8b949e]">响应时间</span>
                <span className="text-[#c9d1d9]">{report.incident_summary?.response_time || 0} 分钟</span>
              </div>
              <div className="flex justify-between">
                <span className="text-[#8b949e]">报告生成时间</span>
                <span className="text-[#c9d1d9]">{report.generated_at ? new Date(report.generated_at).toLocaleString("zh-CN") : "未知"}</span>
              </div>
            </div>
          </div>

          {/* 安全发现 */}
          <div className="mt-6">
            <h2 className="mb-3 text-sm font-medium text-[#58a6ff]">安全发现</h2>
            {report.findings && report.findings.length > 0 ? (
              <div className="space-y-2">
                {report.findings.map((finding, i) => (
                  <div key={i} className={`rounded-lg border p-3 ${getSeverityColor(finding.severity)}`}>
                    <div className="flex items-center gap-2">
                      {finding.severity === "high" || finding.severity === "critical" ? (
                        <AlertTriangle className="h-4 w-4" />
                      ) : (
                        <CheckCircle className="h-4 w-4" />
                      )}
                      <span className="text-sm font-medium">{finding.description}</span>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-sm text-[#8b949e]">暂无发现</p>
            )}
          </div>

          {/* 安全建议 */}
          <div className="mt-6">
            <h2 className="mb-3 text-sm font-medium text-[#58a6ff]">安全改进建议</h2>
            {report.recommendations && report.recommendations.length > 0 ? (
              <div className="space-y-2">
                {report.recommendations.map((rec, i) => (
                  <div key={i} className="flex items-start gap-2 rounded-lg border border-[#30363d] bg-[#21262d] p-3">
                    <span className="mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-[#238636]/20 text-xs font-medium text-[#3fb950]">
                      {i + 1}
                    </span>
                    <span className="text-sm text-[#c9d1d9]">{rec}</span>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-sm text-[#8b949e]">暂无建议</p>
            )}
          </div>

          {/* 操作时间线 */}
          <div className="mt-6">
            <h2 className="mb-3 text-sm font-medium text-[#58a6ff]">操作时间线</h2>
            {report.timeline && report.timeline.length > 0 ? (
              <div className="space-y-1">
                {report.timeline.map((entry, i) => (
                  <div key={i} className="flex items-center gap-3 rounded-lg border border-[#30363d] bg-[#21262d] px-3 py-2">
                    <div className="h-2 w-2 rounded-full bg-[#58a6ff]" />
                    <span className="font-mono text-xs text-[#8b949e]">
                      {entry.timestamp ? new Date(entry.timestamp).toLocaleTimeString("zh-CN") : "--:--:--"}
                    </span>
                    <span className="text-xs font-medium text-[#c9d1d9]">{entry.action || entry.type}</span>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-sm text-[#8b949e]">暂无操作记录</p>
            )}
          </div>
            </div>
          </div>

          {/* 右侧视频区域 */}
          <div className="w-80 shrink-0 hidden xl:block">
            <VideoPlayer 
              src="/video_511985559940421.mp4" 
              title="应急响应操作指南" 
            />
          </div>
        </div>
      </div>
    </div>
  );
}
