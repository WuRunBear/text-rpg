from fastapi import APIRouter, HTTPException

from app.models.lorebook import LorebookEntry
from app.services import lorebook

router = APIRouter(prefix="/api", tags=["lorebook"])


@router.get("/lorebook", response_model=list[LorebookEntry])
async def list_lorebook() -> list[LorebookEntry]:
    return lorebook.list_entries()


@router.post("/lorebook", response_model=LorebookEntry, status_code=201)
async def create_lorebook(entry: LorebookEntry) -> LorebookEntry:
    try:
        return lorebook.create(entry)
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))


@router.put("/lorebook/{entry_id}", response_model=LorebookEntry)
async def update_lorebook(entry_id: str, entry: LorebookEntry) -> LorebookEntry:
    existing = lorebook.get(entry_id)
    if existing is None:
        raise HTTPException(status_code=404, detail="世界书条目不存在")
    entry.id = entry_id
    try:
        return lorebook.update(entry)
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))


@router.delete("/lorebook/{entry_id}", status_code=204)
async def delete_lorebook(entry_id: str) -> None:
    if not lorebook.delete(entry_id):
        raise HTTPException(status_code=404, detail="世界书条目不存在")
