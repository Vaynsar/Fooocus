from __future__ import annotations

from sqlalchemy import create_engine

from .db_models import Base


def main() -> None:
    # Use DATABASE_URL env var
    import os

    db_url = os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg2://suryansh:secure_password@localhost:5432/vaynsar",
    )
    engine = create_engine(db_url, future=True)
    Base.metadata.create_all(engine)
    print("Database initialized.")


if __name__ == "__main__":
    main()
