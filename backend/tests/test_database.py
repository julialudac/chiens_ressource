import pytest
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session

from api.models import Pair, PairTrait


def test_database_rejects_link_to_unknown_trait(session: Session) -> None:
    pair = Pair(human_name="Thanh", dog_name="Natto")
    session.add(pair)
    session.commit()

    session.add(PairTrait(pair_id=pair.id, trait_id=999))

    with pytest.raises(IntegrityError):
        session.commit()
