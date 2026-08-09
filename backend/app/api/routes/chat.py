from fastapi import APIRouter, HTTPException

from app.config import get_settings
from app.models.chat import (
    ChatMessage,
    ChatRequest,
    ChatResponse,
    TestConnectionRequest,
    TestConnectionResponse,
)
from app.models.session import Session
from app.services import (
    llm,
    lorebook,
    memory,
    narrator,
    npc_store,
    prompt_builder,
    state_updater,
    story_store,
    store,
)

router = APIRouter(prefix="/api", tags=["chat"])


def _assemble_messages(
    session: Session, user_input: str, continue_flag: bool
) -> list[dict]:
    settings = get_settings()
    if session.story_id:
        story = story_store.get(session.story_id)
        if story is None:
            raise HTTPException(status_code=404, detail="故事不存在")
        npc_personas = {}
        for entry in story.cast:
            npc = npc_store.get(entry.npc_id)
            if npc is not None:
                npc_personas[entry.npc_id] = npc
        all_entries = lorebook.list_entries()
        story_entries = [
            e for e in all_entries if e.id in story.lorebook_entry_ids
        ]
        lore_entries = lorebook.select_entries(
            user_input,
            session.messages,
            story_entries,
            scan_depth=settings.scan_depth,
        )
        profile = store.get_profile()
        return narrator.build_messages(
            story=story,
            persona_name=profile.name,
            persona=session.persona or profile.persona,
            memory=session.summary,
            lore_entries=lore_entries,
            npc_personas=npc_personas,
            game_state=session.game_state,
            history=session.messages,
            user_input=user_input,
            continue_flag=continue_flag,
            max_context_tokens=settings.max_context_tokens,
        )
    if session.character_id:
        character = npc_store.get(session.character_id)
        if character is not None:
            profile = store.get_profile()
            lore_entries = lorebook.select_entries(
                user_input,
                session.messages,
                lorebook.list_entries(),
                scan_depth=settings.scan_depth,
            )
            return prompt_builder.build_messages(
                character=character,
                persona_name=profile.name,
                persona=session.persona or profile.persona,
                memory=session.summary,
                lore_entries=lore_entries,
                variables=session.variables,
                history=session.messages,
                user_input=user_input,
                max_context_tokens=settings.max_context_tokens,
            )
    if session.system_prompt:
        return prompt_builder.build_legacy(
            session.system_prompt, session.messages, user_input
        )
    raise HTTPException(status_code=400, detail="会话缺少故事或角色配置")


@router.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest) -> ChatResponse:
    if req.session_id:
        session = store.get(req.session_id)
        if session is None:
            raise HTTPException(status_code=404, detail="会话不存在")
        messages = _assemble_messages(session, req.user_input, req.continue_flag)
        try:
            content = await llm.chat_messages(messages, req.temperature, req.max_tokens)
        except llm.LLMError as e:
            raise HTTPException(status_code=502, detail=str(e))

        if session.story_id:
            story = story_store.get(session.story_id)
            user_content = (
                narrator.CONTINUE_INSTRUCTION[story.mode]
                if req.continue_flag
                else req.user_input
            )
        else:
            user_content = req.user_input
        session.messages.append(ChatMessage(role="user", content=user_content))
        session.messages.append(ChatMessage(role="assistant", content=content))
        session.prompt_tokens += prompt_builder.estimate_message_tokens(
            user_content
        )
        session.completion_tokens += prompt_builder.estimate_tokens(content)
        settings = get_settings()

        if (
            session.story_id
            and story is not None
            and story.mode == "rpg"
            and settings.state_update_enabled
        ):
            try:
                state_updater.update_game_state(
                    session,
                    content,
                    llm.chat_messages,
                    model=settings.state_update_model or None,
                )
            except Exception:
                pass

        await memory.roll(
            session,
            llm.chat_messages,
            settings.summary_threshold_tokens,
            settings.summary_chunk_messages,
            narrative=bool(session.story_id),
        )
        store.update(session)
        return ChatResponse(content=content)

    if req.system_prompt:
        try:
            return await llm.chat(req)
        except llm.LLMError as e:
            raise HTTPException(status_code=502, detail=str(e))

    raise HTTPException(status_code=400, detail="请求缺少 session_id 或 system_prompt")


@router.post("/test-connection", response_model=TestConnectionResponse)
async def test_connection(req: TestConnectionRequest) -> TestConnectionResponse:
    result = await llm.test_connection(req.base_url, req.api_key, req.model_name)
    return TestConnectionResponse(**result)
