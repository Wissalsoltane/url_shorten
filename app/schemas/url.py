from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.utils.validators import validate_http_url


class URLCreateRequest(BaseModel):
    """Schema for the POST /api/shorten request body."""

    url: str = Field(..., description="The original HTTP/HTTPS URL to shorten")

    @field_validator("url")
    @classmethod
    def validate_url(cls, value: str) -> str:
        # Delegate to our strict validator. Raising ValueError here causes
        # Pydantic to report a validation error, which our app converts to a
        # consistent HTTP 400 response.
        return validate_http_url(value)


class URLCreateResponse(BaseModel):
    """Schema returned when a short URL is created."""

    original_url: str
    short_code: str
    short_url: str
    clicks: int

    model_config = ConfigDict(from_attributes=True)


class URLStatsResponse(BaseModel):
    """Schema returned by the stats endpoint."""

    original_url: str
    short_code: str
    clicks: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ErrorResponse(BaseModel):
    """Consistent error envelope used by the API."""

    error: dict
