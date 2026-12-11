from fastapi import APIRouter

from api.dependencies import TraitServiceDep
from api.schemas import TraitPublic

router = APIRouter(prefix="/traits", tags=["traits"])


@router.get("")
def read_traits(trait_service: TraitServiceDep) -> list[TraitPublic]:
    return trait_service.list_all()
