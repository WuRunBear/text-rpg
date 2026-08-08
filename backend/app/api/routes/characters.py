from fastapi import APIRouter, HTTPException

from app.models.character import CharacterCard, CharacterCardCreate
from app.services import character_store

router = APIRouter(prefix="/api", tags=["characters"])


@router.get("/characters", response_model=list[CharacterCard])
async def list_characters() -> list[CharacterCard]:
    return character_store.list_cards()


@router.post("/characters", response_model=CharacterCard, status_code=201)
async def create_character(req: CharacterCardCreate) -> CharacterCard:
    card = CharacterCard(
        id=req.id or "",
        name=req.name,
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
        return character_store.create(card)
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))


@router.get("/characters/{character_id}", response_model=CharacterCard)
async def get_character(character_id: str) -> CharacterCard:
    card = character_store.get(character_id)
    if card is None:
        raise HTTPException(status_code=404, detail="角色卡不存在")
    return card


@router.put("/characters/{character_id}", response_model=CharacterCard)
async def update_character(
    character_id: str, req: CharacterCardCreate
) -> CharacterCard:
    card = character_store.get(character_id)
    if card is None:
        raise HTTPException(status_code=404, detail="角色卡不存在")
    data = req.model_dump(exclude_unset=True)
    for field, value in data.items():
        setattr(card, field, value)
    card.id = character_id
    try:
        return character_store.update(card)
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))


@router.delete("/characters/{character_id}", status_code=204)
async def delete_character(character_id: str) -> None:
    if not character_store.delete(character_id):
        raise HTTPException(status_code=404, detail="角色卡不存在")
