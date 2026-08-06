from fastapi import APIRouter

from app.models.game_state import GameState

router = APIRouter(prefix="/api", tags=["state"])

_sessions: dict[str, GameState] = {}


@router.post("/sessions/{session_id}/state", response_model=GameState)
async def create_state(session_id: str) -> GameState:
    state = GameState()
    _sessions[session_id] = state
    return state


@router.get("/sessions/{session_id}/state", response_model=GameState)
async def get_state(session_id: str) -> GameState:
    state = _sessions.get(session_id)
    if state is None:
        state = GameState()
        _sessions[session_id] = state
    return state


@router.put("/sessions/{session_id}/state", response_model=GameState)
async def update_state(session_id: str, state: GameState) -> GameState:
    _sessions[session_id] = state
    return state
