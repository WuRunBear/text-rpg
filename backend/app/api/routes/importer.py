from fastapi import APIRouter, HTTPException

from pydantic import BaseModel, Field

from app.models.character import CharacterCard
from app.models.lorebook import LorebookEntry
from app.services import importer, llm

router = APIRouter(prefix="/api", tags=["import"])


class ImportPromptRequest(BaseModel):
    prompt: str
    name: str = ""


class ImportPromptResponse(BaseModel):
    characters: list[CharacterCard]
    lorebook: list[LorebookEntry] = Field(default_factory=list)


@router.post("/import/prompt", response_model=ImportPromptResponse)
async def import_prompt(req: ImportPromptRequest) -> ImportPromptResponse:
    if not req.prompt.strip():
        raise HTTPException(status_code=400, detail="设定提示词不能为空")
    try:
        characters, lorebook = await importer.extract(req.prompt, req.name)
    except ValueError as e:
        raise HTTPException(status_code=502, detail=str(e))
    except llm.LLMError as e:
        raise HTTPException(status_code=502, detail=str(e))
    return ImportPromptResponse(characters=characters, lorebook=lorebook)
