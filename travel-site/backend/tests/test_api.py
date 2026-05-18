from app import app


def test_health() -> None:
    client = app.test_client()
    response = client.get("/api/health")
    assert response.status_code == 200


def test_recommendations_valid() -> None:
    client = app.test_client()
    response = client.get("/api/recommendations?budget=mid&days=3")
    assert response.status_code == 200


def test_recommendations_invalid_budget() -> None:
    client = app.test_client()
    response = client.get("/api/recommendations?budget=vip&days=2")
    assert response.status_code == 400


def test_recommendations_invalid_days() -> None:
    client = app.test_client()
    response = client.get("/api/recommendations?budget=low&days=abc")
    assert response.status_code == 400
