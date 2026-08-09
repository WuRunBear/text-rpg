import httpx

from app.config import get_settings
from app.models.chat import ChatMessage, ChatRequest, ChatResponse


class LLMError(Exception):
    pass


def _build_payload(
    messages: list[dict],
    temperature: float | None,
    max_tokens: int | None,
    json_mode: bool = False,
    model: str | None = None,
) -> dict:
    settings = get_settings()
    payload: dict = {
        "model": model or settings.llm_model,
        "messages": messages,
    }
    if temperature is not None:
        payload["temperature"] = temperature
    elif settings.llm_temperature is not None:
        payload["temperature"] = settings.llm_temperature
    if max_tokens is not None:
        payload["max_tokens"] = max_tokens
    elif settings.llm_max_tokens is not None:
        payload["max_tokens"] = settings.llm_max_tokens
    if json_mode:
        payload["response_format"] = {"type": "json_object"}
    return payload


async def chat_messages(
    messages: list[dict],
    temperature: float | None = None,
    max_tokens: int | None = None,
    json_mode: bool = False,
    model: str | None = None,
) -> str:
    settings = get_settings()
    if not settings.llm_api_key:
        raise LLMError("未配置 LLM_API_KEY，请在 backend/.env 中配置")

    url = settings.llm_base_url.rstrip("/") + "/chat/completions"
    payload = _build_payload(messages, temperature, max_tokens, json_mode, model)

    try:
        async with httpx.AsyncClient(timeout=120) as client:
            res = await client.post(
                url,
                json=payload,
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {settings.llm_api_key}",
                },
            )
    except httpx.HTTPError as e:
        raise LLMError(f"请求 LLM API 失败: {e}") from e

    if res.status_code != 200:
        raise LLMError(f"LLM API HTTP {res.status_code}: {res.text[:300]}")

    data = res.json()
    choices = data.get("choices") or []
    if not choices:
        raise LLMError("响应格式异常：未找到 choices 字段")
    content = choices[0].get("message", {}).get("content", "")
    if not content:
        raise LLMError("模型未返回内容")
    return content


async def chat(req: ChatRequest) -> ChatResponse:
    messages: list[dict] = [{"role": "system", "content": req.system_prompt}]
    messages.extend(
        {"role": m.role, "content": m.content}
        for m in (req.history or [])
        if m.role in ("user", "assistant")
    )
    messages.append({"role": "user", "content": req.user_input})
    content = await chat_messages(messages, req.temperature, req.max_tokens)
    return ChatResponse(content=content)


async def test_connection(base_url: str, api_key: str, model_name: str) -> dict:
    settings = get_settings()
    if not settings.llm_api_key:
        return {"success": False, "message": "未配置 LLM_API_KEY，请在 backend/.env 中配置"}
    url = settings.llm_base_url.rstrip("/") + "/chat/completions"
    payload = {
        "model": model_name or settings.llm_model,
        "messages": [{"role": "user", "content": "你好"}],
        "max_tokens": 50,
        "temperature": 0.5,
    }
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            res = await client.post(
                url,
                json=payload,
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {settings.llm_api_key}",
                },
            )
    except httpx.HTTPError as e:
        return {"success": False, "message": f"连接失败: {e}"}

    if res.status_code != 200:
        return {"success": False, "message": f"HTTP {res.status_code}: {res.text[:200]}"}

    data = res.json()
    choices = data.get("choices") or []
    if choices:
        reply = choices[0].get("message", {}).get("content", "") or ""
        return {"success": True, "message": f"连接成功！模型回复：{reply[:50]}"}
    return {"success": False, "message": "响应格式异常：未找到 choices 字段"}
