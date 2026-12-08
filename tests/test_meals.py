import pytest

from app import create_app, db


@pytest.fixture()
def client(tmp_path):
    database = tmp_path / "test.db"
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": f"sqlite:///{database}",
    })
    with app.test_client() as test_client:
        yield test_client
    with app.app_context():
        db.drop_all()


def sample_meal(**overrides):
    data = {
        "name": "Almoço",
        "description": "Arroz, feijão e frango",
        "date_time": "2026-12-07T12:30:00-03:00",
        "in_diet": True,
    }
    data.update(overrides)
    return data


def test_create_and_get_meal(client):
    created = client.post("/api/meals", json=sample_meal())
    assert created.status_code == 201
    meal_id = created.get_json()["id"]

    response = client.get(f"/api/meals/{meal_id}")
    assert response.status_code == 200
    assert response.get_json()["name"] == "Almoço"
    assert response.get_json()["in_diet"] is True


def test_list_filter_update_and_delete(client):
    client.post("/api/meals", json=sample_meal())
    client.post("/api/meals", json=sample_meal(name="Sobremesa", in_diet=False))

    filtered = client.get("/api/meals?in_diet=false")
    assert filtered.status_code == 200
    assert len(filtered.get_json()) == 1
    meal_id = filtered.get_json()[0]["id"]

    updated = client.patch(f"/api/meals/{meal_id}", json={"name": "Doce"})
    assert updated.status_code == 200
    assert updated.get_json()["name"] == "Doce"

    deleted = client.delete(f"/api/meals/{meal_id}")
    assert deleted.status_code == 200
    assert client.get(f"/api/meals/{meal_id}").status_code == 404


def test_validation_rejects_invalid_payload(client):
    response = client.post("/api/meals", json={"name": "", "date_time": "not-a-date"})
    assert response.status_code == 400
    assert "error" in response.get_json()


def test_summary(client):
    client.post("/api/meals", json=sample_meal())
    client.post("/api/meals", json=sample_meal(name="Lanche", in_diet=False))

    response = client.get("/api/meals/summary")
    assert response.status_code == 200
    assert response.get_json() == {
        "total_meals": 2,
        "meals_within_diet": 1,
        "meals_outside_diet": 1,
    }
