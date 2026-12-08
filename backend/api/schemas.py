from datetime import date
from enum import StrEnum
from sqlmodel import SQLModel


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


class PairPublic(PairBase):
    id: int
