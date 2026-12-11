from typing import Annotated

from fastapi import Depends
from sqlmodel import Session

from api.database import get_session
from api.repositories import PairRepository, TraitRepository
from api.services import PairService, TraitService

SessionDep = Annotated[Session, Depends(get_session)]


def get_pair_repository(session: SessionDep) -> PairRepository:
    return PairRepository(session)


def get_trait_repository(session: SessionDep) -> TraitRepository:
    return TraitRepository(session)


PairRepositoryDep = Annotated[PairRepository, Depends(get_pair_repository)]
TraitRepositoryDep = Annotated[TraitRepository, Depends(get_trait_repository)]


def get_pair_service(
    pair_repository: PairRepositoryDep, trait_repository: TraitRepositoryDep
) -> PairService:
    return PairService(pair_repository, trait_repository)


def get_trait_service(trait_repository: TraitRepositoryDep) -> TraitService:
    return TraitService(trait_repository)


PairServiceDep = Annotated[PairService, Depends(get_pair_service)]
TraitServiceDep = Annotated[TraitService, Depends(get_trait_service)]
