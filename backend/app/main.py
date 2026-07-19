from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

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

    return app


app = create_app()
