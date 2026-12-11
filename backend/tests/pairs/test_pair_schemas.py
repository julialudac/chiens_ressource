from api.schemas import PairBase, PairUpdate


def test_pair_update_has_the_same_fields_as_pair_base() -> None:
    assert PairUpdate.model_fields.keys() == PairBase.model_fields.keys()
