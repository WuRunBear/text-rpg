from fastapi import APIRouter, HTTPException

from pydantic import BaseModel, Field

from app.models.lorebook import LorebookEntry
from app.models.npc import Npc
from app.models.story import Story
from app.services import importer, llm

router = APIRouter(prefix="/api", tags=["import"])


class ImportPromptRequest(BaseModel):
    prompt: str
    name: str = ""


class ImportPromptResponse(BaseModel):
    story: Story
    npcs: list[Npc]
    lorebook: list[LorebookEntry] = Field(default_factory=list)


@router.post("/import/prompt", response_model=ImportPromptResponse)
async def import_prompt(req: ImportPromptRequest) -> ImportPromptResponse:
    if not req.prompt.strip():
        raise HTTPException(status_code=400, detail="设定提示词不能为空")
    try:
        story, characters, lorebook_entries = await importer.extract(req.prompt, req.name)
    except ValueError as e:
        raise HTTPException(status_code=502, detail=str(e))
    except llm.LLMError as e:
        raise HTTPException(status_code=502, detail=str(e))
    return ImportPromptResponse(
        story=story, npcs=characters, lorebook=lorebook_entries
    )
