"""
app/core/database.py
====================
MVC ROLE: **MODEL** (backend, data-access plumbing). This is the database
session/config layer — the engine, session factory, ORM Base, and the get_db()
dependency. It is the foundation the Model layer (ORM models) is built on and
the channel Controllers use to read/write data.

The single place where the app connects to PostgreSQL (Supabase).

Three things are defined here and reused everywhere:

  1. engine        -> the low-level connection pool to the database
  2. SessionLocal  -> a factory that creates short-lived DB sessions
  3. Base          -> the parent class every ORM model inherits from
  4. get_db()      -> a FastAPI dependency that hands a session to an
                      endpoint and guarantees it is closed afterward
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from app.core.config import settings

# The engine manages a pool of real connections to Supabase Postgres.
# pool_pre_ping=True checks a connection is still alive before using it
# (important with poolers that may drop idle connections).
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    future=True,            # use SQLAlchemy 2.0 style behavior
)

# A session is your "conversation" with the DB for one unit of work
# (e.g. one HTTP request). SessionLocal() creates a fresh one.
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    future=True,
)

# Every model (User, Job, Application, ...) will inherit from Base.
# SQLAlchemy uses Base to know about all tables for create/migrate.
Base = declarative_base()


def get_db():
    """
    FastAPI dependency that provides a database session.

    Usage inside an endpoint:

        @router.get("/items")
        def list_items(db: Session = Depends(get_db)):
            ...

    The 'yield' gives the session to the endpoint; the 'finally'
    block runs after the response is sent, ensuring we never leak
    a connection even if the endpoint raises an error.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
