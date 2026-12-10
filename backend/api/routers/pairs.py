from fastapi import APIRouter, HTTPException

from api import services
from api.dependencies import SessionDep
from api.schemas import PairCreate, PairPublic

router = APIRouter(prefix="/pairs", tags=["pairs"])


@router.post("", status_code=201)
def create_pair(pair_req: PairCreate, session: SessionDep) -> PairPublic:
    try:
        return services.create_pair(session, pair_req)
    except services.InvalidTraitsError as e:
        raise HTTPException(
            status_code=422,
            detail=[
                {"type": "invalid_traits", "loc": ["body", "traits"], "msg": str(e)}
            ],
        ) from e


@router.get("")
def read_pairs(session: SessionDep) -> list[PairPublic]:
    return services.read_pairs(session)
