from fastapi import APIRouter

from api.dependencies import SessionDep
from api.models import Pair
from api.repositories import add_pair, list_pairs
from api.schemas import PairBase, PairPublic

router = APIRouter(prefix="/pairs", tags=["pairs"])


@router.post("", status_code=201)
def create_pair(pair_in: PairBase, session: SessionDep) -> PairPublic:
    pair = Pair.model_validate(pair_in)
    return PairPublic.model_validate(add_pair(session, pair))


@router.get("")
def read_pairs(session: SessionDep) -> list[PairPublic]:
    return [PairPublic.model_validate(pair) for pair in list_pairs(session)]
