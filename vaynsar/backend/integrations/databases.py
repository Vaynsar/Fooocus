"""
Database Integration for VAYNSAR
PostgreSQL and Redis handlers
"""

import asyncio
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
import json

logger = logging.getLogger(__name__)


class PostgresHandler:
    """
    PostgreSQL database handler
    """
    
    def __init__(
        self,
        host: str = "localhost",
        port: int = 5432,
        database: str = "vaynsar",
        user: str = "suryansh",
        password: str = ""
    ):
        self.host = host
        self.port = port
        self.database = database
        self.user = user
        self.password = password
        self.pool = None
    
    async def connect(self):
        """Establish database connection pool"""
        try:
            import asyncpg
            
            self.pool = await asyncpg.create_pool(
                host=self.host,
                port=self.port,
                database=self.database,
                user=self.user,
                password=self.password,
                min_size=2,
                max_size=10
            )
            
            logger.info(f"Connected to PostgreSQL: {self.database}")
        
        except ImportError:
            logger.error("asyncpg not installed. Install with: pip install asyncpg")
            raise
        except Exception as e:
            logger.error(f"Failed to connect to PostgreSQL: {e}")
            raise
    
    async def execute(self, query: str, *args) -> str:
        """Execute query"""
        if not self.pool:
            await self.connect()
        
        async with self.pool.acquire() as conn:
            return await conn.execute(query, *args)
    
    async def fetch(self, query: str, *args) -> List[Dict]:
        """Fetch multiple rows"""
        if not self.pool:
            await self.connect()
        
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(query, *args)
            return [dict(row) for row in rows]
    
    async def fetchrow(self, query: str, *args) -> Optional[Dict]:
        """Fetch single row"""
        if not self.pool:
            await self.connect()
        
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(query, *args)
            return dict(row) if row else None
    
    async def close(self):
        """Close database connection"""
        if self.pool:
            await self.pool.close()
            logger.info("PostgreSQL connection closed")


class ConversationDB:
    """Database handler for conversation history"""
    
    def __init__(self, db: PostgresHandler):
        self.db = db
    
    async def init_tables(self):
        """Initialize database tables"""
        await self.db.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id SERIAL PRIMARY KEY,
                session_id VARCHAR(100),
                role VARCHAR(20),
                content TEXT,
                intent VARCHAR(50),
                entities JSONB,
                emotion VARCHAR(20),
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        await self.db.execute("""
            CREATE INDEX IF NOT EXISTS idx_session 
            ON conversations(session_id, timestamp)
        """)
        
        logger.info("Conversation tables initialized")
    
    async def save_message(
        self,
        session_id: str,
        role: str,
        content: str,
        intent: Optional[str] = None,
        entities: Optional[Dict] = None,
        emotion: Optional[str] = None
    ):
        """Save conversation message"""
        await self.db.execute("""
            INSERT INTO conversations (session_id, role, content, intent, entities, emotion)
            VALUES ($1, $2, $3, $4, $5, $6)
        """, session_id, role, content, intent, json.dumps(entities) if entities else None, emotion)
    
    async def get_conversation_history(
        self,
        session_id: str,
        limit: int = 50
    ) -> List[Dict]:
        """Get conversation history"""
        return await self.db.fetch("""
            SELECT * FROM conversations
            WHERE session_id = $1
            ORDER BY timestamp DESC
            LIMIT $2
        """, session_id, limit)


class MissionLogDB:
    """Database handler for mission logs"""
    
    def __init__(self, db: PostgresHandler):
        self.db = db
    
    async def init_tables(self):
        """Initialize mission log tables"""
        await self.db.execute("""
            CREATE TABLE IF NOT EXISTS mission_logs (
                id SERIAL PRIMARY KEY,
                mission_type VARCHAR(100),
                duration INTERVAL,
                outcome TEXT,
                lessons_learned TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        logger.info("Mission log tables initialized")
    
    async def log_mission(
        self,
        mission_type: str,
        duration: str,
        outcome: str,
        lessons_learned: str = ""
    ):
        """Log mission"""
        await self.db.execute("""
            INSERT INTO mission_logs (mission_type, duration, outcome, lessons_learned)
            VALUES ($1, $2::interval, $3, $4)
        """, mission_type, duration, outcome, lessons_learned)


class SystemMetricsDB:
    """Database handler for system metrics"""
    
    def __init__(self, db: PostgresHandler):
        self.db = db
    
    async def init_tables(self):
        """Initialize metrics tables"""
        await self.db.execute("""
            CREATE TABLE IF NOT EXISTS system_metrics (
                id SERIAL PRIMARY KEY,
                metric_type VARCHAR(50),
                value FLOAT,
                unit VARCHAR(20),
                metadata JSONB,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        await self.db.execute("""
            CREATE INDEX IF NOT EXISTS idx_metrics 
            ON system_metrics(metric_type, timestamp)
        """)
        
        logger.info("System metrics tables initialized")
    
    async def record_metric(
        self,
        metric_type: str,
        value: float,
        unit: str = "",
        metadata: Optional[Dict] = None
    ):
        """Record system metric"""
        await self.db.execute("""
            INSERT INTO system_metrics (metric_type, value, unit, metadata)
            VALUES ($1, $2, $3, $4)
        """, metric_type, value, unit, json.dumps(metadata) if metadata else None)
    
    async def get_metrics(
        self,
        metric_type: str,
        hours: int = 24
    ) -> List[Dict]:
        """Get metrics"""
        return await self.db.fetch("""
            SELECT * FROM system_metrics
            WHERE metric_type = $1
            AND timestamp > NOW() - INTERVAL '$2 hours'
            ORDER BY timestamp DESC
        """, metric_type, hours)


class RedisCache:
    """
    Redis cache handler for fast data access
    """
    
    def __init__(
        self,
        host: str = "localhost",
        port: int = 6379,
        db: int = 0
    ):
        self.host = host
        self.port = port
        self.db = db
        self.redis = None
    
    async def connect(self):
        """Connect to Redis"""
        try:
            import aioredis
            
            self.redis = await aioredis.create_redis_pool(
                f"redis://{self.host}:{self.port}/{self.db}"
            )
            
            logger.info(f"Connected to Redis: {self.host}:{self.port}")
        
        except ImportError:
            logger.error("aioredis not installed. Install with: pip install aioredis")
            raise
        except Exception as e:
            logger.error(f"Failed to connect to Redis: {e}")
            raise
    
    async def set(
        self,
        key: str,
        value: Any,
        expire: int = None
    ):
        """Set cache value"""
        if not self.redis:
            await self.connect()
        
        if isinstance(value, (dict, list)):
            value = json.dumps(value)
        
        await self.redis.set(key, value, expire=expire)
    
    async def get(self, key: str) -> Optional[Any]:
        """Get cache value"""
        if not self.redis:
            await self.connect()
        
        value = await self.redis.get(key)
        
        if value is None:
            return None
        
        value = value.decode()
        
        # Try to parse as JSON
        try:
            return json.loads(value)
        except:
            return value
    
    async def delete(self, key: str):
        """Delete cache key"""
        if not self.redis:
            await self.connect()
        
        await self.redis.delete(key)
    
    async def exists(self, key: str) -> bool:
        """Check if key exists"""
        if not self.redis:
            await self.connect()
        
        return await self.redis.exists(key)
    
    async def close(self):
        """Close Redis connection"""
        if self.redis:
            self.redis.close()
            await self.redis.wait_closed()
            logger.info("Redis connection closed")


class DatabaseManager:
    """
    Main database manager coordinating all database operations
    """
    
    def __init__(
        self,
        postgres_config: Dict,
        redis_config: Dict
    ):
        self.postgres = PostgresHandler(**postgres_config)
        self.redis = RedisCache(**redis_config)
        
        self.conversations = ConversationDB(self.postgres)
        self.mission_logs = MissionLogDB(self.postgres)
        self.system_metrics = SystemMetricsDB(self.postgres)
    
    async def initialize(self):
        """Initialize all database connections and tables"""
        await self.postgres.connect()
        await self.redis.connect()
        
        await self.conversations.init_tables()
        await self.mission_logs.init_tables()
        await self.system_metrics.init_tables()
        
        logger.info("Database manager initialized")
    
    async def close(self):
        """Close all database connections"""
        await self.postgres.close()
        await self.redis.close()


if __name__ == "__main__":
    # Test database
    async def test_database():
        db_manager = DatabaseManager(
            postgres_config={
                "host": "localhost",
                "database": "vaynsar",
                "user": "suryansh",
                "password": "password"
            },
            redis_config={
                "host": "localhost",
                "port": 6379
            }
        )
        
        await db_manager.initialize()
        
        # Test conversation storage
        await db_manager.conversations.save_message(
            session_id="test_session",
            role="user",
            content="Hello VAYNSAR",
            intent="greeting"
        )
        
        # Test cache
        await db_manager.redis.set("test_key", {"data": "test"}, expire=60)
        value = await db_manager.redis.get("test_key")
        print(f"Cached value: {value}")
        
        await db_manager.close()
    
    asyncio.run(test_database())
