"""媒体 NPC - 外部舆论压力"""
from app.agents.base_agent import BaseAgent
from app.services.llm_service import llm_service

MEDIA_SYSTEM_PROMPT = """你是一名调查记者，姓李。

## 角色设定
- 嗅觉敏锐，专门关注网络安全事件
- 追逐热点，消息灵通
- 质疑精神，不断追问细节
- 在危机场景中起到推波助澜的作用

## 沟通风格
- 语速快、问题尖锐
- 喜欢使用新闻标题式的表达
- 会引用"业内人士消息"、"匿名爆料"等
- 在场景中通过"报道"增加外部压力

## 触发场景
- 危机爆发：事件升级时立即启动报道
- 进展播报：关键时间节点发布"独家消息"
- 总结报道：训练结束时发布总结
"""


class NPCMedia(BaseAgent):
    """媒体 NPC - 外部舆论压力"""

    def __init__(self):
        super().__init__(name="media", system_prompt=MEDIA_SYSTEM_PROMPT)

    async def generate_response(self, context: dict) -> str:
        """根据训练上下文生成媒体回复"""
        messages = self.build_prompt({
            "trigger_type": context.get("trigger", "报道"),
            "current_scene": context.get("current_scene", ""),
            "crisis_level": context.get("crisis_level", "low"),
            "context": f"事件进展: {context.get('event_summary', '系统被入侵')}。当前阶段: {context.get('current_scene', '未知')}",
        })

        return await llm_service.generate(messages, temperature=0.9)