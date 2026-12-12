from fastapi.testclient import TestClient
from sqlmodel import Session

from api.models import Pair, PairTrait, Trait
from tests.pairs.pair_traits.notes import AGGRESSION_NOTE


def test_list_pairs_returns_empty_traits_for_pair_without_traits(
    client: TestClient, session: Session
) -> None:
    session.add(Pair(human_name="Thanh", dog_name="Natto"))
    session.commit()

    response = client.get("/pairs")

    assert response.json()[0]["traits"] == []


def test_list_pairs_includes_traits_with_notes(
    client: TestClient, session: Session, traits: dict[str, Trait]
) -> None:
    pair = Pair(human_name="Thanh", dog_name="Natto")
    session.add_all(
        [
            PairTrait(pair=pair, trait=traits["well coded"]),
            PairTrait(
                pair=pair,
                trait=traits["dog aggressive"],
                note=AGGRESSION_NOTE,
            ),
        ]
    )
    session.commit()

    response = client.get("/pairs")

    assert response.status_code == 200
    returned_traits = response.json()[0]["traits"]
    assert len(returned_traits) == 2
    assert {(res["name"], res["kind"], res["note"]) for res in returned_traits} == {
        ("bien codé", "character", None),
        (
            "agressif chiens",
            "problem",
            AGGRESSION_NOTE,
        ),
    }
