from fastapi import APIRouter, HTTPException

from app.models.story import Story, StoryCreate
from app.services import story_store

router = APIRouter(prefix="/api", tags=["stories"])


@router.get("/stories", response_model=list[Story])
async def list_stories() -> list[Story]:
    return story_store.list_stories()


@router.post("/stories", response_model=Story, status_code=201)
async def create_story(req: StoryCreate) -> Story:
    story = Story(
        id=req.id or "",
        title=req.title,
        mode=req.mode,
        viewpoint=req.viewpoint,
        genre=req.genre,
        world_setting=req.world_setting,
        style=req.style,
        opening=req.opening,
        protagonist=req.protagonist,
        system_prompt=req.system_prompt,
        post_history_instructions=req.post_history_instructions,
        cast=req.cast,
        lorebook_entry_ids=req.lorebook_entry_ids,
        tags=req.tags,
        avatar_img=req.avatar_img,
        extensions=req.extensions,
    )
    try:
        return story_store.create(story)
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))


@router.get("/stories/{story_id}", response_model=Story)
async def get_story(story_id: str) -> Story:
    story = story_store.get(story_id)
    if story is None:
        raise HTTPException(status_code=404, detail="故事不存在")
    return story


@router.put("/stories/{story_id}", response_model=Story)
async def update_story(story_id: str, req: StoryCreate) -> Story:
    story = story_store.get(story_id)
    if story is None:
        raise HTTPException(status_code=404, detail="故事不存在")
    data = req.model_dump(exclude_unset=True)
    for field, value in data.items():
        setattr(story, field, value)
    story.id = story_id
    try:
        return story_store.update(story)
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))


@router.delete("/stories/{story_id}", status_code=204)
async def delete_story(story_id: str) -> None:
    if not story_store.delete(story_id):
        raise HTTPException(status_code=404, detail="故事不存在")
