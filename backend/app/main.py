from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import (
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

app.include_router(chat.router)
app.include_router(state.router)
app.include_router(sessions.router)
app.include_router(npcs.router)
app.include_router(stories.router)
app.include_router(lorebook.router)
app.include_router(profile.router)
app.include_router(importer.router)


@app.get("/api/health")
async def health() -> dict:
    return {"status": "ok"}
