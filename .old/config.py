import os
from dotenv import load_dotenv

load_dotenv()

# ===== DeepSeek (OpenAI-compatible Chat Completions) =====
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
DEEPSEEK_MODEL = os.getenv("DEEPSEEK_MODEL", "deepseek-flash")
DEEPSEEK_API_URL = os.getenv(
    "DEEPSEEK_API_URL", "https://api.deepseek.com/chat/completions"
)

# ===== Server =====
SERVER_HOST = os.getenv("SERVER_HOST", "127.0.0.1")
SERVER_PORT = int(os.getenv("SERVER_PORT", "8501"))

# ===== Spam classify =====
MAX_TEXT_LEN = int(os.getenv("MAX_TEXT_LEN", "2000"))
CALL_TIMEOUT = int(os.getenv("CALL_TIMEOUT", "60"))
