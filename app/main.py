from __future__ import annotations

from fastapi import FastAPI

from app.db import Base, engine
from app.routers.audits import router as audits_router
from app.routers.auth import router as auth_router


app = FastAPI(title="DevAudit Pro API", version="0.1.0")


@app.on_event("startup")
async def on_startup() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


app.include_router(auth_router)
app.include_router(audits_router)
