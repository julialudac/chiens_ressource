from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import FastAPI, Depends
from sqlmodel import Session

from api.database import create_db_and_tables, get_session
from api.schemas import PairBase, PairPublic
from api.models import Pair

  
@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    create_db_and_tables()
    yield


app = FastAPI(title="Binômes ressources", lifespan=lifespan)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}

SessionDep = Annotated[Session, Depends(get_session)]

@app.post("/pairs", status_code=201, response_model=PairPublic)
def create_pair(pair_in: PairBase, session: SessionDep) -> PairPublic:
    pair = Pair.model_validate(pair_in)
    session.add(pair)
    session.commit()
    session.refresh(pair)                        
    return PairPublic.model_validate(pair)