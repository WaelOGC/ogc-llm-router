import secrets

from fastapi import FastAPI, HTTPException, Security
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field

from src.config import get_settings
from src.router import AllProvidersFailedError, LLMRouter

settings = get_settings()
router = LLMRouter(settings)
bearer = HTTPBearer(auto_error=False)

app = FastAPI(
    title="OGC LLM Router",
    description="Lightweight multi-provider LLM router with automatic fallback and cost logging. Built by OGC NewFinity.",
    version="0.2.0",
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
async def chat(
    request: ChatRequest,
    credentials: HTTPAuthorizationCredentials | None = Security(bearer),
):
    if settings.router_api_key and (
        credentials is None
        or not secrets.compare_digest(credentials.credentials.encode(), settings.router_api_key.encode())
    ):
        raise HTTPException(status_code=401, detail="Invalid or missing API key",
                            headers={"WWW-Authenticate": "Bearer"})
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
