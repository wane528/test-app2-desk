"""
DeepSeek LLM 客户端
"""
import os
from typing import Optional, List, Dict, Any

from openai import OpenAI

from app.core.config import settings


class DeepSeekClient:
    """DeepSeek LLM 客户端"""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: str = None,
        model: str = None
    ):
        self.api_key = api_key or settings.DEEPSEEK_API_KEY
        self.base_url = base_url or settings.DEEPSEEK_BASE_URL
        self.model = model or settings.DEEPSEEK_MODEL

        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.base_url
        )

    def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.3,
        max_tokens: int = 4096
    ) -> str:
        """生成文本"""
        messages = []

        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})

        messages.append({"role": "user", "content": prompt})

        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens
        )

        return response.choices[0].message.content

    def generate_with_context(
        self,
        prompt: str,
        facts: List[Dict[str, Any]],
        evidences: List[Dict[str, Any]],
        system_prompt: Optional[str] = None
    ) -> str:
        """基于事实和证据生成文本（防止幻觉）"""

        constraint_prompt = """你是一个专业的财务分析师，负责撰写财务分析报告。

**重要约束**：
1. 你只能使用提供的【事实数据】和【证据文本】来撰写报告
2. 所有数字必须来自【事实数据】，禁止编造或估算任何数字
3. 每个关键论断必须有【证据文本】支撑
4. 如果某些信息缺失，请明确标注"数据缺失"而非猜测
5. 保持客观、专业的分析风格

【事实数据】：
{facts_text}

【证据文本】：
{evidences_text}

请根据以上信息，完成用户要求的分析任务。"""

        facts_text = "\n".join([
            f"- {f['name']}: {f['value']} {f.get('unit', '')} (来源: {f.get('source', '年报')})"
            for f in facts
        ])

        evidences_text = "\n".join([
            f"- [{e['section']}] {e['text'][:200]}..."
            for e in evidences[:10]
        ])

        full_system_prompt = constraint_prompt.format(
            facts_text=facts_text,
            evidences_text=evidences_text
        )

        return self.generate(
            prompt=prompt,
            system_prompt=full_system_prompt,
            temperature=0.3
        )


def get_llm_client() -> DeepSeekClient:
    """获取 LLM 客户端实例"""
    return DeepSeekClient()