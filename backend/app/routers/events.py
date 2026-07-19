from typing import Any

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from app.services.event_service import EventService

router = APIRouter(prefix="/events", tags=["events"])


class EventCreate(BaseModel):
    event: str = Field(min_length=1, max_length=120)
    user: str = Field(min_length=1, max_length=120)
    ip: str | None = None
    details: dict[str, Any] = Field(default_factory=dict)


@router.post("", status_code=201)
def create_event(payload: EventCreate) -> dict[str, Any]:
    doc = EventService().log_event(
        event=payload.event,
        user=payload.user,
        ip=payload.ip,
        details=payload.details,
    )
    if doc is None:
        raise HTTPException(status_code=503, detail="MongoDB nicht erreichbar")
    return doc


@router.get("")
def list_events(limit: int = Query(default=50, ge=1, le=200)) -> list[dict[str, Any]]:
    return EventService().list_events(limit=limit)
