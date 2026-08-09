from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import (
    auth,
    chat,
    importer,
    lorebook,
    npcs,
    profile,
    sessions,
    state,
    stories,
)
from app.config import get_settings
from app.services import npc_store
from app.services.auth import require_auth

settings = get_settings()

npc_store.migrate_legacy()

app = FastAPI(title="Text RPG Backend", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(chat.router, dependencies=[Depends(require_auth)])
app.include_router(state.router, dependencies=[Depends(require_auth)])
app.include_router(sessions.router, dependencies=[Depends(require_auth)])
app.include_router(npcs.router, dependencies=[Depends(require_auth)])
app.include_router(stories.router, dependencies=[Depends(require_auth)])
app.include_router(lorebook.router, dependencies=[Depends(require_auth)])
app.include_router(profile.router, dependencies=[Depends(require_auth)])
app.include_router(importer.router, dependencies=[Depends(require_auth)])


@app.get("/api/health")
async def health() -> dict:
    return {"status": "ok"}
