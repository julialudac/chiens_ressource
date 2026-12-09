import sqlalchemy as sa
from sqlmodel import Field, Relationship, SQLModel, UniqueConstraint

from api.schemas import PairBase, TraitBase


class Pair(PairBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    pair_traits: list["PairTrait"] = Relationship(back_populates="pair")


class Trait(TraitBase, table=True):
    __table_args__ = (UniqueConstraint("name"),)
    id: int | None = Field(default=None, primary_key=True)


class PairTrait(SQLModel, table=True):
    __tablename__ = "pair_trait"  # pyright: ignore[reportAssignmentType]

    pair_id: int | None = Field(default=None, foreign_key="pair.id", primary_key=True)
    trait_id: int | None = Field(default=None, foreign_key="trait.id", primary_key=True)
    note: str | None = Field(default=None, sa_type=sa.Text)

    pair: Pair = Relationship(back_populates="pair_traits")
    trait: Trait = Relationship()
