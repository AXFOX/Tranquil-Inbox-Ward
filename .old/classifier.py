# classifier.py
import math
from typing import List, Optional

from deepseek_client import DeepSeekResponse


LABELS = ["A", "B", "C"]  # 顺序固定: A=正常, B=广告, C=诈骗


def softmax(logits: List[float]) -> List[float]:
    """标准 softmax"""
    m = max(logits)
    exps = [math.exp(x - m) for x in logits]
    s = sum(exps)
    return [e / s for e in exps]


def extract_probs_from_logprobs(
    deepseek_json: DeepSeekResponse,
) -> Optional[List[float]]:
    """
    将 DeepSeek 首 token logprobs 转换为 [normal, ad, scam] 概率
    返回 None 表示 logprobs 不完整，需要硬分类兜底
    """
    try:
        logprobs = deepseek_json.get("logprobs", [])
        if not logprobs:
            return None

        top_logprobs_list = logprobs[0].get("top_logprobs", [])
        if not top_logprobs_list:
            return None

        # 注意：候选里可能同时有 'B' 和 ' B'（带前导空格），规范化成同一个
        # 键会互相覆盖。精确 token 优先，缺失时才容忍空白，并取最优分。
        raw: dict[str, float] = {}
        for item in top_logprobs_list:
            if not isinstance(item, dict):
                continue
            token = str(item.get("token", ""))
            logprob = item.get("logprob")
            if logprob is None:
                continue
            raw[token] = float(logprob)

        logits: List[float] = []
        for label in LABELS:
            if label in raw:
                logits.append(raw[label])
                continue
            candidates = [
                value
                for token, value in raw.items()
                if token.strip().upper() == label
            ]
            if not candidates:
                return None
            logits.append(max(candidates))

        return softmax(logits)

    except (KeyError, IndexError, TypeError, ValueError):
        return None


def classify_from_response(deepseek_json: DeepSeekResponse) -> List[float]:
    """
    优先软分类，logprobs 不完整时用硬分类兜底
    """
    probs = extract_probs_from_logprobs(deepseek_json)

    # 软分类成功
    if probs is not None:
        return probs

    # 硬分类兜底：从响应文本中提取第一个 A/B/C
    resp = str(deepseek_json.get("response", "")).strip().upper()
    for ch in resp:
        if ch in LABELS:
            return [1.0 if label == ch else 0.0 for label in LABELS]

    # 两种方法都失败，返回均等概率
    return [1 / 3, 1 / 3, 1 / 3]
