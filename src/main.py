from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from src.config import get_settings
from src.router import AllProvidersFailedError, LLMRouter

settings = get_settings()
router = LLMRouter(settings)

app = FastAPI(
    title="OGC LLM Router",
    description="Lightweight multi-provider LLM router with automatic fallback and cost logging. Built by OGC NewFinity.",
    version="0.1.0",
)


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    messages: list[ChatMessage]
    fallback_order: list[str] | None = None
    max_tokens: int = Field(default=512, ge=1, le=8192)
    temperature: float = Field(default=0.2, ge=0.0, le=2.0)


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "active_providers": router.active_providers(),
    }


@app.post("/v1/chat")
async def chat(request: ChatRequest):
    if not router.active_providers():
        raise HTTPException(
            status_code=503,
            detail="No LLM providers are configured. Add at least one API key in .env.",
        )

    try:
        return await router.route(
            messages=[m.model_dump() for m in request.messages],
            fallback_order=request.fallback_order,
            max_tokens=request.max_tokens,
            temperature=request.temperature,
        )
    except AllProvidersFailedError as exc:
        raise HTTPException(
            status_code=502,
            detail={"error": "All providers failed", "summary": exc.summary},
        )
