from collections.abc import Sequence

from sqlmodel import Session, select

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
