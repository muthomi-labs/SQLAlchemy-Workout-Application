"""
Database models for the Workout Tracker API.

Relationship design
--------------------
`Workout` and `Exercise` are related many-to-many, but the join between
them (`WorkoutExercise`) carries its own data: reps, sets, and
duration_seconds for that specific pairing. Because the join table has
attributes of its own, it is modeled as an **association object**
(a full model with its own primary key and two one-to-many
relationships) rather than a plain `secondary=` association table.
A `secondary=` table only works when the join carries no data of its
own — that's not the case here.
"""

from sqlalchemy import CheckConstraint
from sqlalchemy.ext.associationproxy import association_proxy
from sqlalchemy.orm import validates

from extensions import db


class Exercise(db.Model):
    """A reusable exercise definition (e.g. 'Barbell Squat')."""

    __tablename__ = "exercises"

    VALID_CATEGORIES = {"cardio", "strength", "flexibility", "balance"}

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    category = db.Column(db.String(50), nullable=False)
    equipment_needed = db.Column(db.Boolean, nullable=False, default=False)

    # One-to-many side of the association object pattern.
    workout_exercises = db.relationship(
        "WorkoutExercise",
        back_populates="exercise",
        cascade="all, delete-orphan",
    )

    # Convenience read-through to the related Workouts without exposing
    # the join model to callers who just want "which workouts use this?".
    workouts = association_proxy("workout_exercises", "workout")

    __table_args__ = (
        # --- Table constraint #1: enforced by the database itself ---
        CheckConstraint(
            "length(trim(name)) > 0", name="ck_exercise_name_not_blank"
        ),
        # --- Table constraint #2 ---
        CheckConstraint(
            "length(trim(category)) > 0", name="ck_exercise_category_not_blank"
        ),
    )

    # --- Model validation #1: Python-level, runs on attribute assignment ---
    @validates("name")
    def validate_name(self, key, value):
        if not value or not value.strip():
            raise ValueError("Exercise name cannot be blank.")
        if len(value.strip()) > 100:
            raise ValueError("Exercise name must be 100 characters or fewer.")
        return value.strip()

    # --- Model validation #2 ---
    @validates("category")
    def validate_category(self, key, value):
        if not value or not value.strip():
            raise ValueError("Exercise category cannot be blank.")
        normalized = value.strip().lower()
        if normalized not in self.VALID_CATEGORIES:
            raise ValueError(
                f"category must be one of: {', '.join(sorted(self.VALID_CATEGORIES))}."
            )
        return normalized

    def __repr__(self):
        return f"<Exercise {self.id}: {self.name} ({self.category})>"


class Workout(db.Model):
    """A single workout session performed on a given date."""

    __tablename__ = "workouts"

    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False)
    duration_minutes = db.Column(db.Integer, nullable=False)
    notes = db.Column(db.Text, nullable=True)

    workout_exercises = db.relationship(
        "WorkoutExercise",
        back_populates="workout",
        cascade="all, delete-orphan",
    )

    exercises = association_proxy("workout_exercises", "exercise")

    __table_args__ = (
        # --- Table constraint: duration must be a real, positive value ---
        CheckConstraint(
            "duration_minutes > 0", name="ck_workout_duration_positive"
        ),
    )

    # --- Model validation: upper bound a CHECK constraint can't express
    # as clearly (business rule: no single workout exceeds 24 hours) ---
    @validates("duration_minutes")
    def validate_duration_minutes(self, key, value):
        if value is None or value <= 0:
            raise ValueError("duration_minutes must be a positive integer.")
        if value > 1440:
            raise ValueError("duration_minutes cannot exceed 1440 (24 hours).")
        return value

    def __repr__(self):
        return f"<Workout {self.id} on {self.date}>"


class WorkoutExercise(db.Model):
    """
    Association object joining a Workout and an Exercise, carrying the
    reps/sets/duration data specific to that pairing.
    """

    __tablename__ = "workout_exercises"

    id = db.Column(db.Integer, primary_key=True)
    workout_id = db.Column(
        db.Integer, db.ForeignKey("workouts.id"), nullable=False
    )
    exercise_id = db.Column(
        db.Integer, db.ForeignKey("exercises.id"), nullable=False
    )
    reps = db.Column(db.Integer, nullable=True)
    sets = db.Column(db.Integer, nullable=True)
    duration_seconds = db.Column(db.Integer, nullable=True)

    workout = db.relationship("Workout", back_populates="workout_exercises")
    exercise = db.relationship("Exercise", back_populates="workout_exercises")

    __table_args__ = (
        CheckConstraint(
            "reps IS NULL OR reps > 0", name="ck_we_reps_positive"
        ),
        CheckConstraint(
            "sets IS NULL OR sets > 0", name="ck_we_sets_positive"
        ),
        CheckConstraint(
            "duration_seconds IS NULL OR duration_seconds > 0",
            name="ck_we_duration_seconds_positive",
        ),
    )

    @validates("reps")
    def validate_reps(self, key, value):
        if value is not None and value <= 0:
            raise ValueError("reps must be a positive integer.")
        return value

    @validates("sets")
    def validate_sets(self, key, value):
        if value is not None and value <= 0:
            raise ValueError("sets must be a positive integer.")
        return value

    @validates("duration_seconds")
    def validate_duration_seconds(self, key, value):
        if value is not None and value <= 0:
            raise ValueError("duration_seconds must be a positive integer.")
        return value

    def __repr__(self):
        return (
            f"<WorkoutExercise workout={self.workout_id} "
            f"exercise={self.exercise_id}>"
        )
