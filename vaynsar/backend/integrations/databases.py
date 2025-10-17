from typing import Any, Dict
import os

import psycopg2
import redis


class DatabaseConnections:
    def __init__(self) -> None:
        self.pg_conn = None
        self.redis_client = None

    def connect_postgres(self) -> None:
        self.pg_conn = psycopg2.connect(
            host=os.getenv("POSTGRES_HOST", "localhost"),
            dbname=os.getenv("POSTGRES_DB", "vaynsar"),
            user=os.getenv("POSTGRES_USER", "suryansh"),
            password=os.getenv("POSTGRES_PASSWORD", "secure_password"),
        )

    def connect_redis(self) -> None:
        self.redis_client = redis.Redis(
            host=os.getenv("REDIS_HOST", "localhost"), port=int(os.getenv("REDIS_PORT", "6379"))
        )

    def health(self) -> Dict[str, Any]:
        status = {"postgres": "disconnected", "redis": "disconnected"}
        try:
            if self.pg_conn:
                with self.pg_conn.cursor() as cur:
                    cur.execute("SELECT 1;")
                    _ = cur.fetchone()
                status["postgres"] = "ok"
        except Exception:
            status["postgres"] = "error"
        try:
            if self.redis_client:
                self.redis_client.ping()
                status["redis"] = "ok"
        except Exception:
            status["redis"] = "error"
        return status
