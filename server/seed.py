#!/usr/bin/env python3
"""
Reset and seed the database with example data for all models.

Safe to run repeatedly: it clears WorkoutExercise, Workout, and Exercise
rows (in that order, to respect foreign key constraints) before
re-inserting fresh example data.
"""

from datetime import date

from app import app
from extensions import db
from models import Exercise, Workout, WorkoutExercise


def seed():
    with app.app_context():
        print("Clearing existing data...")
        # Delete children before parents to respect foreign keys.
        WorkoutExercise.query.delete()
        Workout.query.delete()
        Exercise.query.delete()
        db.session.commit()

        print("Seeding exercises...")
        squat = Exercise(name="Barbell Squat", category="strength", equipment_needed=True)
        pushup = Exercise(name="Push-Up", category="strength", equipment_needed=False)
        run = Exercise(name="Interval Run", category="cardio", equipment_needed=False)
        plank = Exercise(name="Plank", category="flexibility", equipment_needed=False)
        db.session.add_all([squat, pushup, run, plank])
        db.session.commit()

        print("Seeding workouts...")
        leg_day = Workout(
            date=date(2026, 7, 20),
            duration_minutes=60,
            notes="Focus on lower body strength.",
        )
        cardio_day = Workout(
            date=date(2026, 7, 22),
            duration_minutes=30,
            notes="Interval training session.",
        )
        db.session.add_all([leg_day, cardio_day])
        db.session.commit()

        print("Linking exercises to workouts...")
        db.session.add_all(
            [
                WorkoutExercise(
                    workout_id=leg_day.id, exercise_id=squat.id,
                    reps=8, sets=4, duration_seconds=None,
                ),
                WorkoutExercise(
                    workout_id=leg_day.id, exercise_id=plank.id,
                    reps=None, sets=3, duration_seconds=60,
                ),
                WorkoutExercise(
                    workout_id=cardio_day.id, exercise_id=run.id,
                    reps=None, sets=5, duration_seconds=120,
                ),
                WorkoutExercise(
                    workout_id=cardio_day.id, exercise_id=pushup.id,
                    reps=15, sets=3, duration_seconds=None,
                ),
            ]
        )
        db.session.commit()

        print(
            f"Done. {Exercise.query.count()} exercises, "
            f"{Workout.query.count()} workouts, "
            f"{WorkoutExercise.query.count()} workout_exercises."
        )


if __name__ == "__main__":
    seed()
