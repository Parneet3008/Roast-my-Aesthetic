"""
Roast API Route — Handles image/text aesthetic analysis requests.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from services.ai_service import generate_roast
from services.database import save_roast

router = APIRouter(prefix="/api", tags=["roast"])


class RoastRequest(BaseModel):
    images: list[str] = []          # Base64-encoded images
    text_description: str = ""       # Text description of aesthetic
    intensity: str = "standard"      # gentle, standard, brutal, unhinged


class RoastResponse(BaseModel):
    id: Optional[int] = None
    roast: str
    compliment: str
    diagnosis: str
    vibe_upgrade: str
    meme_caption: str
    score: int


@router.post("/roast", response_model=RoastResponse)
async def roast_aesthetic(request: RoastRequest):
    """
    Analyze an aesthetic (images and/or text) and return an AI-generated roast.
    """
    # Validate input
    if not request.images and not request.text_description.strip():
        raise HTTPException(
            status_code=400,
            detail="Please provide at least one image or a text description of your aesthetic."
        )

    if len(request.images) > 6:
        raise HTTPException(
            status_code=400,
            detail="Maximum 6 images allowed. We can only handle so much aesthetic at once."
        )

    valid_intensities = ["gentle", "standard", "brutal", "unhinged"]
    intensity = request.intensity if request.intensity in valid_intensities else "standard"

    # Generate the roast using AI
    result = await generate_roast(
        images_base64=request.images if request.images else None,
        text_description=request.text_description,
        intensity=intensity
    )

    # Save to database (user_id=None for anonymous)
    try:
        saved = save_roast(
            user_id=None,
            image_urls="[]",
            text_input=request.text_description,
            intensity=intensity,
            roast_text=result["roast"],
            compliment_text=result["compliment"],
            diagnosis_label=result["diagnosis"],
            vibe_upgrade=result["vibe_upgrade"],
            meme_caption=result["meme_caption"],
            aesthetic_score=result["score"]
        )
        result["id"] = saved["id"]
    except Exception as e:
        print(f"Warning: Could not save roast to DB: {e}")
        result["id"] = None

    return RoastResponse(**result)
