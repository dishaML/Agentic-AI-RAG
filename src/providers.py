"""Allowed API destinations and the corresponding onboarding instructions."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Provider:
    endpoint: str
    model: str
    console: str
    details: str
    steps: str
    terms: str

PROVIDERS = {
    "NVIDIA NIM (Nemotron)": Provider("https://integrate.api.nvidia.com/v1/chat/completions","nvidia/nemotron-3-ultra-550b-a55b","https://build.nvidia.com/nvidia/nemotron-3-ultra-550b-a55b/build","https://build.nvidia.com/models","Sign in to NVIDIA Build, open the model's Build tab, then choose Generate API Key for the hosted prototype endpoint.","Prototype access may be free and rate-limited; check current availability for your account."),
    "Anthropic (Claude)": Provider("https://api.anthropic.com/v1/messages","claude-haiku-5-5","https://platform.claude.com/settings/keys","https://platform.claude.com/docs/en/about-claude/models/overview","Sign in to Claude Console, choose a workspace, check its billing settings, then create and copy a key under API Keys.","Generally paid. A Claude chat subscription does not include API usage."),
    "OpenAI (GPT)": Provider("https://api.openai.com/v1/chat/completions","gpt-4.1-mini","https://platform.openai.com/api-keys","https://platform.openai.com/docs/models","Sign in to the API platform, select a project, configure API billing, then choose Create new secret key. Allow model requests for this project.","Generally paid. ChatGPT subscriptions and API billing are separate."),
    "Google (Gemini)": Provider("https://generativelanguage.googleapis.com/v1beta/openai/chat/completions","gemini-3.5-flash-lite","https://aistudio.google.com/apikey","https://ai.google.dev/gemini-api/docs/pricing","Sign in to Google AI Studio, select or create a project, then create and copy its Gemini API key.","Some models have a free tier. Check region, quota, and data-use terms before uploading coursework."),
    "Groq": Provider("https://api.groq.com/openai/v1/chat/completions","openai/gpt-oss-20b","https://console.groq.com/keys","https://console.groq.com/docs/rate-limits","Sign in to GroqCloud, open API Keys in your organization, create a named key, and check which models your plan allows.","Free-plan access has model-specific limits; the API key itself does not guarantee free usage."),
    "OpenRouter (free router)": Provider("https://openrouter.ai/api/v1/chat/completions","openrouter/free","https://openrouter.ai/settings/keys","https://openrouter.ai/openrouter/free","Sign in to OpenRouter, create a key in Settings → API Keys, and leave the model set to openrouter/free to route to available free models.","Availability varies. OpenRouter forwards requests to an inference provider; switching to a paid model can incur charges."),
}
