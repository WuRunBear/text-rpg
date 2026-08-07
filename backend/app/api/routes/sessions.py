from fastapi import APIRouter, HTTPException

from app.models.chat import ChatMessage
from app.models.session import Session, SessionCreate, SessionUpdate, SessionSummary
from app.services import character_store, store

router = APIRouter(prefix="/api", tags=["sessions"])


@router.post("/sessions", response_model=Session, status_code=201)
async def create_session(req: SessionCreate) -> Session:
    session = Session(
        role_id=req.role_id,
        role_name=req.role_name,
        system_prompt=req.system_prompt,
        character_id=req.character_id,
        messages=req.messages,
    )
    if req.character_id:
        card = character_store.get(req.character_id)
        if card is None:
            raise HTTPException(status_code=404, detail="角色卡不存在")
        session.role_id = card.id
        session.role_name = card.name
        if card.first_mes:
            session.messages.insert(
                0, ChatMessage(role="assistant", content=card.first_mes)
            )
    return store.create(session)


@router.get("/sessions", response_model=list[SessionSummary])
async def list_sessions() -> list[SessionSummary]:
    return store.list_sessions()


@router.get("/sessions/{session_id}", response_model=Session)
async def get_session(session_id: str) -> Session:
    session = store.get(session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="会话不存在")
    return session


@router.put("/sessions/{session_id}", response_model=Session)
async def update_session(session_id: str, req: SessionUpdate) -> Session:
    session = store.get(session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="会话不存在")
    if req.role_name is not None:
        session.role_name = req.role_name
    if req.system_prompt is not None:
        session.system_prompt = req.system_prompt
    if req.messages is not None:
        session.messages = req.messages
    if req.persona is not None:
        session.persona = req.persona
    if req.summary is not None:
        session.summary = req.summary
    if req.variables is not None:
        session.variables = req.variables
    return store.update(session)


@router.delete("/sessions/{session_id}", status_code=204)
async def delete_session(session_id: str) -> None:
    if not store.delete(session_id):
        raise HTTPException(status_code=404, detail="会话不存在")
