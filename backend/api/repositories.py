from collections.abc import Sequence

from sqlmodel import Session, col, select

from api.models import Pair, Trait


class PairRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def save(self, pair: Pair) -> Pair:
        """Insert a new pair or save the changes made to an existing one, with its trait links."""
        self.session.add(pair)
        self.session.commit()
        self.session.refresh(pair)
        return pair

    def list_all(self) -> Sequence[Pair]:
        return self.session.exec(select(Pair)).all()

    def get_by_id(self, pair_id: int) -> Pair | None:
        return self.session.get(Pair, pair_id)

    def delete(self, pair: Pair) -> None:
        self.session.delete(pair)
        self.session.commit()


class TraitRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def list_all(self) -> Sequence[Trait]:
        return self.session.exec(select(Trait)).all()

    def list_by_ids(self, trait_ids: list[int]) -> Sequence[Trait]:
        return self.session.exec(
            select(Trait).where(col(Trait.id).in_(trait_ids))
        ).all()
