import requests
from src.config import OLLAMA_API_URL, OLLAMA_MODEL, LLM_TIMEOUT_SECONDS


def chat(messages, temperature=0.1, model=None):
    payload = {
        "model": model or OLLAMA_MODEL,
        "messages": messages,
        "stream": False,
        "options": {"temperature": temperature}
    }
    response = requests.post(
        f"{OLLAMA_API_URL.rstrip('/')}/api/chat",
        json=payload,
        timeout=LLM_TIMEOUT_SECONDS,
    )
    response.raise_for_status()
    return response.json()["message"]["content"].strip()
