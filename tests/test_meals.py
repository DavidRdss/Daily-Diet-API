MEAL = {
    "name": "Almoço",
    "description": "Arroz, feijão e frango",
    "date_time": "2026-12-07T12:30:00-03:00",
    "in_diet": True,
}


def test_create_and_get_meal(client):
    created = client.post("/meals", json=MEAL)
    assert created.status_code == 201
    meal_id = created.get_json()["meal"]["id"]
    response = client.get(f"/meals/{meal_id}")
    assert response.status_code == 200
    assert response.get_json()["meal"]["name"] == "Almoço"
    assert response.get_json()["meal"]["in_diet"] is True


def test_list_and_filter_meals(client):
    client.post("/meals", json=MEAL)
    client.post("/meals", json={**MEAL, "name": "Sobremesa", "in_diet": False})
    assert client.get("/meals").get_json()["total"] == 2
    filtered = client.get("/meals?in_diet=false").get_json()
    assert filtered["total"] == 1
    assert filtered["meals"][0]["name"] == "Sobremesa"


def test_update_meal(client):
    meal_id = client.post("/meals", json=MEAL).get_json()["meal"]["id"]
    response = client.patch(f"/meals/{meal_id}", json={"in_diet": False})
    assert response.status_code == 200
    assert response.get_json()["meal"]["in_diet"] is False


def test_delete_meal(client):
    meal_id = client.post("/meals", json=MEAL).get_json()["meal"]["id"]
    assert client.delete(f"/meals/{meal_id}").status_code == 200
    assert client.get(f"/meals/{meal_id}").status_code == 404


def test_validation_errors(client):
    assert client.post("/meals", json={"name": "Incompleta"}).status_code == 400
    assert client.post("/meals", json={**MEAL, "in_diet": "sim"}).status_code == 400


def test_summary(client):
    client.post("/meals", json=MEAL)
    client.post("/meals", json={**MEAL, "name": "Lanche", "in_diet": False})
    assert client.get("/meals/summary").get_json() == {
        "total_meals": 2, "within_diet": 1, "outside_diet": 1
    }
