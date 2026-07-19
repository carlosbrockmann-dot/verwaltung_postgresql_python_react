from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import get_settings
from app.mongodb import close_mongo
from app.routers import events, items


@asynccontextmanager
async def lifespan(_app: FastAPI):
    yield
    close_mongo()


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="Verwaltung API",
        description="Geschäftsdaten via PostgreSQL/RDS, Events via MongoDB",
        version="1.0.0",
        lifespan=lifespan,
        docs_url="/api/docs",
        redoc_url="/api/redoc",
        openapi_url="/api/openapi.json",
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(items.router)
    app.include_router(events.router)

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "env": settings.app_env}

    # Frontend-Build (frontend/dist), falls vorhanden – nach den API-Routen mounten
    dist = Path(__file__).resolve().parents[2] / "frontend" / "dist"
    if dist.is_dir():
        app.mount("/", StaticFiles(directory=str(dist), html=True), name="frontend")

    return app


app = create_app()
