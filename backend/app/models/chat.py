from pydantic import BaseModel, ConfigDict, Field


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    session_id: str | None = Field(default=None, description="会话ID（新模式：后端组装上下文）")
    system_prompt: str = Field(default="", description="角色系统提示词（旧模式）")
    history: list[ChatMessage] = Field(default_factory=list, description="对话历史")
    user_input: str = Field(description="用户输入")
    continue_flag: bool = Field(
        default=False, alias="continue", description="续写模式（忽略 user_input，触发叙述者续写）"
    )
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
