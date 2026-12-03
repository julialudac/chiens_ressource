from sqlmodel import Field, SQLModel


class Pair(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    human_name: str
    dog_name: str