from fastapi import APIRouter, HTTPException

from api import services
from api.dependencies import SessionDep
from api.models import Pair
from api.repositories import list_pairs
from api.schemas import PairCreate, PairPublic, PairTraitPublic

router = APIRouter(prefix="/pairs", tags=["pairs"])


def to_pair_public(pair: Pair) -> PairPublic:
    return PairPublic(
        **pair.model_dump(),
        traits=[
            PairTraitPublic(**pair_trait.trait.model_dump(), note=pair_trait.note)
            for pair_trait in pair.pair_traits
        ],
    )


@router.post("", status_code=201)
def create_pair(pair_in: PairCreate, session: SessionDep) -> PairPublic:
    try:
        pair = services.create_pair(session, pair_in)
    except services.InvalidTraitsError as e:
        raise HTTPException(status_code=422, detail=str(e))
    return pair


@router.get("")
def read_pairs(session: SessionDep) -> list[PairPublic]:
    return [to_pair_public(pair) for pair in list_pairs(session)]
