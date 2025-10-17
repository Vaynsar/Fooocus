import os
import psycopg2

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS mission_logs (
    id SERIAL PRIMARY KEY,
    timestamp TIMESTAMP,
    mission_type VARCHAR(100),
    duration INTERVAL,
    outcome TEXT,
    lessons_learned TEXT
);

CREATE TABLE IF NOT EXISTS system_versions (
    id SERIAL PRIMARY KEY,
    component VARCHAR(100),
    version VARCHAR(50),
    changes TEXT,
    performance_metrics JSON
);

CREATE TABLE IF NOT EXISTS contacts (
    id SERIAL PRIMARY KEY,
    name VARCHAR(200),
    relationship VARCHAR(100),
    threat_level INT,
    last_interaction TIMESTAMP
);
"""


def main() -> None:
    conn = psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        dbname=os.getenv("POSTGRES_DB", "vaynsar"),
        user=os.getenv("POSTGRES_USER", "suryansh"),
        password=os.getenv("POSTGRES_PASSWORD", "secure_password"),
    )
    try:
        with conn, conn.cursor() as cur:
            cur.execute(SCHEMA_SQL)
        print("Database initialized.")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
