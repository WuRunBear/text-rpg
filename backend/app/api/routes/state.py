from fastapi import APIRouter, HTTPException

from app.models.game_state import GameState
from app.services import store

router = APIRouter(prefix="/api", tags=["state"])


@router.post("/sessions/{session_id}/state", response_model=GameState)
async def create_state(session_id: str) -> GameState:
    session = store.get(session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="会话不存在")
    session.game_state = GameState()
    store.update(session)
    return session.game_state


@router.get("/sessions/{session_id}/state", response_model=GameState)
async def get_state(session_id: str) -> GameState:
    session = store.get(session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="会话不存在")
    return session.game_state


@router.put("/sessions/{session_id}/state", response_model=GameState)
async def update_state(session_id: str, state: GameState) -> GameState:
    session = store.get(session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="会话不存在")
    session.game_state = state
    store.update(session)
    return session.game_state
