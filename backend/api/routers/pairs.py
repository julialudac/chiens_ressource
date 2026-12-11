from fastapi import APIRouter, HTTPException

from api import services
from api.dependencies import PairServiceDep
from api.schemas import PairCreate, PairPublic

router = APIRouter(prefix="/pairs", tags=["pairs"])


@router.post("", status_code=201)
def create_pair(pair_req: PairCreate, pair_service: PairServiceDep) -> PairPublic:
    try:
        return pair_service.create(pair_req)
    except services.InvalidTraitsError as e:
        raise HTTPException(
            status_code=422,
            detail=[
                {"type": "invalid_traits", "loc": ["body", "traits"], "msg": str(e)}
            ],
        ) from e


@router.get("")
def read_pairs(pair_service: PairServiceDep) -> list[PairPublic]:
    return pair_service.list_all()


@router.get("/{pair_id}")
def read_pair(pair_id: int, pair_service: PairServiceDep) -> PairPublic:
    try:
        return pair_service.get_by_id(pair_id)
    except services.PairNotFoundError as e:
        raise HTTPException(
            status_code=404,
            detail=[{"type": "not_found", "loc": ["path", "pair_id"], "msg": str(e)}],
        ) from e
