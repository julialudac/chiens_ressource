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
    """Fields shared by the pair table and the pair API schemas. Not a table itself."""

    human_name: str
    dog_name: str
    dog_sex: DogSex | None = Field(default=None, sa_type=values_enum(DogSex))
    dog_breed: str | None = None
    is_sterilized: bool | None = None
    dog_age: int | None = None
    dog_size: DogSize | None = Field(default=None, sa_type=values_enum(DogSize))
    phone_number: str | None = Field(
        default=None, schema_extra={"examples": ["06 12 34 56 78"]}
    )
    city: str | None = None
    has_vehicle: bool | None = None
    informal_address: bool | None = None
    met_on: date | None = Field(default=None, schema_extra={"examples": ["2022-10-29"]})
    meeting_context: str | None = Field(
        default=None,
        schema_extra={
            "examples": [
                "Thanh bah c'est mon père. Natto est un chien venant de Roumanie qu'on a ramené, mon père le promène parfois"
            ]
        },
    )
    notes: str | None = Field(
        default=None,
        sa_type=sa.Text,
        schema_extra={
            "examples": [
                "Natto est très bien codé et recadre bien les chiens harceleurs. Quand il s'agit d'un recadrage dans une dynamique de groupe, ne pas compter dessus il veut sa tranquillité. Il peut être sorti par une des personnes du foyer."
            ]
        },
    )


class TraitKind(StrEnum):
    CHARACTER = "character"
    PROBLEM = "problem"


class TraitBase(SQLModel):
    name: str
    color: str = Field(schema_extra={"examples": ["#1B5E20"]})
    kind: TraitKind = Field(sa_type=values_enum(TraitKind))


class TraitPublic(TraitBase):
    id: int


class PairTraitPublic(TraitPublic):
    note: str | None = Field(
        default=None,
        schema_extra={
            "examples": ["il recadre bien les chiens harceleurs"]
        },  # for the trait "well-coded"
    )


class PairPublic(PairBase):
    """A pair as returned by the API, with its traits flattened (trait fields + note)."""

    id: int = Field(schema_extra={"examples": [11]})
    traits: list[PairTraitPublic] = []


class PairTraitCreate(BaseModel):
    trait_id: int
    note: str | None = None


class PairCreate(PairBase):
    """Request body to create a pair, with optional traits listed using the trait ID and a note.

    Example (trait 11 is "bien codé" in the seeded reference traits):
        {"human_name": "Thanh", "dog_name": "Natto",
         "traits": [{"trait_id": 11, "note": "il recadre bien les chiens harceleurs"}]}
    """

    traits: list[PairTraitCreate] = []
