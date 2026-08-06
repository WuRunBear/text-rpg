from fastapi import APIRouter, HTTPException

from app.models.chat import (
    ChatRequest,
    ChatResponse,
    TestConnectionRequest,
    TestConnectionResponse,
)
from app.services import llm

router = APIRouter(prefix="/api", tags=["chat"])


@router.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest) -> ChatResponse:
    try:
        return await llm.chat(req)
    except llm.LLMError as e:
        raise HTTPException(status_code=502, detail=str(e))


@router.post("/test-connection", response_model=TestConnectionResponse)
async def test_connection(req: TestConnectionRequest) -> TestConnectionResponse:
    result = await llm.test_connection(req.base_url, req.api_key, req.model_name)
    return TestConnectionResponse(**result)
