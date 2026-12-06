import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from src.api.routes import auth, tasks, users
from src.services.errors import DomainError

logging.basicConfig(level=logging.INFO)

app = FastAPI(
    title="Task Management System",
    description="REST API для управления задачами с JWT-аутентификацией и RBAC",
    version="1.0.0",
)


@app.exception_handler(DomainError)
async def domain_error_handler(request: Request, exc: DomainError) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})


@app.get("/health", tags=["health"])
async def health() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(auth.router)
app.include_router(tasks.router)
app.include_router(users.router)
