from sqlmodel import Field

from api.schemas import PairBase


class Pair(PairBase, table=True):
    id: int | None = Field(default=None, primary_key=True)