from flask import Flask, jsonify
from marshmallow import ValidationError

from extensions import db, migrate

# SQLAlchemy's metadata before `flask db migrate` / `db.create_all()`
# inspect it. Without this import, Flask-Migrate would see an empty schema.
import models  # noqa: F401

from routes.exercises import exercises_bp
from routes.workouts import workouts_bp


def create_app():
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///app.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)
    migrate.init_app(app, db)

    app.register_blueprint(workouts_bp)
    app.register_blueprint(exercises_bp)

    @app.errorhandler(404)
    def not_found(_error):
        return jsonify({"error": "Resource not found."}), 404

    @app.errorhandler(ValidationError)
    def handle_validation_error(error):
     
        return jsonify({"errors": error.messages}), 422

    return app


app = create_app()

if __name__ == "__main__":
    app.run(port=5555, debug=True)
