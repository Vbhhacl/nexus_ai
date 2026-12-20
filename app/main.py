
from fastapi import FastAPI
from app.api.v1.health import router as health_router
from app.api.v1.auth import router as auth_router
from app.api.v1.admin import router as admin_router
from app.api.v1.workspaces import router as workspaces_router
from app.api.v1.documents import router as documents_router
from app.api.v1.search import router as search_router

app = FastAPI(
    title="NEXUS AI",
    description="Multimodal AI Intelligence Platform",
    version="0.1.0"
)

app.include_router(
    health_router,
    prefix="/api/v1",
    tags=["Health"]
)


@app.get("/")
def root():
    return {
        "message": "Welcome to NEXUS AI",
        "status": "running"
    }

app.include_router(
    auth_router,
    prefix="/api/v1/auth",
    tags=["Authentication"],
)

app.include_router(
    admin_router,
    prefix="/api/v1/admin",
    tags=["Admin"]
)

app.include_router(
    workspaces_router,
    prefix="/api/v1/workspaces",
    tags=["Workspaces"]
)

app.include_router(documents_router, prefix="/api/v1")

app.include_router(search_router, prefix="/api/v1")