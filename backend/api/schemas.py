from enum import StrEnum
from sqlmodel import SQLModel


class DogSex(StrEnum):
    M = "M"
    F = "F"


class PairBase(SQLModel):
    human_name: str
    dog_name: str
    dog_sex: DogSex | None = None
    dog_breed: str | None = None
    is_sterilized: bool | None = None
    dog_age: int | None = None


class PairPublic(PairBase):
    id: int
