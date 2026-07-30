import os
import re
from typing import Optional

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_openai import ChatOpenAI


def normalize_base_url(url: str) -> str:
    """OpenAI SDK expects .../v1 — not .../v1/chat/completions."""
    url = (url or "").strip().rstrip("/")
    if not url:
        return ""
    url = re.sub(r"/chat/completions/?$", "", url, flags=re.IGNORECASE)
    url = re.sub(r"/completions/?$", "", url, flags=re.IGNORECASE)
    return url.rstrip("/")


def get_llm(
    api_key: Optional[str] = None,
    model: Optional[str] = None,
    base_url: Optional[str] = None,
    temperature: Optional[float] = None,
) -> BaseChatModel:
    """Instancia chat model compatível com OpenAI / endpoints custom."""
    api_key = api_key or os.getenv("LLM_API_KEY", "")
    model = model or os.getenv("LLM_MODEL", "gpt-4o-mini")
    base_url = normalize_base_url(base_url or os.getenv("LLM_BASE_URL", ""))

    if temperature is None:
        try:
            temperature = float(os.getenv("LLM_TEMPERATURE", "0.85"))
        except ValueError:
            temperature = 0.85

    kwargs: dict = {
        "model": model,
        "temperature": temperature,
        "api_key": api_key or "dummy-key",
    }

    if base_url:
        kwargs["base_url"] = base_url

    if "openrouter.ai" in base_url:
        kwargs["default_headers"] = {
            "HTTP-Referer": os.getenv("LLM_SITE_URL", "http://localhost:3000"),
            "X-Title": os.getenv("LLM_SITE_NAME", "Blamebait"),
        }

    return ChatOpenAI(**kwargs)
