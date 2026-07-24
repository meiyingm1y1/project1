"""LLM 调用封装 - 支持 Mock 模式（无 API Key 时可用）"""
from typing import Optional
from app.config import settings


class LLMService:
    """统一的 LLM 调用服务（支持模拟模式）"""

    def __init__(self):
        self.provider = settings.LLM_PROVIDER
        self.api_key = settings.LLM_API_KEY
        self.model = settings.LLM_MODEL
        self.base_url = settings.LLM_BASE_URL
        self.is_mock = self.provider == "mock" or not self.api_key

    async def generate(self, messages: list[dict], temperature: float = 0.7) -> str:
        """生成 LLM 回复"""
        if self.is_mock:
            return self._mock_reply(messages)
        return await self._real_generate(messages, temperature)

    async def _real_generate(self, messages: list[dict], temperature: float) -> str:
        """真实的 LLM API 调用"""
        # TODO: 接入 LangChain
        # if self.provider == "openai":
        #     from langchain_openai import ChatOpenAI
        #     llm = ChatOpenAI(model=self.model, api_key=self.api_key, temperature=temperature)
        #     return llm.invoke(messages).content
        return self._mock_reply(messages)

    def _mock_reply(self, messages: list[dict]) -> str:
        """模拟回复（无 LLM 时使用）"""
        # 从消息中提取上下文
        context = ""
        for msg in messages:
            if msg["role"] == "user":
                context += str(msg.get("content", ""))

        # 基于关键词生成模拟回复
        context_lower = context.lower()

        if "领导" in context or "leader" in context:
            if "催促" in context or "进度" in context:
                return "进度怎么样了？上面在盯着呢，2小时内必须搞定！"
            if "错误" in context or "失败" in context:
                return "怎么搞的？这么基础的问题都出错了！赶紧排查！"
            return "小王，情况紧急，系统被黑了，必须在2小时内给我搞定！"

        if "同事" in context or "colleague" in context:
            if "SUID" in context or "提权" in context:
                return "你试试用 find / -perm -4000 看看有没有异常的 SUID 文件，攻击者经常用这个提权。"
            if "进程" in context or "恶意" in context:
                return "看看 ps -aux 里有没有 CPU 占用异常的进程，注意看名称奇怪的。"
            return "老哥，需要帮忙吗？建议你先从系统进程排查开始。"

        if "媒体" in context or "media" in context:
            return "据匿名消息源透露，贵单位系统存在严重安全漏洞。请问你们是否已经采取了应急措施？"

        if "评估" in context or "scoring" in context:
            return "评估完成。整体表现良好，建议加强系统审计意识。"

        return "收到你的信息，继续推进。" if "user" in str(messages) else "了解。"


llm_service = LLMService()