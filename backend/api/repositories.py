from collections.abc import Sequence

from sqlmodel import Session, col, select

from api.models import Pair, Trait


def add_pair(session: Session, pair: Pair) -> Pair:
    session.add(pair)
    session.commit()
    session.refresh(pair)
    return pair


def list_pairs(session: Session) -> Sequence[Pair]:
    return session.exec(select(Pair)).all()


def list_traits(session: Session) -> Sequence[Trait]:
    return session.exec(select(Trait)).all()


def list_traits_by_ids(session: Session, trait_ids: list[int]) -> Sequence[Trait]:
    return session.exec(select(Trait).where(col(Trait.id).in_(trait_ids))).all()
