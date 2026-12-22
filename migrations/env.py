from alembic import context
from app.db.engine import engine
from app.db.base import Base
import app.models  # регистрирует модели в Base.metadata


def migrate(**options):
    context.configure(target_metadata=Base.metadata, render_as_batch=True, **options)
    with context.begin_transaction():
        context.run_migrations()


if context.is_offline_mode():
    migrate(url=engine.url, literal_binds=True)
else:
    with engine.connect() as connection:
        migrate(connection=connection)
