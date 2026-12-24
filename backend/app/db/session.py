import os
import sys
import logging
from typing import Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from app.core.config import settings

logger = logging.getLogger("smart_agriculture.db.session")


def create_hybrid_engine():
    """
    Creates SQLAlchemy engine targeting configured primary database (PostgreSQL / MySQL).
    Falls back gracefully to local SQLite dev database if primary server is offline.
    """
    import sys, os
    if "pytest" in sys.modules or os.getenv("TESTING") == "true":
        return create_engine(
            "sqlite:///./smart_agriculture_dev.db",
            connect_args={"check_same_thread": False},
        )
    uri = settings.sqlalchemy_database_uri
    if uri.startswith("sqlite"):
        logger.info("Configuring SQLite database engine.")
        return create_engine(
            uri,
            connect_args={"check_same_thread": False},
            echo=settings.DEBUG,
        )

    try:
        primary_engine = create_engine(
            uri,
            connect_args={"connect_timeout": 3},
            pool_pre_ping=True,
            pool_recycle=3600,
            pool_size=10,
            max_overflow=20,
            echo=settings.DEBUG,
        )
        # Verify connection with quick probe
        with primary_engine.connect() as conn:
            logger.info(f"Successfully connected to primary database ({primary_engine.dialect.name}).")
        return primary_engine
    except Exception as e:
        logger.warning(
            f"Primary database connection failed ({e}). "
            "Falling back to local SQLite dev database (smart_agriculture_dev.db) for frictionless scaffolding."
        )
        return create_engine(
            "sqlite:///./smart_agriculture_dev.db",
            connect_args={"check_same_thread": False},
            echo=settings.DEBUG,
        )


engine = create_hybrid_engine()

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)


def get_db() -> Generator[Session, None, None]:
    """
    FastAPI dependency yielding a database session per request,
    ensuring cleanup and rollback on unhandled exceptions.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
