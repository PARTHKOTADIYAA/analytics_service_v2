import uuid
from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import SQLAlchemyError

from app.models.models import UserBehaviorEvent
from app.schemas.schemas import TrackEventRequest
from app.utils.logger import logger


class AnalyticsService:
    """
    Handles inserting behavior events into user_behavior_events.
    Kept intentionally simple — analytics writes are fire-and-forget
    and must never block or error the frontend.
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def track_event(self, payload: TrackEventRequest) -> dict:
        """
        Inserts a single behavior event row.
        Returns the generated event_id so the frontend can log it if needed.
        """
        event_id = str(uuid.uuid4())
        event_time = datetime.now(timezone.utc)

        logger.info(
            "Tracking behavior event",
            extra={
                "event_type": payload.event_type.value,
                "session_id": payload.session_id,
                "user_id": payload.user_id,
                "product_id": payload.product_id,
            },
        )

        new_event = UserBehaviorEvent(
            event_id=event_id,
            event_time=event_time,
            user_id=payload.user_id,
            session_id=payload.session_id,
            event_type=payload.event_type.value,
            product_id=payload.product_id,
            page_url=payload.page_url,
            search_term=payload.search_term,
            source=payload.source,
            metadata_json=payload.metadata,
        )

        self.db.add(new_event)

        try:
            await self.db.commit()
            logger.info("Event stored successfully", extra={"event_id": event_id})
            return {"status": "ok", "event_id": event_id}

        except SQLAlchemyError as e:
            await self.db.rollback()
            logger.error("Database error storing event", extra={"error": str(e)})
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to store analytics event",
            )

        except Exception as e:
            await self.db.rollback()
            logger.exception("Unexpected error storing event")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Unexpected error: {str(e)}",
            )
