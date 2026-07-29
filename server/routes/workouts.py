"""Routes for /workouts and the nested add-exercise-to-workout endpoint."""

from flask import Blueprint, jsonify, request
from marshmallow import ValidationError
from sqlalchemy.exc import IntegrityError

from extensions import db
from models import Exercise, Workout, WorkoutExercise
from schemas import workout_exercise_schema, workout_schema, workouts_schema

workouts_bp = Blueprint("workouts", __name__, url_prefix="/workouts")


@workouts_bp.get("")
def list_workouts():
    workouts = Workout.query.all()
    return jsonify(workouts_schema.dump(workouts)), 200


@workouts_bp.get("/<int:workout_id>")
def get_workout(workout_id):
    """Show a single workout with its associated exercises (reps/sets/duration)."""
    workout = db.session.get(Workout, workout_id)
    if workout is None:
        return jsonify({"error": f"Workout {workout_id} not found."}), 404
    return jsonify(workout_schema.dump(workout)), 200


@workouts_bp.post("")
def create_workout():
    json_data = request.get_json(silent=True)
    if not json_data:
        return jsonify({"error": "Request body must be valid JSON."}), 400

    try:
        data = workout_schema.load(json_data)
    except ValidationError as err:
        return jsonify({"errors": err.messages}), 422

    workout = Workout(
        date=data["date"],
        duration_minutes=data["duration_minutes"],
        notes=data.get("notes"),
    )

    try:
        db.session.add(workout)
        db.session.commit()
    except ValueError as err:
        db.session.rollback()
        return jsonify({"error": str(err)}), 422
    except IntegrityError as err:
        db.session.rollback()
        return jsonify(
            {"error": "Database constraint violated.", "detail": str(err.orig)}
        ), 422

    return jsonify(workout_schema.dump(workout)), 201


@workouts_bp.delete("/<int:workout_id>")
def delete_workout(workout_id):
    workout = db.session.get(Workout, workout_id)
    if workout is None:
        return jsonify({"error": f"Workout {workout_id} not found."}), 404

    # cascade="all, delete-orphan" on Workout.workout_exercises handles
    # cleaning up associated WorkoutExercise rows automatically.
    db.session.delete(workout)
    db.session.commit()
    return "", 204


@workouts_bp.post("/<int:workout_id>/exercises/<int:exercise_id>")
def add_exercise_to_workout(workout_id, exercise_id):
    """Attach an existing exercise to an existing workout with reps/sets/duration."""
    workout = db.session.get(Workout, workout_id)
    if workout is None:
        return jsonify({"error": f"Workout {workout_id} not found."}), 404

    exercise = db.session.get(Exercise, exercise_id)
    if exercise is None:
        return jsonify({"error": f"Exercise {exercise_id} not found."}), 404

    json_data = request.get_json(silent=True) or {}
    try:
        data = workout_exercise_schema.load(json_data)
    except ValidationError as err:
        return jsonify({"errors": err.messages}), 422

    workout_exercise = WorkoutExercise(
        workout_id=workout.id,
        exercise_id=exercise.id,
        reps=data.get("reps"),
        sets=data.get("sets"),
        duration_seconds=data.get("duration_seconds"),
    )

    try:
        db.session.add(workout_exercise)
        db.session.commit()
    except ValueError as err:
        db.session.rollback()
        return jsonify({"error": str(err)}), 422
    except IntegrityError as err:
        db.session.rollback()
        return jsonify(
            {"error": "Database constraint violated.", "detail": str(err.orig)}
        ), 422

    return jsonify(workout_schema.dump(workout)), 201
