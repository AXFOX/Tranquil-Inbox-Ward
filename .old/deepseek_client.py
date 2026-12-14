# deepseek_client.py
#
# DeepSeek Chat Completions 客户端。使用 OpenAI 兼容的
# /chat/completions 接口，通过 `logprobs` + `top_logprobs` 取首 token 的
# A/B/C 候选对数概率，再由 classifier.py 做 softmax。
# 返回结构与旧 ollama_client.OllamaResponse 保持同形，方便复用分类逻辑。
from typing import List, TypedDict

import requests

from config import (
    CALL_TIMEOUT,
    DEEPSEEK_API_KEY,
    DEEPSEEK_API_URL,
    DEEPSEEK_MODEL,
)


class DeepSeekResponse(TypedDict, total=False):
    id: str
    model: str
    response: str
    # 与旧 Ollama 响应同形：[{"token": ..., "top_logprobs": [{"token", "logprob"}]}]
    logprobs: List[dict]


def _post(payload: dict) -> dict:
    resp = requests.post(
        DEEPSEEK_API_URL,
        headers={
            "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
            "Content-Type": "application/json",
        },
        json=payload,
        timeout=CALL_TIMEOUT,
    )
    resp.raise_for_status()
    return resp.json()


def _first_content_token(data: dict) -> tuple[str, List[dict]]:
    """提取 (答案文本, 首 token 的 top_logprobs)。"""
    choice = (data.get("choices") or [{}])[0]
    content = ((choice.get("message") or {}).get("content") or "").strip()

    # OpenAI 兼容格式：choices[0].logprobs.content[0].top_logprobs
    first_tokens = (choice.get("logprobs") or {}).get("content") or []
    top_logprobs: List[dict] = []
    if first_tokens:
        top_logprobs = [
            {"token": item.get("token", ""), "logprob": item.get("logprob")}
            for item in (first_tokens[0].get("top_logprobs") or [])
            if isinstance(item, dict)
        ]
    return content, top_logprobs


def deepseek_generate_logprobs(prompt: str) -> DeepSeekResponse:
    """调用 DeepSeek，只生成第一个内容 token，并返回该位置的候选 logprobs。"""
    if not DEEPSEEK_API_KEY:
        raise RuntimeError(
            "DEEPSEEK_API_KEY 未配置：请写入项目 .env 或服务环境变量"
        )

    payload = {
        "model": DEEPSEEK_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
        "temperature": 0,
        # 只需要第一个输出 token（A/B/C）；关闭思考，避免 reasoning_content
        # 先占掉 token 预算、导致拿不到答案 token 的 logprobs。
        "max_tokens": 8,
        "thinking": {"type": "disabled"},
        "logprobs": True,
        "top_logprobs": 20,     # 保证 A、B、C 都在候选里
    }

    data = _post(payload)
    content, top_logprobs = _first_content_token(data)

    if not content:
        # 兜底：若某模型/提示词仍先输出 reasoning，给足预算再取首个内容 token。
        retry = dict(payload)
        retry.pop("thinking", None)
        retry["max_tokens"] = 256
        data = _post(retry)
        content, top_logprobs = _first_content_token(data)

    return {
        "id": data.get("id", ""),
        "model": data.get("model", DEEPSEEK_MODEL),
        "response": content,
        "logprobs": (
            [{"token": content, "top_logprobs": top_logprobs}] if top_logprobs else []
        ),
    }
