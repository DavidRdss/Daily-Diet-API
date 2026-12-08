from datetime import date, datetime, timedelta

from flask import Blueprint, jsonify, request

from .extensions import db
from .models import Meal
from .validation import ValidationError, parse_meal_payload

meals_bp = Blueprint("meals", __name__)


def json_body():
    if not request.is_json:
        raise ValidationError("Envie o corpo com Content-Type: application/json.")
    return request.get_json(silent=True)


@meals_bp.route("", methods=["GET", "POST"])
def meals_collection():
    if request.method == "POST":
        try:
            payload = parse_meal_payload(json_body())
        except ValidationError as error:
            return jsonify({"error": str(error)}), 400
        meal = Meal(**payload)
        db.session.add(meal)
        db.session.commit()
        return jsonify({"message": "Refeição cadastrada com sucesso.", "meal": meal.to_dict()}), 201

    query = Meal.query
    diet_filter = request.args.get("in_diet")
    if diet_filter is not None:
        normalized = diet_filter.lower()
        if normalized not in {"true", "false"}:
            return jsonify({"error": "O filtro in_diet aceita apenas true ou false."}), 400
        query = query.filter_by(in_diet=normalized == "true")

    date_filter = request.args.get("date")
    if date_filter:
        try:
            selected_date = date.fromisoformat(date_filter)
        except ValueError:
            return jsonify({"error": "O filtro date deve estar no formato YYYY-MM-DD."}), 400
        start = datetime.combine(selected_date, datetime.min.time())
        query = query.filter(Meal.date_time >= start, Meal.date_time < start + timedelta(days=1))

    meals = query.order_by(Meal.date_time.desc()).all()
    return jsonify({"total": len(meals), "meals": [meal.to_dict() for meal in meals]}), 200


@meals_bp.get("/summary")
def meals_summary():
    total = Meal.query.count()
    within = Meal.query.filter_by(in_diet=True).count()
    return jsonify({"total_meals": total, "within_diet": within, "outside_diet": total - within}), 200


@meals_bp.route("/<int:meal_id>", methods=["GET", "PUT", "PATCH", "DELETE"])
def meal_detail(meal_id):
    meal = db.session.get(Meal, meal_id)
    if meal is None:
        return jsonify({"error": "Refeição não encontrada."}), 404
    if request.method == "GET":
        return jsonify({"meal": meal.to_dict()}), 200
    if request.method == "DELETE":
        db.session.delete(meal)
        db.session.commit()
        return jsonify({"message": "Refeição removida com sucesso."}), 200

    try:
        payload = parse_meal_payload(json_body(), partial=request.method == "PATCH")
    except ValidationError as error:
        return jsonify({"error": str(error)}), 400
    for field, value in payload.items():
        setattr(meal, field, value)
    db.session.commit()
    return jsonify({"message": "Refeição atualizada com sucesso.", "meal": meal.to_dict()}), 200
