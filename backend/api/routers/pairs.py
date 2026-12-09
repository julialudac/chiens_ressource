from fastapi import APIRouter

from api.dependencies import SessionDep
from api.models import Pair
from api.repositories import add_pair, list_pairs
from api.schemas import PairBase, PairPublic, PairTraitPublic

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
def create_pair(pair_in: PairBase, session: SessionDep) -> PairPublic:
    pair = Pair.model_validate(pair_in)
    return to_pair_public(add_pair(session, pair))


@router.get("")
def read_pairs(session: SessionDep) -> list[PairPublic]:
    return [to_pair_public(pair) for pair in list_pairs(session)]
