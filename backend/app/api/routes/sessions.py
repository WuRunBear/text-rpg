from fastapi import APIRouter, HTTPException

from app.models.session import Session, SessionCreate, SessionUpdate, SessionSummary
from app.services import store

router = APIRouter(prefix="/api", tags=["sessions"])


@router.post("/sessions", response_model=Session, status_code=201)
async def create_session(req: SessionCreate) -> Session:
    return store.create(
        Session(
            role_id=req.role_id,
            role_name=req.role_name,
            system_prompt=req.system_prompt,
            messages=req.messages,
        )
    )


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
    return store.update(session)


@router.delete("/sessions/{session_id}", status_code=204)
async def delete_session(session_id: str) -> None:
    if not store.delete(session_id):
        raise HTTPException(status_code=404, detail="会话不存在")
