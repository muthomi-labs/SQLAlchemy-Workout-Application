"""
Shared Flask extension instances.

These are instantiated here (not in app.py or models.py) so that both
`app.py` and `models.py` can import `db` without creating a circular
import: app.py needs models registered before `db.create_all()` /
migrations can see them, and models.py needs `db` to define columns.
Routing both through a neutral `extensions` module breaks that cycle.
"""

from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
migrate = Migrate()
