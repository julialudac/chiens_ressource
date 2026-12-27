import sqlalchemy as sa
from sqlmodel import Field, Relationship, SQLModel, UniqueConstraint

from api.schemas import DayPeriod, PairBase, TraitBase, Weekday, values_enum


class Pair(PairBase, table=True):
    """The `pair` table: one human and their dog."""

    id: int | None = Field(default=None, primary_key=True)
    pair_traits: list["PairTrait"] = Relationship(
        back_populates="pair", cascade_delete=True
    )
    availabilities: list["Availability"] = Relationship(
        back_populates="pair", cascade_delete=True
    )


class Trait(TraitBase, table=True):
    """The `trait` table: a reference of traits that are either characters or problems."""

    __table_args__ = (UniqueConstraint("name"),)
    id: int | None = Field(default=None, primary_key=True)


class PairTrait(SQLModel, table=True):
    """The `pair_trait` link table: each is a relationship between a pair and a trait."""

    __tablename__ = "pair_trait"  # pyright: ignore[reportAssignmentType]

    pair_id: int | None = Field(default=None, foreign_key="pair.id", primary_key=True)
    trait_id: int | None = Field(default=None, foreign_key="trait.id", primary_key=True)
    note: str | None = Field(default=None, sa_type=sa.Text)

    pair: Pair = Relationship(back_populates="pair_traits")
    trait: Trait = Relationship()


class Availability(SQLModel, table=True):
    """The `availability` table: the weekly time slots when a pair is usually available."""

    pair_id: int | None = Field(default=None, foreign_key="pair.id", primary_key=True)
    day: Weekday = Field(sa_type=values_enum(Weekday), primary_key=True)
    period: DayPeriod = Field(sa_type=values_enum(DayPeriod), primary_key=True)

    pair: Pair = Relationship(back_populates="availabilities")
