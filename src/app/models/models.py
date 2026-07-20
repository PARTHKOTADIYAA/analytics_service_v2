from sqlalchemy import Column, String, BigInteger, DateTime, JSON, func
from app.core.database import Base


class UserBehaviorEvent(Base):
    """
    Stores all customer behavior events from the Sapana Fertilizer website.
    One table, all event types — event-specific fields go in metadata_json.

    Mirrors the schema in the SRS:
      event_id       - UUID (generated in service layer)
      event_time     - when the event happened (UTC)
      user_id        - NULL for anonymous sessions
      session_id     - browser session identifier (always present)
      event_type     - one of the 8 event types defined in EventType enum
      product_id     - populated for product_view, add_to_cart, remove_from_cart
      page_url       - populated for page_view
      search_term    - populated for search events
      source         - traffic source (google, facebook, direct, etc.)
      metadata_json  - event-specific extras (quantity, order_id, cart_value, etc.)
    """

    __tablename__ = "user_behavior_events"

    event_id = Column(String(36), primary_key=True)
    event_time = Column(DateTime, nullable=False, server_default=func.now())
    user_id = Column(BigInteger, nullable=True)
    session_id = Column(String(64), nullable=False)
    event_type = Column(String(32), nullable=False)
    product_id = Column(BigInteger, nullable=True)
    page_url = Column(String(512), nullable=True)
    search_term = Column(String(255), nullable=True)
    source = Column(String(32), nullable=True)
    metadata_json = Column(JSON, nullable=True)
