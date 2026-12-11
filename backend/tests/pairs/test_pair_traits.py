from fastapi.testclient import TestClient
from sqlmodel import Session

from api.models import Pair, PairTrait, Trait

AGGRESSION_NOTE = "il n'agresse qu'au contact lorsqu'il y va perpendiculairement, en groupe il ne fait pas ça"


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


def test_create_pair_with_traits_and_notes(
    client: TestClient, traits: dict[str, Trait]
) -> None:
    payload: dict[str, object] = {
        "human_name": "Thanh",
        "dog_name": "Natto",
        "traits": [
            {"trait_id": traits["well coded"].id},
            {
                "trait_id": traits["dog aggressive"].id,
                "note": AGGRESSION_NOTE,
            },
        ],
    }
    response = client.post("/pairs", json=payload)

    assert response.status_code == 201
    assert {(trait["name"], trait["note"]) for trait in response.json()["traits"]} == {
        ("bien codé", None),
        (
            "agressif chiens",
            AGGRESSION_NOTE,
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
    detail = response.json()["detail"][0]
    assert detail["type"] == "invalid_traits"
    assert detail["loc"] == ["body", "traits"]
    assert detail["msg"] == "Unknown trait IDs: [10117]"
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
    detail = response.json()["detail"][0]
    assert detail["type"] == "invalid_traits"
    assert detail["loc"] == ["body", "traits"]
    assert detail["msg"] == "Duplicate trait IDs are not allowed."
    assert client.get("/pairs").json() == []
