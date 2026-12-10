from fastapi.testclient import TestClient
from sqlmodel import Session

from api.models import Pair, PairTrait, Trait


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
                trait=traits["dog agressive"],
                note="il n'agresse qu'au contact lorsqu'il y va perpendiculairement, en groupe il ne fait pas ça",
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
            "il n'agresse qu'au contact lorsqu'il y va perpendiculairement, en groupe il ne fait pas ça",
        ),
    }


def test_create_pair_with_traits_and_notes(
    client: TestClient, traits: dict[str, Trait]
) -> None:
    payload: dict[str, object] = {
        "human_name": "Thanh",
        "dog_name": "Natto",
        "traits": [
            {"trait_id": traits["well coded"].id},
            {
                "trait_id": traits["dog agressive"].id,
                "note": "il n'agresse qu'au contact lorsqu'il y va perpendiculairement, en groupe il ne fait pas ça",
            },
        ],
    }
    response = client.post("/pairs", json=payload)

    assert response.status_code == 201
    assert {(trait["name"], trait["note"]) for trait in response.json()["traits"]} == {
        ("bien codé", None),
        (
            "agressif chiens",
            "il n'agresse qu'au contact lorsqu'il y va perpendiculairement, en groupe il ne fait pas ça",
        ),
    }


def test_create_pair_rejects_unknown_trait(
    client: TestClient, traits: dict[str, Trait]
) -> None:
    payload: dict[str, object] = {
        "human_name": "Thanh",
        "dog_name": "Natto",
        "traits": [
            {"trait_id": 10117},
        ],
    }
    response = client.post("/pairs", json=payload)

    assert response.status_code == 422
    assert client.get("/pairs").json() == []


def test_create_pair_rejects_duplicate_trait(
    client: TestClient, traits: dict[str, Trait]
) -> None:
    payload: dict[str, object] = {
        "human_name": "Thanh",
        "dog_name": "Natto",
        "traits": [
            {"trait_id": traits["well coded"].id},
            {"trait_id": traits["well coded"].id},
        ],
    }
    response = client.post("/pairs", json=payload)

    assert response.status_code == 422
    assert client.get("/pairs").json() == []
