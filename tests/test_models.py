"""
Tests for model-level validations and table constraints.

Run from the project root: python -m unittest discover -s tests
"""

import os
import sys
import unittest
from datetime import date

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "server"))

from app import create_app  # noqa: E402
from extensions import db  # noqa: E402
from models import Exercise, Workout, WorkoutExercise  # noqa: E402


class ModelValidationTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
        self.app.config["TESTING"] = True
        self.ctx = self.app.app_context()
        self.ctx.push()
        db.create_all()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.ctx.pop()

    def test_exercise_requires_non_blank_name(self):
        with self.assertRaises(ValueError):
            Exercise(name="   ", category="strength")

    def test_exercise_rejects_invalid_category(self):
        with self.assertRaises(ValueError):
            Exercise(name="Lunge", category="not-a-real-category")

    def test_exercise_accepts_valid_data(self):
        exercise = Exercise(name="Deadlift", category="strength")
        db.session.add(exercise)
        db.session.commit()
        self.assertIsNotNone(exercise.id)

    def test_exercise_name_unique_constraint(self):
        db.session.add(Exercise(name="Deadlift", category="strength"))
        db.session.commit()
        db.session.add(Exercise(name="Deadlift", category="strength"))
        with self.assertRaises(Exception):
            db.session.commit()

    def test_workout_requires_positive_duration(self):
        with self.assertRaises(ValueError):
            Workout(date=date.today(), duration_minutes=0)

    def test_workout_rejects_duration_over_24_hours(self):
        with self.assertRaises(ValueError):
            Workout(date=date.today(), duration_minutes=1500)

    def test_workout_exercise_rejects_non_positive_reps(self):
        with self.assertRaises(ValueError):
            WorkoutExercise(reps=0)

    def test_workout_exercise_rejects_non_positive_sets(self):
        with self.assertRaises(ValueError):
            WorkoutExercise(sets=-1)

    def test_workout_exercise_allows_null_reps_sets_duration(self):
        # None is a valid "not tracked for this pairing" value.
        workout_exercise = WorkoutExercise(reps=None, sets=None, duration_seconds=None)
        self.assertIsNone(workout_exercise.reps)


if __name__ == "__main__":
    unittest.main()
