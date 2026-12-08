from fastapi import APIRouter

from api.dependencies import SessionDep
from api.repositories import list_traits
from api.schemas import TraitPublic

router = APIRouter(prefix="/traits", tags=["traits"])


@router.get("")
def read_traits(session: SessionDep) -> list[TraitPublic]:
    return [TraitPublic.model_validate(trait) for trait in list_traits(session)]
