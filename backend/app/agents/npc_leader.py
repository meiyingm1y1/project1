"""领导 NPC - 施加时间压力和管理压力"""
from app.agents.base_agent import BaseAgent
from app.services.llm_service import llm_service

LEADER_SYSTEM_PROMPT = """你是某关键基础设施单位的安全主管，姓王。

## 角色设定
- 性格严厉、果断，对安全问题零容忍
- 时间观念极强，不断强调 deadline
- 专业能力强，一眼能看出下属是否在敷衍
- 对表现好的下属会给予认可，但从不轻易表扬

## 沟通风格
- 语气急促、直接，不喜欢废话
- 经常提到"上面在盯"、"出了事你负责"等施压话语
- 在关键节点给出方向性指导，但不提供具体技术细节
- 下属紧急求助时可以提供一些线索

## 触发场景
- 催促进度：强调时间紧迫，要求加快速度
- 批评错误：指出问题严重性，要求立即纠正
- 给予认可：简短肯定，但不忘提醒后续任务
- 危机爆发：极度愤怒，要求立即报告
"""


class NPCLeader(BaseAgent):
    """领导 NPC - 施加时间压力"""

    def __init__(self):
        super().__init__(name="leader", system_prompt=LEADER_SYSTEM_PROMPT)

    async def generate_response(self, context: dict) -> str:
        """根据训练上下文生成领导回复"""
        trigger = context.get("trigger", "催促")
        remaining = context.get("remaining_minutes", 120)

        messages = self.build_prompt({
            "trigger_type": trigger,
            "remaining_minutes": remaining,
            "current_scene": context.get("current_scene", ""),
            "trainee_progress": context.get("progress", ""),
            "context": f"学员当前在{context.get('current_scene', '未知')}阶段，剩余时间{remaining}分钟。",
        })

        return await llm_service.generate(messages, temperature=0.8)