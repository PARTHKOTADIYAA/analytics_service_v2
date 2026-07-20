from enum import Enum
from typing import Any, Dict, Optional
from pydantic import BaseModel, Field


class EventType(str, Enum):
    PRODUCT_VIEW = "product_view"
    SEARCH = "search"
    ADD_TO_CART = "add_to_cart"
    REMOVE_FROM_CART = "remove_from_cart"
    CHECKOUT_STARTED = "checkout_started"
    PURCHASE_COMPLETED = "purchase_completed"
    PAYMENT_FAILED = "payment_failed"
    PAGE_VIEW = "page_view"


class TrackEventRequest(BaseModel):
    """
    Payload sent by the frontend for every behavior event.

    Core fields are top-level columns in user_behavior_events.
    Event-specific extras (quantity, order_id, cart_value, total_amount,
    amount, product_ids for purchase_completed) go in `metadata`.
    """

    event_type: EventType = Field(..., description="Type of behavior event")
    session_id: str = Field(..., description="Browser session identifier")
    user_id: Optional[int] = Field(None, description="NULL for anonymous users")
    product_id: Optional[int] = Field(None, description="Populated for product events")
    page_url: Optional[str] = Field(None, description="Populated for page_view")
    search_term: Optional[str] = Field(None, description="Populated for search")
    source: Optional[str] = Field(
        None,
        description="Traffic source: google, facebook, instagram, whatsapp, direct, referral",
    )
    metadata: Optional[Dict[str, Any]] = Field(
        None,
        description=(
            "Event-specific extras. Examples: "
            "add_to_cart -> {quantity: 2}, "
            "purchase_completed -> {order_id: '...', product_ids: [...], total_amount: 4500}, "
            "payment_failed -> {order_id: '...', amount: 4500}, "
            "checkout_started -> {cart_value: 4500}"
        ),
    )


class TrackEventResponse(BaseModel):
    status: str
    event_id: str
