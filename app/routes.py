from datetime import date, datetime, time, timezone

from flask import Blueprint, jsonify, request
from sqlalchemy import func

from app import db
from app.models import Meal

meals_bp = Blueprint("meals", __name__)


def parse_datetime(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("'date_time' deve ser uma data e hora em formato ISO 8601.")
    try:
        parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("'date_time' inválido. Use ISO 8601, por exemplo: 2026-12-07T12:30:00-03:00.") from exc

    if parsed.tzinfo is not None:
        parsed = parsed.astimezone(timezone.utc).replace(tzinfo=None)
    return parsed


def validate_payload(data, partial=False):
    if not isinstance(data, dict):
        raise ValueError("O corpo da requisição deve ser um objeto JSON.")

    allowed = {"name", "description", "date_time", "in_diet"}
    unknown = set(data) - allowed
    if unknown:
        raise ValueError(f"Campo(s) não reconhecido(s): {', '.join(sorted(unknown))}.")

    result = {}
    if not partial or "name" in data:
        name = data.get("name")
        if not isinstance(name, str) or not name.strip():
            raise ValueError("'name' é obrigatório e deve ser um texto.")
        if len(name.strip()) > 120:
            raise ValueError("'name' deve ter no máximo 120 caracteres.")
        result["name"] = name.strip()

    if not partial or "date_time" in data:
        result["date_time"] = parse_datetime(data.get("date_time"))

    if "description" in data:
        description = data["description"]
        if description is not None and not isinstance(description, str):
            raise ValueError("'description' deve ser um texto ou null.")
        result["description"] = description.strip() if description else None
    elif not partial:
        result["description"] = None

    if "in_diet" in data:
        if not isinstance(data["in_diet"], bool):
            raise ValueError("'in_diet' deve ser true ou false.")
        result["in_diet"] = data["in_diet"]
    elif not partial:
        result["in_diet"] = True

    return result


def json_body():
    data = request.get_json(silent=True)
    if data is None:
        raise ValueError("Envie um corpo JSON válido com o cabeçalho Content-Type: application/json.")
    return data


@meals_bp.get("/meals")
def list_meals():
    query = Meal.query

    date_filter = request.args.get("date")
    if date_filter:
        try:
            selected_date = date.fromisoformat(date_filter)
        except ValueError:
            return jsonify({"error": "'date' deve estar no formato YYYY-MM-DD."}), 400
        start = datetime.combine(selected_date, time.min)
        end = datetime.combine(selected_date, time.max)
        query = query.filter(Meal.date_time >= start, Meal.date_time <= end)

    diet_filter = request.args.get("in_diet")
    if diet_filter is not None:
        if diet_filter.lower() not in {"true", "false"}:
            return jsonify({"error": "'in_diet' deve ser true ou false."}), 400
        query = query.filter(Meal.in_diet.is_(diet_filter.lower() == "true"))

    meals = query.order_by(Meal.date_time.desc()).all()
    return jsonify([meal.to_dict() for meal in meals]), 200


@meals_bp.get("/meals/summary")
def meal_summary():
    total = db.session.query(func.count(Meal.id)).scalar() or 0
    within_diet = db.session.query(func.count(Meal.id)).filter(Meal.in_diet.is_(True)).scalar() or 0
    outside_diet = total - within_diet
    return jsonify({
        "total_meals": total,
        "meals_within_diet": within_diet,
        "meals_outside_diet": outside_diet,
    }), 200


@meals_bp.post("/meals")
def create_meal():
    try:
        values = validate_payload(json_body())
        meal = Meal(**values)
        db.session.add(meal)
        db.session.commit()
        return jsonify(meal.to_dict()), 201
    except ValueError as error:
        db.session.rollback()
        return jsonify({"error": str(error)}), 400


@meals_bp.get("/meals/<int:meal_id>")
def get_meal(meal_id):
    meal = db.session.get(Meal, meal_id)
    if meal is None:
        return jsonify({"error": "Refeição não encontrada."}), 404
    return jsonify(meal.to_dict()), 200


@meals_bp.put("/meals/<int:meal_id>")
def replace_meal(meal_id):
    meal = db.session.get(Meal, meal_id)
    if meal is None:
        return jsonify({"error": "Refeição não encontrada."}), 404
    try:
        values = validate_payload(json_body())
        for field, value in values.items():
            setattr(meal, field, value)
        db.session.commit()
        return jsonify(meal.to_dict()), 200
    except ValueError as error:
        db.session.rollback()
        return jsonify({"error": str(error)}), 400


@meals_bp.patch("/meals/<int:meal_id>")
def update_meal(meal_id):
    meal = db.session.get(Meal, meal_id)
    if meal is None:
        return jsonify({"error": "Refeição não encontrada."}), 404
    try:
        values = validate_payload(json_body(), partial=True)
        if not values:
            raise ValueError("Informe ao menos um campo para atualizar.")
        for field, value in values.items():
            setattr(meal, field, value)
        db.session.commit()
        return jsonify(meal.to_dict()), 200
    except ValueError as error:
        db.session.rollback()
        return jsonify({"error": str(error)}), 400


@meals_bp.delete("/meals/<int:meal_id>")
def delete_meal(meal_id):
    meal = db.session.get(Meal, meal_id)
    if meal is None:
        return jsonify({"error": "Refeição não encontrada."}), 404
    db.session.delete(meal)
    db.session.commit()
    return jsonify({"message": "Refeição excluída com sucesso."}), 200
