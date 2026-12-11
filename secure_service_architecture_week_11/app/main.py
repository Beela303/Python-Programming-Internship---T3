from contextlib import asynccontextmanager
from fastapi import Depends, FastAPI
from sqlalchemy.orm import Session
from app.core.config import Settings, get_settings
from app.db.database import Base, build_engine, build_session_factory, get_db_session
from app.db import models  # ORM metadata
from app.api.routes import build_task_router

def create_app(settings: Settings | None = None, *, engine=None) -> FastAPI:
    settings = settings or get_settings()
    engine = engine or build_engine(settings.database_url)
    Base.metadata.create_all(bind=engine)
    factory = build_session_factory(engine)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        yield

    app = FastAPI(
            title=settings.app_name, 
            version="1.0.0",
            lifespan=lifespan
        )

    def session_dependency():
        yield from get_db_session(factory)

    @app.get("/health", tags=["health"])
    def health():
        return {"status": "ok"}

    app.include_router(build_task_router(settings, session_dependency))

    return app


app = create_app()
