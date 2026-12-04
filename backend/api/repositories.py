from sqlmodel import Session

from api.models import Pair


def add_pair(session: Session, pair: Pair) -> Pair:
    session.add(pair)
    session.commit()
    session.refresh(pair)
    return pair
