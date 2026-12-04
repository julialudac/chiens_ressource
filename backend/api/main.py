from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI
from sqlmodel import Session

from api.database import create_db_and_tables, get_session
from api.models import Pair
from api.repositories import add_pair, list_pairs
from api.schemas import PairBase, PairPublic


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    create_db_and_tables()
    yield


app = FastAPI(title="Binômes ressources", lifespan=lifespan)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


SessionDep = Annotated[Session, Depends(get_session)]


@app.post("/pairs", status_code=201)
def create_pair(pair_in: PairBase, session: SessionDep) -> PairPublic:
    pair = Pair.model_validate(pair_in)
    return PairPublic.model_validate(add_pair(session, pair))


@app.get("/pairs")
def read_pairs(session: SessionDep) -> list[PairPublic]:
    return [PairPublic.model_validate(pair) for pair in list_pairs(session)]
