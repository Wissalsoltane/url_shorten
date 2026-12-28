from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Integer, String

from app.database import Base


class URL(Base):
    """Database table that stores shortened URLs and their click statistics."""

    __tablename__ = "urls"

    id = Column(Integer, primary_key=True, index=True)
    # The original long URL submitted by the user.
    original_url = Column(String, nullable=False)
    # The 6-character code used in the short URL. It must be unique.
    short_code = Column(String(6), unique=True, index=True, nullable=False)
    # Number of times the short URL has been visited.
    clicks = Column(Integer, nullable=False, default=0)
    # Timestamp for when the record was created (UTC).
    created_at = Column(DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))
