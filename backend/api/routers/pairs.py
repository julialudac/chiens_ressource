"""Pair routes. Business exceptions raised by the service are translated into
HTTP errors in api/exception_handlers.py."""

from fastapi import APIRouter

from api.dependencies import PairServiceDep
from api.schemas import PairCreate, PairPublic, PairUpdate

router = APIRouter(prefix="/pairs", tags=["pairs"])


@router.post("", status_code=201)
def create_pair(pair_req: PairCreate, pair_service: PairServiceDep) -> PairPublic:
    return pair_service.create(pair_req)


@router.get("")
def read_pairs(pair_service: PairServiceDep) -> list[PairPublic]:
    return pair_service.list_all()


@router.get("/{pair_id}")
def read_pair(pair_id: int, pair_service: PairServiceDep) -> PairPublic:
    return pair_service.get_by_id(pair_id)


@router.patch("/{pair_id}")
def update_pair(
    pair_id: int, pair_req: PairUpdate, pair_service: PairServiceDep
) -> PairPublic:
    return pair_service.update(pair_id, pair_req)


@router.delete("/{pair_id}", status_code=204)
def delete_pair(pair_id: int, pair_service: PairServiceDep) -> None:
    pair_service.delete(pair_id)
