import os

from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    os.makedirs(app.instance_path, exist_ok=True)

    app.config.from_mapping(
        SQLALCHEMY_DATABASE_URI=f"sqlite:///{os.path.join(app.instance_path, 'daily_diet.db')}",
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        JSON_SORT_KEYS=False,
    )

    if test_config:
        app.config.update(test_config)

    db.init_app(app)

    from app.routes import meals_bp
    from app.models import Meal  # noqa: F401

    app.register_blueprint(meals_bp, url_prefix="/api")

    @app.get("/")
    def index():
        return jsonify({
            "message": "Daily Diet API está funcionando!",
            "docs": "Consulte o README para ver as rotas disponíveis."
        })

    @app.errorhandler(404)
    def not_found(_error):
        return jsonify({"error": "Rota não encontrada."}), 404

    @app.errorhandler(405)
    def method_not_allowed(_error):
        return jsonify({"error": "Método HTTP não permitido para esta rota."}), 405

    with app.app_context():
        db.create_all()

    return app
