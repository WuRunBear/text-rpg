from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    session_id: str | None = Field(default=None, description="会话ID（新模式：后端组装上下文）")
    system_prompt: str = Field(default="", description="角色系统提示词（旧模式）")
    history: list[ChatMessage] = Field(default_factory=list, description="对话历史")
    user_input: str = Field(description="用户输入")
    temperature: float | None = None
    max_tokens: int | None = None


class ChatResponse(BaseModel):
    content: str


class TestConnectionRequest(BaseModel):
    base_url: str
    api_key: str = ""
    model_name: str


class TestConnectionResponse(BaseModel):
    success: bool
    message: str
