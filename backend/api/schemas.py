from datetime import date
from enum import StrEnum

import sqlalchemy as sa
from pydantic import BaseModel
from sqlmodel import Field, SQLModel


def values_enum(enum_cls: type[StrEnum]) -> sa.Enum:
    """Store enum values (e.g. "small") in the database instead of member names (e.g. "SMALL")."""

    def values(_: object) -> list[str]:
        return [member.value for member in enum_cls]

    return sa.Enum(enum_cls, values_callable=values)


class DogSex(StrEnum):
    M = "M"
    F = "F"


class DogSize(StrEnum):
    SMALL = "small"
    MEDIUM = "medium"
    LARGE = "large"


class PairBase(SQLModel):
    human_name: str
    dog_name: str
    dog_sex: DogSex | None = Field(default=None, sa_type=values_enum(DogSex))
    dog_breed: str | None = None
    is_sterilized: bool | None = None
    dog_age: int | None = None
    dog_size: DogSize | None = Field(default=None, sa_type=values_enum(DogSize))
    phone_number: str | None = None
    city: str | None = None
    has_vehicle: bool | None = None
    informal_address: bool | None = None
    met_on: date | None = None
    meeting_context: str | None = None
    notes: str | None = Field(default=None, sa_type=sa.Text)


class TraitKind(StrEnum):
    CHARACTER = "character"
    PROBLEM = "problem"


class TraitBase(SQLModel):
    name: str
    color: str
    kind: TraitKind = Field(sa_type=values_enum(TraitKind))


class TraitPublic(TraitBase):
    id: int


class PairTraitPublic(TraitPublic):
    note: str | None = None


class PairPublic(PairBase):
    id: int
    traits: list[PairTraitPublic] = []


class PairTraitCreate(BaseModel):
    trait_id: int
    note: str | None = None


class PairCreate(PairBase):
    traits: list[PairTraitCreate] = []
