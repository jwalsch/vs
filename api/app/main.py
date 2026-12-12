import socket

from fastapi import FastAPI, Request

INSTANCE = socket.gethostname()   # Container-ID: zeigt, welche Instanz antwortet

app = FastAPI(
    title="Campus-Raumbuchung",
    docs_url="/api/docs",          # Swagger UI, über nginx erreichbar
    openapi_url="/api/openapi.json",
    redoc_url=None,
)


@app.middleware("http")
async def add_instance_header(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Instance"] = INSTANCE
    return response


@app.get("/api/health")
def health():
    return {"status": "ok", "instance": INSTANCE}