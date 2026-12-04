from sqlmodel import SQLModel


class PairBase(SQLModel):
    human_name: str
    dog_name: str

class PairPublic(PairBase):
    id: int