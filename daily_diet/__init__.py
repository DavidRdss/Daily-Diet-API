import os

from flask import Flask, jsonify
from sqlalchemy.exc import SQLAlchemyError

from .extensions import db
from .routes import meals_bp


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY=os.getenv("SECRET_KEY", "dev-only-change-me"),
        SQLALCHEMY_DATABASE_URI=os.getenv("DATABASE_URL", "sqlite:///daily_diet.db"),
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        DEBUG=os.getenv("FLASK_DEBUG", "0").lower() in {"1", "true", "yes"},
    )
    if test_config:
        app.config.update(test_config)

    os.makedirs(app.instance_path, exist_ok=True)
    db.init_app(app)

    from . import models  # noqa: F401

    app.register_blueprint(meals_bp, url_prefix="/meals")

    @app.get("/")
    def home():
        return jsonify({
            "message": "Daily Diet API",
            "status": "online",
            "endpoints": {"meals": "/meals", "meal_by_id": "/meals/<id>", "summary": "/meals/summary"},
        }), 200

    @app.errorhandler(404)
    def not_found(_error):
        return jsonify({"error": "Recurso não encontrado."}), 404

    @app.errorhandler(405)
    def method_not_allowed(_error):
        return jsonify({"error": "Método HTTP não permitido para esta rota."}), 405

    @app.errorhandler(SQLAlchemyError)
    def database_error(_error):
        db.session.rollback()
        return jsonify({"error": "Erro interno ao acessar o banco de dados."}), 500

    with app.app_context():
        db.create_all()
    return app
