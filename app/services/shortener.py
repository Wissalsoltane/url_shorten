import os
import secrets
import string
from typing import Optional

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import URL

# Characters used for short codes: uppercase, lowercase, and digits.
ALPHABET = string.ascii_letters + string.digits
CODE_LENGTH = 6
MAX_GENERATION_ATTEMPTS = 10


def generate_short_code(length: int = CODE_LENGTH) -> str:
    """Generate a random alphanumeric code.

    Uses the secrets module for cryptographically strong randomness.
    """
    return "".join(secrets.choice(ALPHABET) for _ in range(length))


def get_base_url() -> str:
    """Return the base URL used when building full short URLs."""
    return os.getenv("BASE_URL", "http://localhost:8000").rstrip("/")


def get_by_code(db: Session, code: str) -> Optional[URL]:
    """Fetch a URL record by its short code."""
    return db.query(URL).filter(URL.short_code == code).first()


def get_by_original_url(db: Session, original_url: str) -> Optional[URL]:
    """Fetch an existing record for the same original URL.

    This keeps the API simple and avoids creating duplicate rows for the same
    long URL. It is optional behavior but safe and easy to understand.
    """
    return db.query(URL).filter(URL.original_url == original_url).first()


def create_short_url(db: Session, original_url: str) -> URL:
    """Create and persist a shortened URL record.

    Collision handling:
    - We generate a random 6-character code.
    - Before inserting, we check for an existing code.
    - The database also has a UNIQUE constraint on short_code.
    - If a race condition causes a collision at insert time, we catch the
      IntegrityError, roll back, and retry with a new code.
    """
    # If the URL was already shortened, return the existing record.
    existing = get_by_original_url(db, original_url)
    if existing:
        return existing

    for _ in range(MAX_GENERATION_ATTEMPTS):
        code = generate_short_code()

        # Quick check to avoid an obvious collision.
        if get_by_code(db, code):
            continue

        url_record = URL(original_url=original_url, short_code=code, clicks=0)
        db.add(url_record)
        try:
            db.commit()
            db.refresh(url_record)
            return url_record
        except IntegrityError:
            # Another request may have inserted the same code at the same time.
            # Roll back the failed transaction and try again.
            db.rollback()

    # Extremely unlikely for 62^6 possibilities, but we handle it safely.
    raise RuntimeError("Could not generate a unique short code. Please try again.")


def increment_clicks(db: Session, url_record: URL) -> URL:
    """Increment the click counter for a URL record and persist the change."""
    url_record.clicks += 1
    db.add(url_record)
    db.commit()
    db.refresh(url_record)
    return url_record
