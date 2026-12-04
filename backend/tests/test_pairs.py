from fastapi.testclient import TestClient


def test_create_pair(client: TestClient) -> None:
    response = client.post("/pairs", json={"human_name": "Thanh", "dog_name": "Natto"})

    assert response.status_code == 201
    data = response.json()
    assert data["human_name"] == "Thanh"
    assert data["dog_name"] == "Natto"
    assert data["id"] is not None