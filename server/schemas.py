"""
Marshmallow schemas for request deserialization (load) and response
serialization (dump).

These validations intentionally mirror the model-level `@validates`
checks (see models.py) and the DB CheckConstraints (see __table_args__
in models.py). That's not redundancy for its own sake — each layer
catches the same bad input at a different point for a different reason:

- Schema validation: rejects malformed input at the API boundary,
  before it ever touches a model instance, and returns a clean 422
  with a field-level error message.
- Model validation (@validates): the last line of defense inside the
  domain layer itself, so the object can never be in an invalid state
  no matter how it's constructed (schema, shell, seed script, etc).
- Table constraint: the database's own guarantee, in case any code
  path bypasses the ORM's Python-level validation entirely.
"""

from marshmallow import Schema, fields, validate


class WorkoutExerciseSchema(Schema):
    id = fields.Int(dump_only=True)
    workout_id = fields.Int(dump_only=True)
    exercise_id = fields.Int(dump_only=True)

    # --- Schema validation #1 ---
    reps = fields.Int(
        allow_none=True,
        load_default=None,
        validate=validate.Range(min=1, error="reps must be at least 1."),
    )
    # --- Schema validation #2 ---
    sets = fields.Int(
        allow_none=True,
        load_default=None,
        validate=validate.Range(min=1, error="sets must be at least 1."),
    )
    duration_seconds = fields.Int(
        allow_none=True,
        load_default=None,
        validate=validate.Range(
            min=1, error="duration_seconds must be at least 1."
        ),
    )

    exercise_name = fields.Method("get_exercise_name", dump_only=True)

    def get_exercise_name(self, obj):
        return obj.exercise.name if obj.exercise else None


class ExerciseSchema(Schema):
    id = fields.Int(dump_only=True)

    name = fields.Str(
        required=True,
        validate=validate.Length(
            min=1,
            max=100,
            error="name must be between 1 and 100 characters.",
        ),
    )
    category = fields.Str(
        required=True,
        validate=validate.OneOf(
            ["cardio", "strength", "flexibility", "balance"],
            error="category must be one of: cardio, strength, flexibility, balance.",
        ),
    )
    equipment_needed = fields.Bool(load_default=False)

    workout_exercises = fields.Nested(
        WorkoutExerciseSchema, many=True, dump_only=True
    )


class WorkoutSchema(Schema):
    id = fields.Int(dump_only=True)
    date = fields.Date(required=True)
    duration_minutes = fields.Int(
        required=True,
        validate=validate.Range(
            min=1,
            max=1440,
            error="duration_minutes must be between 1 and 1440.",
        ),
    )
    notes = fields.Str(required=False, allow_none=True)

    workout_exercises = fields.Nested(
        WorkoutExerciseSchema, many=True, dump_only=True
    )


exercise_schema = ExerciseSchema()
exercises_schema = ExerciseSchema(many=True)

workout_schema = WorkoutSchema()
workouts_schema = WorkoutSchema(many=True)

workout_exercise_schema = WorkoutExerciseSchema()
