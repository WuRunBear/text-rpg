from fastapi import APIRouter, HTTPException

from app.models.profile import Profile, ProfileUpdate
from app.services import store

router = APIRouter(prefix="/api", tags=["profile"])


@router.get("/profile", response_model=Profile)
async def get_profile() -> Profile:
    return store.get_profile()


@router.put("/profile", response_model=Profile)
async def update_profile(req: ProfileUpdate) -> Profile:
    profile = store.get_profile()
    if req.name is not None:
        profile.name = req.name
    if req.persona is not None:
        profile.persona = req.persona
    return store.update_profile(profile)
