"""评估智能体 - 对学员表现进行多维评分"""
import re
from app.agents.base_agent import BaseAgent

EVALUATOR_SYSTEM_PROMPT = """你是网络安全培训评估专家。

## 评估维度
1. 完整度 (40%): 是否覆盖了关键排查、取证、加固步骤
2. 正确性 (30%): 命令和操作是否正确，参数是否恰当
3. 效率 (20%): 完成时间是否在合理范围内，操作路径是否最优
4. 安全意识 (10%): 是否展示了安全思维方式（最小权限、纵深防御等）

## 评分标准
- 90-100: 优秀 — 全面、正确、高效
- 75-89: 良好 — 大部分正确，略有不足
- 60-74: 合格 — 基本完成任务
- <60: 需要改进 — 遗漏关键步骤

## 输出要求
- 给出总分和各维度分
- 提供具体的正面反馈和改进建议
- 按场景逐段评价
"""


class Evaluator(BaseAgent):
    """评估智能体"""

    # 各场景关键命令
    KEY_COMMANDS = {
        "inspect": {
            "patterns": [r"find.*-perm.*4000", r"ps\s+(-aux|aux|ef)", r"lastb?", r"ss\s+-tlnp", r"lsof\s+-i"],
            "label": "系统排查",
        },
        "forensics": {
            "patterns": [r"journalctl.*sshd", r"cat\s+/etc/passwd", r"rpm\s+-Va", r"auditctl|auditd"],
            "label": "溯源取证",
        },
        "harden": {
            "patterns": [r"iptables|firewalld", r"semanage|selinux|setenforce", r"chmod\s+[ug]-s", r"usermod"],
            "label": "安全加固",
        },
    }

    # 安全思维模式
    MINDSET_PATTERNS = [
        r"find.*-perm.*4000",       # 权限检查
        r"ps\s+-aux",               # 进程审计
        r"ss\s+-tulnp",             # 网络审计
        r"lsof\s+-i",               # 连接审计
        r"journalctl",              # 日志审计
        r"auditctl",                # 审计配置
        r"iptables.*-P\s+INPUT\s+DROP",  # 默认拒绝
        r"chmod\s+[ug]-s",          # 移除 SUID
        r"usermod\s+-[a-z].*",      # 用户管理
        r"rpm\s+-Va",               # 完整性校验
    ]

    def __init__(self):
        super().__init__(name="evaluator", system_prompt=EVALUATOR_SYSTEM_PROMPT)

    async def generate_response(self, context: dict) -> str:
        """生成评估结果"""
        return "评估结果占位"

    async def evaluate_session(self, action_logs: list[dict]) -> dict:
        """评估整个训练会话"""
        scores = {
            "completeness": self._score_completeness(action_logs),
            "correctness": self._score_correctness(action_logs),
            "efficiency": self._score_efficiency(action_logs),
            "mindset": self._score_mindset(action_logs),
        }
        scores["overall"] = sum(
            scores[k] * w for k, w in [
                ("completeness", 0.4), ("correctness", 0.3),
                ("efficiency", 0.2), ("mindset", 0.1),
            ]
        )
        return scores

    def _score_completeness(self, logs: list[dict]) -> float:
        """检查关键步骤是否覆盖"""
        if not logs:
            return 0.0

        all_commands = " ".join(str(log.get("command", "")) for log in logs)

        # 计算三个阶段的覆盖度
        stage_scores = []
        for stage in self.KEY_COMMANDS.values():
            matched = sum(1 for p in stage["patterns"] if re.search(p, all_commands, re.IGNORECASE))
            stage_scores.append(matched / len(stage["patterns"]))

        # 加权平均，每个阶段权重相同
        return min(100.0, sum(s * 100 for s in stage_scores) / len(stage_scores))

    def _score_correctness(self, logs: list[dict]) -> float:
        """基于命令正确性评分"""
        if not logs:
            return 50.0

        # 已知的合法 Linux 安全命令
        VALID_COMMANDS = {
            "find", "ps", "last", "lastb", "journalctl", "ss", "lsof",
            "cat", "rpm", "auditctl", "iptables", "sestatus", "getenforce",
            "setenforce", "semanage", "top", "chmod", "usermod", "passwd",
            "ls", "who", "w", "id", "pwd", "echo", "grep", "awk", "sed",
            "head", "tail", "diff", "file", "stat", "netstat", "ip",
            "systemctl", "service", "ufw", "firewalld", "crontab", "at",
            "unalias", "type", "which", "whereis", "history", "sudo",
        }

        correct_count = 0
        total_count = 0
        for log in logs:
            cmd = log.get("command", "").strip()
            if not cmd:
                continue
            total_count += 1
            base_cmd = cmd.split()[0].lower() if cmd.split() else ""
            if base_cmd in VALID_COMMANDS:
                correct_count += 1

        if total_count == 0:
            return 50.0

        ratio = correct_count / total_count
        return min(100.0, 50.0 + ratio * 50.0)

    def _score_efficiency(self, logs: list[dict]) -> float:
        """基于完成时间和路径效率评分"""
        if not logs:
            return 50.0

        USEFUL_COMMANDS = {
            "find", "ps", "last", "lastb", "journalctl", "ss", "lsof",
            "cat", "rpm", "auditctl", "iptables", "sestatus", "getenforce",
            "setenforce", "semanage", "chmod", "usermod",
        }

        # 计算有用命令比例
        total = len(logs)
        useful = sum(1 for log in logs if log.get("command", "").strip().split()[0].lower() in USEFUL_COMMANDS)
        ratio = useful / total if total > 0 else 0

        # 命令越少且有用命令比例越高，效率越高
        # 少于 5 条命令扣分（可能没做多少事）
        if total < 3:
            return 60.0

        return min(100.0, ratio * 100.0)

    def _score_mindset(self, logs: list[dict]) -> float:
        """评估安全思维展示"""
        if not logs:
            return 50.0

        all_commands = " ".join(str(log.get("command", "")) for log in logs)

        # 统计安全思维模式命中数
        matched = sum(1 for p in self.MINDSET_PATTERNS if re.search(p, all_commands, re.IGNORECASE))
        total = len(self.MINDSET_PATTERNS)

        # 基础分 30，每命中一个模式加 (70 / total) 分
        return min(100.0, 30.0 + (matched / total) * 70.0)