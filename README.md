# Workout Tracker API

A backend REST API for a workout tracking application used by personal
trainers. Trainers can define reusable `Exercise` records, log
`Workout` sessions, and attach exercises to a workout with the
reps/sets/duration performed in that session.

Built with Flask, Flask-SQLAlchemy, Flask-Migrate, and Marshmallow.

## Data model

- **Exercise** — a reusable exercise definition (`name`, `category`, `equipment_needed`).
- **Workout** — a single training session (`date`, `duration_minutes`, `notes`).
- **WorkoutExercise** — the join between a `Workout` and an `Exercise`
  for one session, carrying `reps`, `sets`, and `duration_seconds`.
  This is modeled as its own table (an "association object"), not a
  bare many-to-many table, because it has its own data.

## Tech stack

| Layer | Tool |
|---|---|
| Web framework | Flask 2.2.2 |
| ORM | Flask-SQLAlchemy 3.0.3 |
| Migrations | Flask-Migrate 3.1.0 |
| Serialization / validation | Marshmallow 3.20.1 |
| Database (dev) | SQLite |
| Dependency management | Pipenv |
| Tests | `unittest` (Python standard library — no extra dependency) |

## Installation

From the project root (where the `Pipfile` lives):

```bash
pipenv install --dev
pipenv shell
```

Then set up the database (these commands run from inside `server/`):

```bash
cd server
flask db init          # only needed once, the first time
flask db migrate -m "Initial migration"
flask db upgrade
python seed.py
```

`flask db init` creates the `migrations/` folder; `flask db migrate`
generates a migration script from your models; `flask db upgrade`
applies it, creating `server/instance/app.db`. `seed.py` is safe to
re-run any time you want to reset your local data.

## Running the app

From `server/`:

```bash
python app.py
```

The API is served at `http://localhost:5555`.

## Running tests

From the project root:

```bash
python -m unittest discover -s tests
```

## API endpoints

### Workouts

| Method | Path | Description |
|---|---|---|
| `GET` | `/workouts` | List all workouts. |
| `GET` | `/workouts/<id>` | Show a single workout, including its associated exercises with reps/sets/duration. |
| `POST` | `/workouts` | Create a workout. Body: `{"date": "YYYY-MM-DD", "duration_minutes": int, "notes": str (optional)}`. |
| `DELETE` | `/workouts/<id>` | Delete a workout (and its associated `WorkoutExercise` rows, via cascade). |
| `POST` | `/workouts/<workout_id>/exercises/<exercise_id>` | Attach an existing exercise to an existing workout. Body: `{"reps": int, "sets": int, "duration_seconds": int}` (all optional). |

### Exercises

| Method | Path | Description |
|---|---|---|
| `GET` | `/exercises` | List all exercises. |
| `GET` | `/exercises/<id>` | Show a single exercise, including the workouts it's used in. |
| `POST` | `/exercises` | Create an exercise. Body: `{"name": str, "category": "cardio"\|"strength"\|"flexibility"\|"balance", "equipment_needed": bool (optional)}`. |
| `DELETE` | `/exercises/<id>` | Delete an exercise (and its associated `WorkoutExercise` rows, via cascade). |

## Validation layers

Each field is validated at up to three layers, each catching bad data
for a different reason — see the comments at the top of `schemas.py`
for the full rationale:

1. **Schema validation** (Marshmallow) — rejects malformed API input before it reaches a model.
2. **Model validation** (`@validates` in `models.py`) — guarantees no model instance can ever hold invalid data, regardless of how it was constructed.
3. **Table constraints** (`CheckConstraint` / `unique=True` in `models.py`) — the database's own last line of defense.

## Project structure

```
workout-tracker-api/
├── Pipfile
├── server/
│   ├── app.py            # application factory, entry point, error handlers
│   ├── extensions.py     # shared db / migrate instances (avoids circular imports)
│   ├── models.py         # SQLAlchemy models, constraints, validations
│   ├── schemas.py        # Marshmallow schemas
│   ├── seed.py           # example data
│   └── routes/
│       ├── workouts.py
│       └── exercises.py
└── tests/
    ├── test_models.py
    └── test_routes.py
```
