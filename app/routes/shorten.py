from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse, RedirectResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.url import URLCreateRequest, URLCreateResponse, URLStatsResponse
from app.services.shortener import create_short_url, get_base_url, get_by_code, increment_clicks

router = APIRouter()


def error_response(status_code: int, message: str) -> JSONResponse:
    """Build a consistent JSON error envelope."""
    return JSONResponse(
        status_code=status_code,
        content={"error": {"code": status_code, "message": message}},
    )


@router.post("/api/shorten", response_model=URLCreateResponse, status_code=201)
def shorten_url(payload: URLCreateRequest, request: Request, db: Session = Depends(get_db)):
    """Create a short URL for a valid HTTP/HTTPS URL."""
    url_record = create_short_url(db, payload.url)

    # Prefer the configured BASE_URL, but fall back to the current request base.
    base_url = get_base_url() or str(request.base_url).rstrip("/")
    short_url = f"{base_url}/{url_record.short_code}"

    return URLCreateResponse(
        original_url=url_record.original_url,
        short_code=url_record.short_code,
        short_url=short_url,
        clicks=url_record.clicks,
    )


@router.get("/{code}")
def redirect_to_original(code: str, db: Session = Depends(get_db)):
    """Redirect to the original URL and increment the click counter."""
    url_record = get_by_code(db, code)
    if not url_record:
        return error_response(404, "Short URL not found")

    increment_clicks(db, url_record)
    # 302 is a temporary redirect and makes it easy to track clicks on each request.
    return RedirectResponse(url=url_record.original_url, status_code=302)


@router.get("/{code}/stats", response_model=URLStatsResponse)
def get_stats(code: str, db: Session = Depends(get_db)):
    """Return statistics for a short code."""
    url_record = get_by_code(db, code)
    if not url_record:
        return error_response(404, "Short URL not found")

    return URLStatsResponse(
        original_url=url_record.original_url,
        short_code=url_record.short_code,
        clicks=url_record.clicks,
        created_at=url_record.created_at,
    )
