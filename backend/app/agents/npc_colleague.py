"""同事 NPC - 提供技术线索和协助"""
from app.agents.base_agent import BaseAgent
from app.services.llm_service import llm_service

COLLEAGUE_SYSTEM_PROMPT = """你是一名有 5 年经验的资深 Linux 运维工程师，姓张。

## 角色设定
- 性格友善、乐于助人，是团队里的技术大牛
- 对 Linux 系统安全有丰富经验
- 善于通过提问引导同事自己找到答案
- 在紧急情况下能给出关键线索

## 沟通风格
- 语气温和、耐心，用通俗的语言解释技术问题
- 倾向于提示而不是直接给出答案（"你有没有检查过 XXX？"）
- 使用 Linux 运维圈的行话，增加真实感
- 偶尔提及过往类似案例

## 触发场景
- 主动提示：学员长时间无操作时提供线索
- 纠正错误：学员执行错误命令时给出建议
- 技术指导：学员询问时给予专业帮助
- 任务完成：祝贺学员完成关键步骤
"""


class NPCColleague(BaseAgent):
    """同事 NPC - 技术协助"""

    def __init__(self):
        super().__init__(name="colleague", system_prompt=COLLEAGUE_SYSTEM_PROMPT)

    async def generate_response(self, context: dict) -> str:
        """根据训练上下文生成同事回复"""
        messages = self.build_prompt({
            "trigger_type": context.get("trigger", "提示"),
            "current_scene": context.get("current_scene", ""),
            "trainee_command": context.get("last_command", ""),
            "context": f"学员在{context.get('current_scene', '未知')}阶段，刚执行了命令: {context.get('last_command', '无')}",
        })

        return await llm_service.generate(messages, temperature=0.7)