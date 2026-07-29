"""
Tests for API endpoints (schema validation, status codes, serialization).

Run from the project root: python -m unittest discover -s tests
"""

import os
import sys
import unittest
from datetime import date

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "server"))

from app import create_app  # noqa: E402
from extensions import db  # noqa: E402
from models import Exercise, Workout  # noqa: E402


class RouteTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()
        self.ctx = self.app.app_context()
        self.ctx.push()
        db.create_all()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.ctx.pop()

    # --- Workouts ---

    def test_create_and_list_workouts(self):
        response = self.client.post(
            "/workouts",
            json={"date": "2026-07-20", "duration_minutes": 45, "notes": "Test workout"},
        )
        self.assertEqual(response.status_code, 201)

        response = self.client.get("/workouts")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.get_json()), 1)

    def test_create_workout_rejects_invalid_duration(self):
        response = self.client.post(
            "/workouts", json={"date": "2026-07-20", "duration_minutes": -5}
        )
        self.assertEqual(response.status_code, 422)
        self.assertIn("errors", response.get_json())

    def test_create_workout_rejects_missing_date(self):
        response = self.client.post("/workouts", json={"duration_minutes": 30})
        self.assertEqual(response.status_code, 422)

    def test_get_nonexistent_workout_returns_404(self):
        response = self.client.get("/workouts/9999")
        self.assertEqual(response.status_code, 404)

    def test_delete_workout(self):
        create_response = self.client.post(
            "/workouts", json={"date": "2026-07-20", "duration_minutes": 30}
        )
        workout_id = create_response.get_json()["id"]

        delete_response = self.client.delete(f"/workouts/{workout_id}")
        self.assertEqual(delete_response.status_code, 204)

        get_response = self.client.get(f"/workouts/{workout_id}")
        self.assertEqual(get_response.status_code, 404)

    # --- Exercises ---

    def test_create_and_list_exercises(self):
        response = self.client.post(
            "/exercises", json={"name": "Row", "category": "cardio"}
        )
        self.assertEqual(response.status_code, 201)

        response = self.client.get("/exercises")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.get_json()), 1)

    def test_create_exercise_rejects_invalid_category(self):
        response = self.client.post(
            "/exercises", json={"name": "Row", "category": "not-real"}
        )
        self.assertEqual(response.status_code, 422)

    # --- WorkoutExercise (join endpoint) ---

    def test_add_exercise_to_workout(self):
        exercise = Exercise(name="Row", category="cardio")
        workout = Workout(date=date(2026, 7, 20), duration_minutes=30)
        db.session.add_all([exercise, workout])
        db.session.commit()

        response = self.client.post(
            f"/workouts/{workout.id}/exercises/{exercise.id}",
            json={"reps": 10, "sets": 3},
        )
        self.assertEqual(response.status_code, 201)
        body = response.get_json()
        self.assertEqual(len(body["workout_exercises"]), 1)
        self.assertEqual(body["workout_exercises"][0]["reps"], 10)

    def test_add_exercise_to_workout_rejects_invalid_reps(self):
        exercise = Exercise(name="Row", category="cardio")
        workout = Workout(date=date(2026, 7, 20), duration_minutes=30)
        db.session.add_all([exercise, workout])
        db.session.commit()

        response = self.client.post(
            f"/workouts/{workout.id}/exercises/{exercise.id}",
            json={"reps": 0},
        )
        self.assertEqual(response.status_code, 422)

    def test_add_exercise_to_nonexistent_workout_returns_404(self):
        exercise = Exercise(name="Row", category="cardio")
        db.session.add(exercise)
        db.session.commit()

        response = self.client.post(f"/workouts/9999/exercises/{exercise.id}", json={})
        self.assertEqual(response.status_code, 404)


if __name__ == "__main__":
    unittest.main()
