from fastapi import APIRouter

from api import services
from api.dependencies import SessionDep
from api.schemas import TraitPublic

router = APIRouter(prefix="/traits", tags=["traits"])


@router.get("")
def read_traits(session: SessionDep) -> list[TraitPublic]:
    return services.read_traits(session)
