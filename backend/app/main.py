from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI

import app.models as _models
from app.api.v1.auth import router as auth_router
from app.core.database import dispose_engine, has_custom_session_factory, init_engine
from app.core.middleware import AuthMiddleware

_ = _models


@asynccontextmanager
async def lifespan(app: FastAPI):
    if not has_custom_session_factory():
        init_engine()
    try:
        yield
    finally:
        if not has_custom_session_factory():
            dispose_engine()


app = FastAPI(lifespan=lifespan)
app.add_middleware(AuthMiddleware)
app.include_router(auth_router)


@app.get("/")
def read_root() -> dict[str, str]:
    return {"msg": "Hello World"}
