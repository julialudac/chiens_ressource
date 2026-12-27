from fastapi.testclient import TestClient
from sqlmodel import Session, select

from api.models import Availability


def test_delete_pair_removes_its_availabilities(
    client: TestClient, session: Session
) -> None:
    payload: dict[str, object] = {
        "human_name": "Thanh",
        "dog_name": "Natto",
        "availabilities": [{"day": "wednesday", "period": "afternoon"}],
    }
    created = client.post("/pairs", json=payload).json()
    assert len(session.exec(select(Availability)).all()) == 1

    response = client.delete(f"/pairs/{created['id']}")

    assert response.status_code == 204
    assert session.exec(select(Availability)).all() == []
