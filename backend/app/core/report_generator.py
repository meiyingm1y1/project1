"""安全报告生成器"""
from datetime import datetime
from typing import Optional


class ReportGenerator:
    """根据训练记录自动生成安全报告"""

    @staticmethod
    def generate_incident_report(
        session_data: dict,
        action_logs: list[dict],
        evaluation: dict,
    ) -> dict:
        """生成安全事件报告"""
        report = {
            "title": "安全事件应急响应报告",
            "generated_at": datetime.now().isoformat(),
            "incident_summary": {
                "event_type": "Web 服务器被篡改",
                "severity": " critical",
                "response_time": session_data.get("duration_minutes", 0),
            },
            "timeline": ReportGenerator._build_timeline(action_logs),
            "findings": ReportGenerator._summarize_findings(action_logs),
            "recommendations": ReportGenerator._generate_recommendations(action_logs),
            "score": evaluation,
        }
        return report

    @staticmethod
    def _build_timeline(logs: list[dict]) -> list[dict]:
        """构建事件时间线"""
        return [
            {"timestamp": log.get("timestamp"), "action": log.get("command"), "type": log.get("action_type")}
            for log in logs
        ]

    @staticmethod
    def _summarize_findings(logs: list[dict]) -> list[dict]:
        """总结安全发现"""
        findings = []
        all_commands = " ".join(str(log.get("command", "")) for log in logs)

        if "4000" in all_commands:
            findings.append({"type": "vulnerability", "severity": "high", "description": "发现异常 SUID 提权文件"})
        if "ps" in all_commands:
            findings.append({"type": "anomaly", "severity": "medium", "description": "检查系统异常进程"})

        return findings

    @staticmethod
    def _generate_recommendations(logs: list[dict]) -> list[str]:
        """生成安全改进建议"""
        return [
            "1. 定期审计 SUID/SGID 文件权限",
            "2. 部署文件完整性监控 (FIM) 系统",
            "3. 启用并配置 auditd 审计规则",
            "4. 实施最小权限原则",
            "5. 建立规范的应急响应流程",
        ]