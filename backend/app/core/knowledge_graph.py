"""知识图谱 - 安全概念关联"""


class KnowledgeGraph:
    """安全知识点关联图谱"""

    def __init__(self):
        self.graph = {
            "权限提升防御": {
                "related": ["强制访问控制 (MAC)", "最小权限原则"],
                "tools": ["find", "chmod", "getfacl"],
                "severity": "high",
            },
            "主机入侵检测": {
                "related": ["安全审计与监控", "异常检测"],
                "tools": ["ps", "top", "lsof", "ss"],
                "severity": "critical",
            },
            "安全审计与监控": {
                "related": ["主机入侵检测", "系统完整性", "合规性"],
                "tools": ["auditctl", "ausearch", "journalctl"],
                "severity": "high",
            },
            "强制访问控制 (MAC)": {
                "related": ["权限提升防御", "最小权限原则"],
                "tools": ["semanage", "setenforce", "getenforce"],
                "severity": "high",
            },
            "网络访问控制": {
                "related": ["网络异常检测", "最小权限原则"],
                "tools": ["iptables", "firewalld", "nft"],
                "severity": "high",
            },
            "系统完整性": {
                "related": ["安全审计与监控", "主机入侵检测"],
                "tools": ["rpm -Va", "debsums", "sha256sum"],
                "severity": "critical",
            },
            "最小权限原则": {
                "related": ["权限提升防御", "强制访问控制 (MAC)"],
                "tools": ["chmod", "usermod", "visudo"],
                "severity": "high",
            },
        }

    def get_related_concepts(self, concept: str) -> list[str]:
        """获取关联的安全概念"""
        node = self.graph.get(concept, {})
        return node.get("related", [])

    def get_tools_for_concept(self, concept: str) -> list[str]:
        """获取某概念涉及的工具"""
        node = self.graph.get(concept, {})
        return node.get("tools", [])

    def get_all_concepts(self) -> list[str]:
        """获取所有安全概念"""
        return list(self.graph.keys())