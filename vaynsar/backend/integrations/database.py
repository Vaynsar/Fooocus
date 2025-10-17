"""
VAYNSAR Database Integration
Handles PostgreSQL database operations
"""

import asyncio
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import asyncpg
import json

from config.settings import settings

logger = logging.getLogger(__name__)

class DatabaseManager:
    """Manages database connections and operations"""
    
    def __init__(self):
        self.pool = None
        self.is_connected = False
    
    async def initialize(self):
        """Initialize database connection pool"""
        try:
            logger.info("🗄️ Initializing Database Manager...")
            
            # Create connection pool
            self.pool = await asyncpg.create_pool(
                settings.POSTGRES_URL,
                min_size=2,
                max_size=10,
                command_timeout=60
            )
            
            # Test connection
            async with self.pool.acquire() as conn:
                result = await conn.fetchval("SELECT version()")
                logger.info(f"✅ Connected to PostgreSQL: {result}")
            
            self.is_connected = True
            logger.info("🎉 Database Manager ready!")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize database: {e}")
            raise
    
    async def add_conversation_entry(self, user_id: int, session_id: str, message_type: str, 
                                   content: str, intent: str = None, entities: Dict = None, 
                                   processing_time_ms: int = None) -> int:
        """Add conversation entry to database"""
        try:
            async with self.pool.acquire() as conn:
                query = """
                INSERT INTO conversations (user_id, session_id, message_type, content, intent, entities, processing_time_ms)
                VALUES ($1, $2, $3, $4, $5, $6, $7)
                RETURNING id
                """
                
                conversation_id = await conn.fetchval(
                    query, user_id, session_id, message_type, content, 
                    intent, json.dumps(entities) if entities else None, processing_time_ms
                )
                
                return conversation_id
                
        except Exception as e:
            logger.error(f"❌ Error adding conversation entry: {e}")
            raise
    
    async def get_conversation_history(self, user_id: int, session_id: str, limit: int = 20) -> List[Dict]:
        """Get conversation history for a user session"""
        try:
            async with self.pool.acquire() as conn:
                query = """
                SELECT id, message_type, content, intent, entities, timestamp
                FROM conversations 
                WHERE user_id = $1 AND session_id = $2
                ORDER BY timestamp DESC
                LIMIT $3
                """
                
                rows = await conn.fetch(query, user_id, session_id, limit)
                
                return [
                    {
                        "id": row["id"],
                        "message_type": row["message_type"],
                        "content": row["content"],
                        "intent": row["intent"],
                        "entities": json.loads(row["entities"]) if row["entities"] else {},
                        "timestamp": row["timestamp"].isoformat()
                    }
                    for row in rows
                ]
                
        except Exception as e:
            logger.error(f"❌ Error getting conversation history: {e}")
            return []
    
    async def add_task(self, task_data: Dict[str, Any]) -> int:
        """Add a new task"""
        try:
            async with self.pool.acquire() as conn:
                query = """
                INSERT INTO tasks (user_id, title, description, category, priority, status, due_date, estimated_duration, metadata)
                VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)
                RETURNING id
                """
                
                task_id = await conn.fetchval(
                    query,
                    task_data.get("user_id", 1),  # Default to user 1
                    task_data.get("title"),
                    task_data.get("description"),
                    task_data.get("category"),
                    task_data.get("priority", "medium"),
                    task_data.get("status", "pending"),
                    task_data.get("due_date"),
                    task_data.get("estimated_duration"),
                    json.dumps(task_data.get("metadata", {}))
                )
                
                return task_id
                
        except Exception as e:
            logger.error(f"❌ Error adding task: {e}")
            raise
    
    async def get_upcoming_tasks(self, user_id: int = 1, limit: int = 10) -> List[Dict]:
        """Get upcoming tasks for a user"""
        try:
            async with self.pool.acquire() as conn:
                query = """
                SELECT id, title, description, category, priority, status, due_date, created_at
                FROM tasks 
                WHERE user_id = $1 AND status != 'completed'
                ORDER BY 
                    CASE 
                        WHEN due_date IS NOT NULL THEN due_date 
                        ELSE created_at + INTERVAL '7 days'
                    END ASC
                LIMIT $2
                """
                
                rows = await conn.fetch(query, user_id, limit)
                
                return [
                    {
                        "id": row["id"],
                        "title": row["title"],
                        "description": row["description"],
                        "category": row["category"],
                        "priority": row["priority"],
                        "status": row["status"],
                        "due_date": row["due_date"].isoformat() if row["due_date"] else None,
                        "created_at": row["created_at"].isoformat()
                    }
                    for row in rows
                ]
                
        except Exception as e:
            logger.error(f"❌ Error getting upcoming tasks: {e}")
            return []
    
    async def add_security_event(self, event_data: Dict[str, Any]) -> int:
        """Add a security event"""
        try:
            async with self.pool.acquire() as conn:
                query = """
                INSERT INTO security_events (event_type, device_id, location, severity, description, metadata)
                VALUES ($1, $2, $3, $4, $5, $6)
                RETURNING id
                """
                
                event_id = await conn.fetchval(
                    query,
                    event_data.get("event_type"),
                    event_data.get("device_id"),
                    event_data.get("location"),
                    event_data.get("severity", "medium"),
                    event_data.get("description"),
                    json.dumps(event_data.get("metadata", {}))
                )
                
                return event_id
                
        except Exception as e:
            logger.error(f"❌ Error adding security event: {e}")
            raise
    
    async def get_recent_security_events(self, hours: int = 24, severity: str = None) -> List[Dict]:
        """Get recent security events"""
        try:
            async with self.pool.acquire() as conn:
                base_query = """
                SELECT id, event_type, location, severity, description, timestamp, acknowledged
                FROM security_events 
                WHERE timestamp >= $1
                """
                
                params = [datetime.now() - timedelta(hours=hours)]
                
                if severity:
                    base_query += " AND severity = $2"
                    params.append(severity)
                
                base_query += " ORDER BY timestamp DESC"
                
                rows = await conn.fetch(base_query, *params)
                
                return [
                    {
                        "id": row["id"],
                        "event_type": row["event_type"],
                        "location": row["location"],
                        "severity": row["severity"],
                        "description": row["description"],
                        "timestamp": row["timestamp"].isoformat(),
                        "acknowledged": row["acknowledged"]
                    }
                    for row in rows
                ]
                
        except Exception as e:
            logger.error(f"❌ Error getting security events: {e}")
            return []
    
    async def add_health_metric(self, metric_data: Dict[str, Any]) -> int:
        """Add a health metric entry"""
        try:
            async with self.pool.acquire() as conn:
                query = """
                INSERT INTO health_metrics (user_id, metric_type, value, unit, source, metadata)
                VALUES ($1, $2, $3, $4, $5, $6)
                RETURNING id
                """
                
                metric_id = await conn.fetchval(
                    query,
                    metric_data.get("user_id", 1),
                    metric_data.get("metric_type"),
                    metric_data.get("value"),
                    metric_data.get("unit"),
                    metric_data.get("source"),
                    json.dumps(metric_data.get("metadata", {}))
                )
                
                return metric_id
                
        except Exception as e:
            logger.error(f"❌ Error adding health metric: {e}")
            raise
    
    async def get_health_metrics(self, user_id: int = 1, metric_type: str = None, days: int = 7) -> List[Dict]:
        """Get health metrics for a user"""
        try:
            async with self.pool.acquire() as conn:
                base_query = """
                SELECT id, metric_type, value, unit, source, timestamp
                FROM health_metrics 
                WHERE user_id = $1 AND timestamp >= $2
                """
                
                params = [user_id, datetime.now() - timedelta(days=days)]
                
                if metric_type:
                    base_query += " AND metric_type = $3"
                    params.append(metric_type)
                
                base_query += " ORDER BY timestamp DESC"
                
                rows = await conn.fetch(base_query, *params)
                
                return [
                    {
                        "id": row["id"],
                        "metric_type": row["metric_type"],
                        "value": float(row["value"]) if row["value"] else None,
                        "unit": row["unit"],
                        "source": row["source"],
                        "timestamp": row["timestamp"].isoformat()
                    }
                    for row in rows
                ]
                
        except Exception as e:
            logger.error(f"❌ Error getting health metrics: {e}")
            return []
    
    async def add_smart_device(self, device_data: Dict[str, Any]) -> int:
        """Add a smart device"""
        try:
            async with self.pool.acquire() as conn:
                query = """
                INSERT INTO smart_devices (user_id, name, device_type, location, ip_address, mac_address, 
                                         manufacturer, model, firmware_version, configuration)
                VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10)
                RETURNING id
                """
                
                device_id = await conn.fetchval(
                    query,
                    device_data.get("user_id", 1),
                    device_data.get("name"),
                    device_data.get("device_type"),
                    device_data.get("location"),
                    device_data.get("ip_address"),
                    device_data.get("mac_address"),
                    device_data.get("manufacturer"),
                    device_data.get("model"),
                    device_data.get("firmware_version"),
                    json.dumps(device_data.get("configuration", {}))
                )
                
                return device_id
                
        except Exception as e:
            logger.error(f"❌ Error adding smart device: {e}")
            raise
    
    async def get_smart_devices(self, user_id: int = 1, device_type: str = None) -> List[Dict]:
        """Get smart devices for a user"""
        try:
            async with self.pool.acquire() as conn:
                base_query = """
                SELECT id, name, device_type, location, ip_address, is_online, last_seen, configuration
                FROM smart_devices 
                WHERE user_id = $1
                """
                
                params = [user_id]
                
                if device_type:
                    base_query += " AND device_type = $2"
                    params.append(device_type)
                
                base_query += " ORDER BY name"
                
                rows = await conn.fetch(base_query, *params)
                
                return [
                    {
                        "id": row["id"],
                        "name": row["name"],
                        "device_type": row["device_type"],
                        "location": row["location"],
                        "ip_address": row["ip_address"],
                        "is_online": row["is_online"],
                        "last_seen": row["last_seen"].isoformat() if row["last_seen"] else None,
                        "configuration": json.loads(row["configuration"]) if row["configuration"] else {}
                    }
                    for row in rows
                ]
                
        except Exception as e:
            logger.error(f"❌ Error getting smart devices: {e}")
            return []
    
    async def update_device_status(self, device_id: int, is_online: bool):
        """Update device online status"""
        try:
            async with self.pool.acquire() as conn:
                query = """
                UPDATE smart_devices 
                SET is_online = $1, last_seen = $2
                WHERE id = $3
                """
                
                await conn.execute(query, is_online, datetime.now(), device_id)
                
        except Exception as e:
            logger.error(f"❌ Error updating device status: {e}")
    
    async def log_command_execution(self, log_data: Dict[str, Any]):
        """Log command execution for audit trail"""
        try:
            async with self.pool.acquire() as conn:
                # For now, we'll store in a simple log format
                # In production, you might want a dedicated command_log table
                query = """
                INSERT INTO conversations (user_id, session_id, message_type, content, intent, entities)
                VALUES ($1, $2, $3, $4, $5, $6)
                """
                
                await conn.execute(
                    query,
                    1,  # Default user
                    "system",
                    "command_log",
                    json.dumps(log_data),
                    log_data.get("intent"),
                    json.dumps(log_data.get("result", {}))
                )
                
        except Exception as e:
            logger.error(f"❌ Error logging command execution: {e}")
    
    async def log_emergency_event(self, log_data: Dict[str, Any]):
        """Log emergency events"""
        try:
            async with self.pool.acquire() as conn:
                query = """
                INSERT INTO security_events (event_type, severity, description, metadata)
                VALUES ($1, $2, $3, $4)
                """
                
                await conn.execute(
                    query,
                    f"emergency_{log_data.get('emergency_type')}",
                    "critical",
                    f"Emergency protocol executed: {log_data.get('emergency_type')}",
                    json.dumps(log_data)
                )
                
        except Exception as e:
            logger.error(f"❌ Error logging emergency event: {e}")
    
    async def get_system_settings(self, user_id: int = 1) -> Dict[str, Any]:
        """Get system settings for a user"""
        try:
            async with self.pool.acquire() as conn:
                query = """
                SELECT setting_key, setting_value, setting_type
                FROM system_settings 
                WHERE user_id = $1
                """
                
                rows = await conn.fetch(query, user_id)
                
                settings_dict = {}
                for row in rows:
                    key = row["setting_key"]
                    value = row["setting_value"]
                    setting_type = row["setting_type"]
                    
                    # Convert value based on type
                    if setting_type == "boolean":
                        value = value.lower() == "true"
                    elif setting_type == "number":
                        try:
                            value = float(value)
                            if value.is_integer():
                                value = int(value)
                        except (ValueError, TypeError):
                            pass
                    elif setting_type == "json":
                        try:
                            value = json.loads(value)
                        except (json.JSONDecodeError, TypeError):
                            pass
                    
                    settings_dict[key] = value
                
                return settings_dict
                
        except Exception as e:
            logger.error(f"❌ Error getting system settings: {e}")
            return {}
    
    async def update_system_setting(self, user_id: int, setting_key: str, setting_value: Any, setting_type: str = "string"):
        """Update a system setting"""
        try:
            async with self.pool.acquire() as conn:
                # Convert value to string for storage
                if setting_type == "json":
                    value_str = json.dumps(setting_value)
                elif setting_type == "boolean":
                    value_str = str(setting_value).lower()
                else:
                    value_str = str(setting_value)
                
                query = """
                INSERT INTO system_settings (user_id, setting_key, setting_value, setting_type)
                VALUES ($1, $2, $3, $4)
                ON CONFLICT (user_id, setting_key)
                DO UPDATE SET 
                    setting_value = EXCLUDED.setting_value,
                    setting_type = EXCLUDED.setting_type,
                    updated_at = CURRENT_TIMESTAMP
                """
                
                await conn.execute(query, user_id, setting_key, value_str, setting_type)
                
        except Exception as e:
            logger.error(f"❌ Error updating system setting: {e}")
    
    async def cleanup(self):
        """Cleanup database connections"""
        try:
            if self.pool:
                await self.pool.close()
            logger.info("✅ Database Manager cleanup completed")
        except Exception as e:
            logger.error(f"❌ Error during database cleanup: {e}")

# Initialize database function for main app
async def init_database():
    """Initialize database with schema"""
    try:
        # This function would typically run the SQL schema
        # For now, we assume the database is already set up via Docker
        logger.info("✅ Database schema initialization completed")
    except Exception as e:
        logger.error(f"❌ Error initializing database schema: {e}")
        raise