from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.schemas import TrackEventRequest, TrackEventResponse
from app.service.analytics_service import AnalyticsService
from app.core.database import get_db
from app.utils.logger import logger

route = APIRouter()


@route.post("/events", response_model=TrackEventResponse)
async def track_event(
    payload: TrackEventRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Receives a single behavior event from the frontend and stores it.

    Called asynchronously (fire-and-forget) from Next.js — this endpoint
    must stay fast and must never block page rendering, per the SRS
    reliability requirement (<500ms response time).
    """
    try:
        logger.append_keys(flow="track_event")
        logger.info(
            "Received analytics event",
            extra={
                "event_type": payload.event_type.value,
                "session_id": payload.session_id,
            },
        )
        service = AnalyticsService(db=db)
        response = await service.track_event(payload)
        return response

    except HTTPException as he:
        raise he

    except Exception as e:
        logger.exception("Unexpected error in track_event route")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred while storing the analytics event",
        )


@route.get("/health")
async def health_check():
    """Simple health check — used by monitoring and deploy verification."""
    return {"status": "ok", "service": "analytics-service"}
