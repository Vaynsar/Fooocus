from __future__ import annotations

import os
from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


POSTGRES_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg2://suryansh:secure_password@localhost:5432/vaynsar",
)

autocommit_engine = create_engine(POSTGRES_URL, pool_pre_ping=True, future=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=autocommit_engine, future=True)


def get_db() -> Generator:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
