from datetime import date
from enum import StrEnum

import sqlalchemy as sa
from pydantic import BaseModel, ConfigDict, field_validator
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
    """Fields shared by the pair table and the pair API schemas. Not a table itself.

    When adding a field here, also add it to PairUpdate, which lists the same
    fields as optional so they can be changed by PATCH."""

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


class Weekday(StrEnum):
    MONDAY = "monday"
    TUESDAY = "tuesday"
    WEDNESDAY = "wednesday"
    THURSDAY = "thursday"
    FRIDAY = "friday"
    SATURDAY = "saturday"
    SUNDAY = "sunday"


class DayPeriod(StrEnum):
    MORNING = "morning"
    AFTERNOON = "afternoon"
    EVENING = "evening"


class AvailabilityBase(SQLModel):
    """A weekly time slot when a pair is usually available."""

    model_config = ConfigDict(extra="forbid")  # pyright: ignore[reportAssignmentType]

    day: Weekday = Field(sa_type=values_enum(Weekday))
    period: DayPeriod = Field(sa_type=values_enum(DayPeriod))


def _check_no_duplicate_slots(slots: list[AvailabilityBase]) -> None:
    if len(slots) > len({(slot.day, slot.period) for slot in slots}):
        raise ValueError("The same availability slot is listed more than once.")


class PairPublic(PairBase):
    """A pair as returned by the API, with its traits flattened (trait fields + note)."""

    id: int = Field(schema_extra={"examples": [11]})
    traits: list[PairTraitPublic] = []
    availabilities: list[AvailabilityBase] = []


class PairTraitCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    trait_id: int
    note: str | None = None


class PairCreate(PairBase):
    """Request body to create a pair, with optional traits listed using the trait ID and a note.

    Example (trait 11 is "bien codé" in the seeded reference traits):
        {"human_name": "Thanh", "dog_name": "Natto",
         "traits": [{"trait_id": 11, "note": "il recadre bien les chiens harceleurs"}]}
    """

    model_config = ConfigDict(extra="forbid")  # pyright: ignore[reportAssignmentType]

    traits: list[PairTraitCreate] = []
    availabilities: list[AvailabilityBase] = []

    @field_validator("availabilities")
    @classmethod
    def _reject_duplicate_availabilities(
        cls, value: list[AvailabilityBase]
    ) -> list[AvailabilityBase]:
        _check_no_duplicate_slots(value)
        return value


class PairUpdate(BaseModel):
    """Request body to partially update a pair: only the fields sent are changed.

    Send a field with null to clear it. human_name and dog_name can be changed but not cleared.
    The fields mirror PairBase, all optional: they are listed again because inheriting
    from PairBase would keep human_name and dog_name required.
    """

    model_config = ConfigDict(extra="forbid")

    human_name: str | None = None
    dog_name: str | None = None
    dog_sex: DogSex | None = None
    dog_breed: str | None = None
    is_sterilized: bool | None = None
    dog_age: int | None = None
    dog_size: DogSize | None = None
    phone_number: str | None = None
    city: str | None = None
    has_vehicle: bool | None = None
    informal_address: bool | None = None
    met_on: date | None = None
    meeting_context: str | None = None
    notes: str | None = None
    traits: list[PairTraitCreate] | None = None
    availabilities: list[AvailabilityBase] | None = None

    @field_validator("human_name", "dog_name")
    @classmethod
    def _reject_null_names(cls, value: str | None) -> str:
        if value is None:
            raise ValueError("This field is required and cannot be cleared.")
        return value

    @field_validator("traits")
    @classmethod
    def _reject_null_traits(
        cls, value: list[PairTraitCreate] | None
    ) -> list[PairTraitCreate]:
        """Forbid traits sent as null, so that removing all traits is always explicit.

        None is only the default for "traits not sent" (keep the current ones).
        To remove all traits, send an empty list."""

        if value is None:
            raise ValueError("Send an empty list to remove all traits.")
        return value

    @field_validator("availabilities")
    @classmethod
    def _check_availabilities(
        cls, value: list[AvailabilityBase] | None
    ) -> list[AvailabilityBase]:
        """Forbid null (send an empty list to remove all slots) and duplicate slots."""
        if value is None:
            raise ValueError("Send an empty list to remove all availabilities.")
        _check_no_duplicate_slots(value)
        return value
