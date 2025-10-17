"""
Database Manager
Handles PostgreSQL database operations and connection management
"""

import asyncio
import logging
import json
from typing import Dict, List, Optional, Any
from datetime import datetime
import asyncpg
from sqlalchemy import create_engine, text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
import redis.asyncio as redis

logger = logging.getLogger(__name__)

class DatabaseManager:
    """Manages database connections and operations"""
    
    def __init__(self, 
                 postgres_url: str = "postgresql://suryansh:secure_password@postgres:5432/vaynsar",
                 redis_url: str = "redis://redis:6379"):
        self.postgres_url = postgres_url
        self.redis_url = redis_url
        self.pool = None
        self.redis_client = None
        self.engine = None
        self.async_session = None
    
    async def initialize(self):
        """Initialize database connections"""
        try:
            # Initialize PostgreSQL connection pool
            self.pool = await asyncpg.create_pool(
                self.postgres_url,
                min_size=5,
                max_size=20,
                command_timeout=60
            )
            
            # Initialize SQLAlchemy async engine
            self.engine = create_async_engine(
                self.postgres_url.replace("postgresql://", "postgresql+asyncpg://"),
                echo=False,
                pool_size=10,
                max_overflow=20
            )
            
            # Create async session factory
            self.async_session = sessionmaker(
                self.engine,
                class_=AsyncSession,
                expire_on_commit=False
            )
            
            # Initialize Redis connection
            self.redis_client = redis.from_url(self.redis_url)
            
            # Test connections
            await self.test_connection()
            
            # Create tables if they don't exist
            await self.create_tables()
            
            logger.info("✅ Database connections initialized successfully")
        
        except Exception as e:
            logger.error(f"❌ Failed to initialize database: {e}")
            raise
    
    async def test_connection(self):
        """Test database connections"""
        try:
            # Test PostgreSQL
            async with self.pool.acquire() as conn:
                result = await conn.fetchval("SELECT 1")
                assert result == 1
            
            # Test Redis
            await self.redis_client.ping()
            
            logger.info("✅ Database connections tested successfully")
        
        except Exception as e:
            logger.error(f"❌ Database connection test failed: {e}")
            raise
    
    async def create_tables(self):
        """Create database tables if they don't exist"""
        try:
            async with self.pool.acquire() as conn:
                # Create tables
                await conn.execute("""
                    CREATE TABLE IF NOT EXISTS conversation_logs (
                        id SERIAL PRIMARY KEY,
                        message_id VARCHAR(255) UNIQUE,
                        role VARCHAR(50) NOT NULL,
                        content TEXT NOT NULL,
                        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        context JSONB,
                        metadata JSONB
                    );
                """)
                
                await conn.execute("""
                    CREATE TABLE IF NOT EXISTS action_logs (
                        id SERIAL PRIMARY KEY,
                        action_id VARCHAR(255) UNIQUE,
                        intent VARCHAR(100) NOT NULL,
                        entities JSONB,
                        params JSONB,
                        result JSONB,
                        status VARCHAR(50) NOT NULL,
                        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        execution_time FLOAT
                    );
                """)
                
                await conn.execute("""
                    CREATE TABLE IF NOT EXISTS system_versions (
                        id SERIAL PRIMARY KEY,
                        component VARCHAR(100) NOT NULL,
                        version VARCHAR(50) NOT NULL,
                        changes TEXT,
                        performance_metrics JSONB,
                        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    );
                """)
                
                await conn.execute("""
                    CREATE TABLE IF NOT EXISTS user_preferences (
                        id SERIAL PRIMARY KEY,
                        user_id VARCHAR(100) NOT NULL,
                        preference_key VARCHAR(100) NOT NULL,
                        preference_value JSONB NOT NULL,
                        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        UNIQUE(user_id, preference_key)
                    );
                """)
                
                await conn.execute("""
                    CREATE TABLE IF NOT EXISTS mission_logs (
                        id SERIAL PRIMARY KEY,
                        mission_id VARCHAR(255) UNIQUE,
                        mission_type VARCHAR(100) NOT NULL,
                        description TEXT,
                        status VARCHAR(50) NOT NULL,
                        start_time TIMESTAMP,
                        end_time TIMESTAMP,
                        duration INTERVAL,
                        outcome TEXT,
                        lessons_learned TEXT,
                        metadata JSONB
                    );
                """)
                
                await conn.execute("""
                    CREATE TABLE IF NOT EXISTS contacts (
                        id SERIAL PRIMARY KEY,
                        name VARCHAR(200) NOT NULL,
                        relationship VARCHAR(100),
                        contact_info JSONB,
                        threat_level INTEGER DEFAULT 1,
                        last_interaction TIMESTAMP,
                        notes TEXT,
                        metadata JSONB
                    );
                """)
                
                # Create indexes
                await conn.execute("""
                    CREATE INDEX IF NOT EXISTS idx_conversation_timestamp 
                    ON conversation_logs(timestamp);
                """)
                
                await conn.execute("""
                    CREATE INDEX IF NOT EXISTS idx_action_timestamp 
                    ON action_logs(timestamp);
                """)
                
                await conn.execute("""
                    CREATE INDEX IF NOT EXISTS idx_conversation_role 
                    ON conversation_logs(role);
                """)
                
                logger.info("✅ Database tables created successfully")
        
        except Exception as e:
            logger.error(f"❌ Failed to create tables: {e}")
            raise
    
    async def save_conversation_message(self, message: Dict[str, Any]) -> bool:
        """Save conversation message to database"""
        try:
            async with self.pool.acquire() as conn:
                await conn.execute("""
                    INSERT INTO conversation_logs 
                    (message_id, role, content, context, metadata)
                    VALUES ($1, $2, $3, $4, $5)
                    ON CONFLICT (message_id) DO UPDATE SET
                    content = EXCLUDED.content,
                    context = EXCLUDED.context,
                    metadata = EXCLUDED.metadata
                """, 
                message.get("message_id"),
                message.get("role"),
                message.get("content"),
                json.dumps(message.get("context", {})),
                json.dumps(message.get("metadata", {}))
                )
            
            return True
        
        except Exception as e:
            logger.error(f"Error saving conversation message: {e}")
            return False
    
    async def get_conversation_history(self, limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
        """Get conversation history from database"""
        try:
            async with self.pool.acquire() as conn:
                rows = await conn.fetch("""
                    SELECT * FROM conversation_logs 
                    ORDER BY timestamp DESC 
                    LIMIT $1 OFFSET $2
                """, limit, offset)
                
                return [dict(row) for row in rows]
        
        except Exception as e:
            logger.error(f"Error getting conversation history: {e}")
            return []
    
    async def save_action_log(self, action: Dict[str, Any]) -> bool:
        """Save action log to database"""
        try:
            async with self.pool.acquire() as conn:
                await conn.execute("""
                    INSERT INTO action_logs 
                    (action_id, intent, entities, params, result, status, execution_time)
                    VALUES ($1, $2, $3, $4, $5, $6, $7)
                    ON CONFLICT (action_id) DO UPDATE SET
                    result = EXCLUDED.result,
                    status = EXCLUDED.status,
                    execution_time = EXCLUDED.execution_time
                """,
                action.get("action_id"),
                action.get("intent"),
                json.dumps(action.get("entities", {})),
                json.dumps(action.get("params", {})),
                json.dumps(action.get("result", {})),
                action.get("status"),
                action.get("execution_time")
                )
            
            return True
        
        except Exception as e:
            logger.error(f"Error saving action log: {e}")
            return False
    
    async def get_action_logs(self, limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
        """Get action logs from database"""
        try:
            async with self.pool.acquire() as conn:
                rows = await conn.fetch("""
                    SELECT * FROM action_logs 
                    ORDER BY timestamp DESC 
                    LIMIT $1 OFFSET $2
                """, limit, offset)
                
                return [dict(row) for row in rows]
        
        except Exception as e:
            logger.error(f"Error getting action logs: {e}")
            return []
    
    async def save_user_preference(self, user_id: str, key: str, value: Any) -> bool:
        """Save user preference to database"""
        try:
            async with self.pool.acquire() as conn:
                await conn.execute("""
                    INSERT INTO user_preferences (user_id, preference_key, preference_value)
                    VALUES ($1, $2, $3)
                    ON CONFLICT (user_id, preference_key) DO UPDATE SET
                    preference_value = EXCLUDED.preference_value,
                    timestamp = CURRENT_TIMESTAMP
                """, user_id, key, json.dumps(value))
            
            return True
        
        except Exception as e:
            logger.error(f"Error saving user preference: {e}")
            return False
    
    async def get_user_preference(self, user_id: str, key: str, default: Any = None) -> Any:
        """Get user preference from database"""
        try:
            async with self.pool.acquire() as conn:
                result = await conn.fetchval("""
                    SELECT preference_value FROM user_preferences 
                    WHERE user_id = $1 AND preference_key = $2
                """, user_id, key)
                
                if result:
                    return json.loads(result)
                return default
        
        except Exception as e:
            logger.error(f"Error getting user preference: {e}")
            return default
    
    async def cache_set(self, key: str, value: Any, expire: int = 3600) -> bool:
        """Set value in Redis cache"""
        try:
            await self.redis_client.set(key, json.dumps(value), ex=expire)
            return True
        except Exception as e:
            logger.error(f"Error setting cache: {e}")
            return False
    
    async def cache_get(self, key: str) -> Optional[Any]:
        """Get value from Redis cache"""
        try:
            result = await self.redis_client.get(key)
            if result:
                return json.loads(result)
            return None
        except Exception as e:
            logger.error(f"Error getting cache: {e}")
            return None
    
    async def cache_delete(self, key: str) -> bool:
        """Delete value from Redis cache"""
        try:
            await self.redis_client.delete(key)
            return True
        except Exception as e:
            logger.error(f"Error deleting cache: {e}")
            return False
    
    async def save_system_state(self, state: Dict[str, Any]) -> bool:
        """Save system state to database"""
        try:
            async with self.pool.acquire() as conn:
                await conn.execute("""
                    INSERT INTO system_versions 
                    (component, version, changes, performance_metrics)
                    VALUES ($1, $2, $3, $4)
                """,
                "vaynsar_core",
                "1.0.0",
                "System state saved",
                json.dumps(state)
                )
            
            return True
        
        except Exception as e:
            logger.error(f"Error saving system state: {e}")
            return False
    
    async def get_system_metrics(self, hours: int = 24) -> Dict[str, Any]:
        """Get system performance metrics"""
        try:
            async with self.pool.acquire() as conn:
                # Get conversation count
                conv_count = await conn.fetchval("""
                    SELECT COUNT(*) FROM conversation_logs 
                    WHERE timestamp > NOW() - INTERVAL '%s hours'
                """, hours)
                
                # Get action count
                action_count = await conn.fetchval("""
                    SELECT COUNT(*) FROM action_logs 
                    WHERE timestamp > NOW() - INTERVAL '%s hours'
                """, hours)
                
                # Get average execution time
                avg_execution = await conn.fetchval("""
                    SELECT AVG(execution_time) FROM action_logs 
                    WHERE timestamp > NOW() - INTERVAL '%s hours'
                    AND execution_time IS NOT NULL
                """, hours)
                
                return {
                    "conversation_count": conv_count or 0,
                    "action_count": action_count or 0,
                    "average_execution_time": float(avg_execution) if avg_execution else 0.0,
                    "time_period_hours": hours
                }
        
        except Exception as e:
            logger.error(f"Error getting system metrics: {e}")
            return {}
    
    async def cleanup_old_data(self, days: int = 30) -> bool:
        """Clean up old data from database"""
        try:
            async with self.pool.acquire() as conn:
                # Clean up old conversation logs
                await conn.execute("""
                    DELETE FROM conversation_logs 
                    WHERE timestamp < NOW() - INTERVAL '%s days'
                """, days)
                
                # Clean up old action logs
                await conn.execute("""
                    DELETE FROM action_logs 
                    WHERE timestamp < NOW() - INTERVAL '%s days'
                """, days)
                
                logger.info(f"Cleaned up data older than {days} days")
                return True
        
        except Exception as e:
            logger.error(f"Error cleaning up old data: {e}")
            return False
    
    async def close(self):
        """Close database connections"""
        try:
            if self.pool:
                await self.pool.close()
            
            if self.redis_client:
                await self.redis_client.close()
            
            if self.engine:
                await self.engine.dispose()
            
            logger.info("✅ Database connections closed")
        
        except Exception as e:
            logger.error(f"Error closing database connections: {e}")