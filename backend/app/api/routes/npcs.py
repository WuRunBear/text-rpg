from fastapi import APIRouter, HTTPException

from app.models.npc import Npc, NpcCreate
from app.services import npc_store

router = APIRouter(prefix="/api", tags=["npcs"])


@router.get("/npcs", response_model=list[Npc])
async def list_npcs() -> list[Npc]:
    return npc_store.list_npcs()


@router.post("/npcs", response_model=Npc, status_code=201)
async def create_npc(req: NpcCreate) -> Npc:
    npc = Npc(
        id=req.id or "",
        name=req.name,
        role=req.role,
        description=req.description,
        personality=req.personality,
        scenario=req.scenario,
        first_mes=req.first_mes,
        mes_example=req.mes_example,
        system_prompt=req.system_prompt,
        post_history_instructions=req.post_history_instructions,
        creator_notes=req.creator_notes,
        alternate_greetings=req.alternate_greetings,
        tags=req.tags,
        avatar_img=req.avatar_img,
        extensions=req.extensions,
    )
    try:
        return npc_store.create(npc)
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))


@router.get("/npcs/{npc_id}", response_model=Npc)
async def get_npc(npc_id: str) -> Npc:
    npc = npc_store.get(npc_id)
    if npc is None:
        raise HTTPException(status_code=404, detail="NPC 不存在")
    return npc


@router.put("/npcs/{npc_id}", response_model=Npc)
async def update_npc(npc_id: str, req: NpcCreate) -> Npc:
    npc = npc_store.get(npc_id)
    if npc is None:
        raise HTTPException(status_code=404, detail="NPC 不存在")
    data = req.model_dump(exclude_unset=True)
    for field, value in data.items():
        setattr(npc, field, value)
    npc.id = npc_id
    try:
        return npc_store.update(npc)
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))


@router.delete("/npcs/{npc_id}", status_code=204)
async def delete_npc(npc_id: str) -> None:
    if not npc_store.delete(npc_id):
        raise HTTPException(status_code=404, detail="NPC 不存在")


@router.get("/characters", response_model=list[Npc])
async def list_characters_alias() -> list[Npc]:
    return npc_store.list_npcs()


@router.get("/characters/{character_id}", response_model=Npc)
async def get_character_alias(character_id: str) -> Npc:
    npc = npc_store.get(character_id)
    if npc is None:
        raise HTTPException(status_code=404, detail="NPC 不存在")
    return npc
