from sqlmodel import Field, UniqueConstraint

from api.schemas import PairBase, TraitBase


class Pair(PairBase, table=True):
    id: int | None = Field(default=None, primary_key=True)


class Trait(TraitBase, table=True):
    __table_args__ = (UniqueConstraint("name"),)
    id: int | None = Field(default=None, primary_key=True)
