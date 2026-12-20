import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass
class Settings:
    provider_priority: list[str]
    request_timeout_ms: int
    max_retries_per_provider: int
    gemini_api_key: str
    gemini_model: str
    anthropic_api_key: str
    anthropic_model: str
    deepseek_api_key: str
    deepseek_base_url: str
    deepseek_model: str
    qwen_api_key: str
    qwen_base_url: str
    qwen_model: str
    router_api_key: str = ""


def get_settings() -> Settings:
    raw_priority = os.getenv("PROVIDER_PRIORITY", "gemini,anthropic,deepseek,qwen")
    priority = [p.strip().lower() for p in raw_priority.split(",") if p.strip()]
    return Settings(
        provider_priority=priority,
        request_timeout_ms=int(os.getenv("REQUEST_TIMEOUT_MS", "15000")),
        max_retries_per_provider=int(os.getenv("MAX_RETRIES_PER_PROVIDER", "1")),
        gemini_api_key=os.getenv("GEMINI_API_KEY", "").strip(),
        gemini_model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip(),
        anthropic_api_key=os.getenv("ANTHROPIC_API_KEY", "").strip(),
        anthropic_model=os.getenv("ANTHROPIC_MODEL", "claude-3-5-haiku-latest").strip(),
        deepseek_api_key=os.getenv("DEEPSEEK_API_KEY", "").strip(),
        deepseek_base_url=os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1").strip(),
        deepseek_model=os.getenv("DEEPSEEK_MODEL", "deepseek-chat").strip(),
        qwen_api_key=os.getenv("QWEN_API_KEY", "").strip(),
        qwen_base_url=os.getenv("QWEN_BASE_URL", "https://dashscope-intl.aliyuncs.com/compatible-mode/v1").strip(),
        qwen_model=os.getenv("QWEN_MODEL", "qwen-plus").strip(),
        router_api_key=os.getenv("ROUTER_API_KEY", "").strip(),
    )
