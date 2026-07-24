"""知识映射引擎 - 将学员操作实时映射为安全知识点"""
from typing import Optional
import re


class KnowledgeMapper:
    """将 Linux 命令映射为安全知识点"""

    # 命令模式 → 知识点映射库
    MAPPINGS = {
        r"find\s+.*-perm\s+-?4000": {
            "title": "SUID 权限提权检测",
            "concept": "权限提升防御",
            "severity": "high",
            "content": (
                "SUID (Set User ID) 权限允许普通用户以文件所有者的权限执行程序。\n\n"
                "攻击者常常利用 SUID 提权漏洞来获取 root 权限。\n\n"
                "**检测方法:**\n"
                "```bash\nfind / -perm -4000 -o -perm -2000\n```\n\n"
                "**安全建议:** 移除不必要的 SUID/SGID 权限\n"
                "```bash\nchmod u-s /path/to/binary\n```"
            ),
        },
        r"find\s+.*-perm\s+-?2000": {
            "title": "SGID 权限检测",
            "concept": "权限提升防御",
            "severity": "medium",
            "content": "SGID 权限需要定期审计，防止被滥用。",
        },
        r"ps\s+(-aux|aux|ef)": {
            "title": "系统进程排查",
            "concept": "主机入侵检测",
            "severity": "critical",
            "content": (
                "通过 `ps -aux` 可以查看所有运行中的进程。\n\n"
                "**排查重点:**\n"
                "- CPU/内存占用异常的进程\n"
                "- 名称可疑的进程（如随机字符串、冒充系统进程）\n"
                "- 无合法签名的进程\n\n"
                "**进阶工具:** `top`, `htop`, `lsof -i`"
            ),
        },
        r"top(\s+-.*)?": {
            "title": "实时系统资源监控",
            "concept": "异常检测",
            "severity": "medium",
            "content": "top 命令可以实时监控系统资源使用情况，发现异常消耗。",
        },
        r"lastb?\b": {
            "title": "登录日志分析",
            "concept": "安全审计",
            "severity": "high",
            "content": (
                "`last` 查看成功登录记录，`lastb` 查看失败登录记录。\n\n"
                "**排查要点:**\n"
                "- 异常的远程登录 IP\n"
                "- 非工作时间登录\n"
                "- 大量失败尝试（暴力破解）\n"
                "- 不明用户登录"
            ),
        },
        r"journalctl.*sshd": {
            "title": "SSH 服务日志审计",
            "concept": "安全审计与监控",
            "severity": "high",
            "content": "通过 `journalctl -u sshd` 查看 SSH 服务的详细日志。",
        },
        r"auditctl|auditd": {
            "title": "Linux 审计框架 (auditd)",
            "concept": "安全审计与监控",
            "severity": "high",
            "content": (
                "auditd 是 Linux 内核级审计系统，可以监控系统调用、文件访问等。\n\n"
                "**常用命令:**\n"
                "```bash\n"
                "auditctl -w /etc/passwd -p wa -k passwd_monitor\n"
                "ausearch -k passwd_monitor\n"
                "```"
            ),
        },
        r"semanage|selinux": {
            "title": "SELinux 策略管理",
            "concept": "强制访问控制 (MAC)",
            "severity": "high",
            "content": (
                "SELinux 提供强制访问控制 (MAC)，比传统的自主访问控制 (DAC) 更安全。\n\n"
                "**常用命令:**\n"
                "```bash\n"
                "sestatus          # 查看 SELinux 状态\n"
                "getenforce        # 查看当前模式\n"
                "semanage boolean -l  # 查看布尔值策略\n"
                "```"
            ),
        },
        r"iptables|firewalld": {
            "title": "防火墙策略管理",
            "concept": "网络访问控制",
            "severity": "high",
            "content": (
                "iptables/firewalld 是 Linux 系统防火墙工具。\n\n"
                "**安全最佳实践:**\n"
                "- 默认拒绝入站流量\n"
                "- 只开放必要端口\n"
                "- 限制 SSH 源地址"
            ),
        },
        r"rpm\s+-Va|debsums": {
            "title": "文件完整性校验",
            "concept": "系统完整性",
            "severity": "critical",
            "content": (
                "通过包管理器的校验功能检测系统文件是否被篡改。\n\n"
                "**RPM 系统:** `rpm -Va`\n"
                "**Debian 系统:** `debsums -c`"
            ),
        },
        r"ss\s+(-tlnp|-tulnp)": {
            "title": "网络连接排查",
            "concept": "网络异常检测",
            "severity": "high",
            "content": "`ss -tlnp` 查看所有监听端口及其对应进程，发现后门和异常服务。",
        },
        r"lsof\s+-i": {
            "title": "网络文件描述符排查",
            "concept": "网络异常检测",
            "severity": "medium",
            "content": "`lsof -i` 列出所有打开的网络连接，发现可疑的网络活动。",
        },
    }

    async def map_operation(self, command: str) -> Optional[dict]:
        """将命令映射为知识卡片"""
        command = command.strip()
        for pattern, knowledge in self.MAPPINGS.items():
            if re.search(pattern, command, re.IGNORECASE):
                return {
                    "type": "knowledge_card",
                    "data": knowledge,
                    "matched_pattern": pattern,
                }
        return None

    async def get_card_by_id(self, card_id: str) -> Optional[dict]:
        """通过 ID 获取知识卡片"""
        # TODO: 从数据库查询
        return None