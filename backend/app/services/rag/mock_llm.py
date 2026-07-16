"""Mock LLM used when no API key is configured.

Returns clearly-labeled placeholder text that still demonstrates the
end-to-end flow (it echoes back retrieved context so the UI can show
something meaningful during local development / demos).
"""
from app.services.rag.llm_base import LLMProvider


class MockLLMProvider(LLMProvider):
    name = "mock"

    def complete(self, system_prompt: str, user_prompt: str, max_tokens: int = 1500) -> str:
        preview = user_prompt.strip()
        if len(preview) > 600:
            preview = preview[:600] + "..."
        return (
            "[MOCK LLM RESPONSE — no OPENAI_API_KEY / ANTHROPIC_API_KEY configured]\n\n"
            "This is a demo placeholder. Configure LLM_PROVIDER and an API key in .env "
            "to generate real analysis. Below is the prompt context that would have been "
            "sent to a real model, so you can verify retrieval is working:\n\n"
            f"{preview}"
        )
