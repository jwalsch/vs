import socket

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy import text

from .db import engine
from .routers import rooms

INSTANCE = socket.gethostname()   # Container-ID: zeigt, welche Instanz antwortet

app = FastAPI(
    title="Campus-Raumbuchung",
    docs_url="/api/docs",
    openapi_url="/api/openapi.json",
    redoc_url=None,
)
app.include_router(rooms.router)


@app.middleware("http")
async def add_instance_header(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Instance"] = INSTANCE
    return response


@app.get("/api/")
def index():
    """Einstiegspunkt: Clients finden von hier aus alle Ressourcen (HATEOAS)."""
    return {"_links": {
        "self": {"href": "/api/"},
        "rooms": {"href": "/api/rooms"},
        "bookings": {"href": "/api/bookings"},
        "login": {"href": "/api/tokens"},
        "docs": {"href": "/api/docs"},
    }}


@app.get("/api/health")
def health():
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
    except Exception:
        return JSONResponse({"status": "db-unreachable", "instance": INSTANCE},
                            status_code=503)
    return {"status": "ok", "instance": INSTANCE}