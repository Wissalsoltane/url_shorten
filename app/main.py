import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from app.database import init_db
from app.routes.shorten import router as shorten_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan hook.

    This runs once on startup to ensure database tables exist.
    """
    init_db()
    yield


app = FastAPI(
    title="URL Shortener API",
    description="A simple, production-minded URL shortener built with FastAPI.",
    version="1.0.0",
    lifespan=lifespan,
)

# Register API routes.
app.include_router(shorten_router)


def _error_payload(status_code: int, message: str) -> dict:
    return {"error": {"code": status_code, "message": message}}


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Convert Pydantic/FastAPI validation errors into a consistent 400 response.

    The task requires invalid URL submissions to return HTTP 400 with a clear
    JSON error envelope. We inspect validation errors and return a friendly
    message when the error relates to the URL field.
    """
    for err in exc.errors():
        loc = err.get("loc", [])
        if "url" in loc:
            # Use our validator's message when available.
            msg = err.get("msg") or "Invalid URL"
            # Pydantic may prefix messages with "Value error, ".
            if isinstance(msg, str) and msg.lower().startswith("value error,"):
                msg = msg.split(",", 1)[1].strip()
            return JSONResponse(status_code=400, content=_error_payload(400, msg or "Invalid URL"))

    # Generic fallback for other bad requests.
    return JSONResponse(status_code=400, content=_error_payload(400, "Bad request"))


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Return consistent JSON errors for HTTPException responses."""
    detail = exc.detail if isinstance(exc.detail, str) else "Request error"
    return JSONResponse(status_code=exc.status_code, content=_error_payload(exc.status_code, detail))


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    """Catch-all handler to avoid leaking internal errors.

    We return a generic message and do not expose stack traces or internal
    details to the client.
    """
    return JSONResponse(status_code=500, content=_error_payload(500, "Internal server error"))


@app.get("/")
def root():
    """Simple health/info endpoint."""
    return {
        "message": "URL Shortener API is running.",
        "docs": "/docs",
        "base_url": os.getenv("BASE_URL", "http://localhost:8000"),
    }
