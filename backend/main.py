"""The application. Every group of endpoints the UI can call is listed here."""

from collections.abc import Awaitable, Callable

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware

from backend.api.session.router import router as session_router
from backend.api.session.store import SessionStore
from backend.api.tickets.router import router as tickets_router
from backend.config import get_settings

settings = get_settings()

app = FastAPI(title="Jira QA Dashboard")
app.state.sessions = SessionStore(settings.session_ttl_seconds)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["Content-Type"],
)

app.include_router(session_router, prefix="/api/session", tags=["session"])
app.include_router(tickets_router, prefix="/api/tickets", tags=["tickets"])


@app.get("/api/health", tags=["health"])
def check_health() -> dict[str, bool]:
    return {"ok": True}


@app.middleware("http")
async def add_security_headers(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "same-origin"
    response.headers["Cache-Control"] = "no-store"
    return response
