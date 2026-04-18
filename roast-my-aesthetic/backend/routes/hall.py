"""
Hall of Fame API Routes — Community roasts leaderboard.
"""

from fastapi import APIRouter, HTTPException, Header
from pydantic import BaseModel
from typing import Optional
from services.database import get_hall_of_fame, publish_roast, vote_on_roast, get_roast_by_id
from routes.auth import decode_token

router = APIRouter(prefix="/api/hall-of-fame", tags=["hall-of-fame"])


class PublishRequest(BaseModel):
    roast_id: int


class VoteRequest(BaseModel):
    vote_type: str = "up"  # "up" or "down"


def get_user_id_from_header(authorization: str) -> Optional[int]:
    """Extract user ID from auth header, return None if not authenticated."""
    if not authorization or not authorization.startswith("Bearer "):
        return None
    try:
        token = authorization.replace("Bearer ", "")
        payload = decode_token(token)
        return payload["user_id"]
    except Exception:
        return None


@router.get("")
async def list_hall_of_fame(limit: int = 20, offset: int = 0):
    """Get the Hall of Fame — top published roasts ranked by votes."""
    if limit > 50:
        limit = 50

    roasts = get_hall_of_fame(limit=limit, offset=offset)

    return {
        "roasts": roasts,
        "total": len(roasts),
        "limit": limit,
        "offset": offset
    }


@router.post("/publish")
async def publish_to_hall(request: PublishRequest, authorization: str = Header(default="")):
    """Publish a roast to the Hall of Fame (requires auth)."""
    user_id = get_user_id_from_header(authorization)
    if not user_id:
        raise HTTPException(status_code=401, detail="You must be logged in to publish a roast")

    roast = get_roast_by_id(request.roast_id)
    if not roast:
        raise HTTPException(status_code=404, detail="Roast not found")

    if roast["user_id"] != user_id:
        raise HTTPException(status_code=403, detail="You can only publish your own roasts")

    if roast["is_published"]:
        raise HTTPException(status_code=400, detail="This roast is already published")

    updated = publish_roast(request.roast_id, user_id)
    return {"message": "Roast published to Hall of Fame! 🏆", "roast": updated}


@router.post("/{roast_id}/vote")
async def vote(roast_id: int, request: VoteRequest, authorization: str = Header(default="")):
    """Vote on a published roast (requires auth)."""
    user_id = get_user_id_from_header(authorization)
    if not user_id:
        raise HTTPException(status_code=401, detail="You must be logged in to vote")

    roast = get_roast_by_id(roast_id)
    if not roast:
        raise HTTPException(status_code=404, detail="Roast not found")

    if not roast["is_published"]:
        raise HTTPException(status_code=400, detail="Can only vote on published roasts")

    if request.vote_type not in ["up", "down"]:
        raise HTTPException(status_code=400, detail="Vote type must be 'up' or 'down'")

    updated = vote_on_roast(roast_id, user_id, request.vote_type)
    return {"message": "Vote recorded!", "roast": updated}


@router.get("/{roast_id}")
async def get_single_roast(roast_id: int):
    """Get a single roast by ID."""
    roast = get_roast_by_id(roast_id)
    if not roast:
        raise HTTPException(status_code=404, detail="Roast not found")
    return roast
