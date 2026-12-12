from api.schemas import PairCreate, PairUpdate


def test_pair_update_has_the_same_fields_as_pair_create() -> None:
    assert PairUpdate.model_fields.keys() == PairCreate.model_fields.keys()
