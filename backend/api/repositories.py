from collections.abc import Sequence

from sqlmodel import Session, select

from api.models import Pair


def add_pair(session: Session, pair: Pair) -> Pair:
    session.add(pair)
    session.commit()
    session.refresh(pair)
    return pair


def list_pairs(session: Session) -> Sequence[Pair]:
    return session.exec(select(Pair)).all()
