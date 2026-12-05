from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from api.database import create_db_and_tables
from api.routers import pairs


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    create_db_and_tables()
    yield


app = FastAPI(title="Binômes ressources", lifespan=lifespan)
app.include_router(pairs.router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
