# spam_check.py

from config import MAX_TEXT_LEN
from prompt import SPAM_CLASSIFY_PROMPT
from deepseek_client import deepseek_generate_logprobs
from classifier import classify_from_response  # 使用软分类优先

def _truncate_text(text: str) -> str:
    """超过 MAX_TEXT_LEN 截断"""
    if len(text) <= MAX_TEXT_LEN:
        return text
    return text[:MAX_TEXT_LEN]

def check_spam(text: str) -> dict:
    """
    核心函数：输入邮件文本，返回 spam_block 兼容结构
    输出格式：
    {
        "predictions": [
            [normal_prob, ad_prob, scam_prob]
        ]
    }
    """
    text = text.strip()
    text = _truncate_text(text)

    prompt = SPAM_CLASSIFY_PROMPT.format(email=text)

    deepseek_resp = deepseek_generate_logprobs(prompt)

    # 使用 classify_from_response 做软分类，硬分类兜底
    probs = classify_from_response(deepseek_resp)

    return {
        "predictions": [
            probs  # [normal, ad, scam]
        ]
    }
