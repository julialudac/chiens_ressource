from fastapi.testclient import TestClient
from sqlmodel import Session

from api.models import Pair
from api.schemas import TraitKind
from api.models import Trait, PairTrait


def test_list_pairs_returns_empty_traits_for_pair_without_traits(
    client: TestClient, session: Session
) -> None:
    session.add(Pair(human_name="Thanh", dog_name="Natto"))
    session.commit()

    response = client.get("/pairs")

    assert response.json()[0]["traits"] == []


def test_list_pairs_includes_traits_with_notes(
    client: TestClient, session: Session
) -> None:
    pair = Pair(human_name="Thanh", dog_name="Natto")
    well_coded = Trait(name="bien codé", color="#1B5E20", kind=TraitKind.CHARACTER)
    agressive = Trait(name="agressif chiens", color="#C62828", kind=TraitKind.PROBLEM)
    session.add_all(
        [
            PairTrait(pair=pair, trait=well_coded),
            PairTrait(
                pair=pair,
                trait=agressive,
                note="il n'agresse qu'au contact lorsqu'il y va perpendiculairement, en groupe il ne fait pas ça",
            ),
        ]
    )
    session.commit()

    response = client.get("/pairs")

    assert response.status_code == 200
    traits = response.json()[0]["traits"]
    assert len(traits) == 2
    assert {(trait["name"], trait["kind"], trait["note"]) for trait in traits} == {
        ("bien codé", "character", None),
        (
            "agressif chiens",
            "problem",
            "il n'agresse qu'au contact lorsqu'il y va perpendiculairement, en groupe il ne fait pas ça",
        ),
    }
