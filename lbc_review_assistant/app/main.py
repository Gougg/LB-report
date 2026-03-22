from __future__ import annotations

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.db import Base, engine
from app.routes.api import router as api_router
from app.routes.ui import router as ui_router


def create_app() -> FastAPI:
    app = FastAPI(title="lbc_review_assistant")
    Base.metadata.create_all(bind=engine)
    app.include_router(ui_router)
    app.include_router(api_router)
    app.mount("/static", StaticFiles(directory="app/static"), name="static")
    return app


app = create_app()
