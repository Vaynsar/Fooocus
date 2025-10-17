"""
WebSocket Manager
Handles WebSocket connections and real-time communication
"""

import asyncio
import logging
import json
from typing import Dict, List, Set, Any
from fastapi import WebSocket
from datetime import datetime
import uuid

logger = logging.getLogger(__name__)

class WebSocketManager:
    """Manages WebSocket connections and real-time communication"""
    
    def __init__(self):
        self.active_connections: Set[WebSocket] = set()
        self.connection_metadata: Dict[WebSocket, Dict[str, Any]] = {}
        self.message_queue: asyncio.Queue = asyncio.Queue()
        self.broadcast_task = None
        self.is_running = False
    
    async def connect(self, websocket: WebSocket):
        """Accept a new WebSocket connection"""
        await websocket.accept()
        self.active_connections.add(websocket)
        
        # Store connection metadata
        connection_id = str(uuid.uuid4())
        self.connection_metadata[websocket] = {
            "id": connection_id,
            "connected_at": datetime.now(),
            "last_activity": datetime.now(),
            "message_count": 0
        }
        
        # Start broadcast task if not running
        if not self.is_running:
            self.is_running = True
            self.broadcast_task = asyncio.create_task(self._broadcast_loop())
        
        logger.info(f"WebSocket connected: {connection_id}")
        
        # Send welcome message
        await self.send_to_connection(websocket, {
            "type": "connection_established",
            "message": "Connected to VAYNSAR",
            "connection_id": connection_id,
            "timestamp": datetime.now().isoformat()
        })
    
    def disconnect(self, websocket: WebSocket):
        """Remove a WebSocket connection"""
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
            
            if websocket in self.connection_metadata:
                connection_id = self.connection_metadata[websocket]["id"]
                logger.info(f"WebSocket disconnected: {connection_id}")
                del self.connection_metadata[websocket]
            
            # Stop broadcast task if no connections
            if not self.active_connections and self.broadcast_task:
                self.is_running = False
                self.broadcast_task.cancel()
    
    async def send_to_connection(self, websocket: WebSocket, message: Dict[str, Any]):
        """Send message to specific connection"""
        try:
            if websocket in self.active_connections:
                await websocket.send_json(message)
                
                # Update connection metadata
                if websocket in self.connection_metadata:
                    self.connection_metadata[websocket]["last_activity"] = datetime.now()
                    self.connection_metadata[websocket]["message_count"] += 1
                
                logger.debug(f"Message sent to connection: {message.get('type', 'unknown')}")
        
        except Exception as e:
            logger.error(f"Error sending message to connection: {e}")
            self.disconnect(websocket)
    
    async def broadcast(self, message: Dict[str, Any]):
        """Broadcast message to all connected clients"""
        try:
            # Add to message queue for processing
            await self.message_queue.put({
                "type": "broadcast",
                "message": message,
                "timestamp": datetime.now()
            })
        
        except Exception as e:
            logger.error(f"Error queuing broadcast message: {e}")
    
    async def send_to_all(self, message: Dict[str, Any]):
        """Send message to all active connections"""
        if not self.active_connections:
            return
        
        # Create a copy of connections to avoid modification during iteration
        connections = list(self.active_connections)
        
        for websocket in connections:
            try:
                await self.send_to_connection(websocket, message)
            except Exception as e:
                logger.error(f"Error broadcasting to connection: {e}")
                self.disconnect(websocket)
    
    async def _broadcast_loop(self):
        """Background task to process broadcast messages"""
        while self.is_running:
            try:
                # Wait for messages in queue
                message_data = await asyncio.wait_for(self.message_queue.get(), timeout=1.0)
                
                if message_data["type"] == "broadcast":
                    await self.send_to_all(message_data["message"])
                
                # Mark task as done
                self.message_queue.task_done()
            
            except asyncio.TimeoutError:
                # No messages in queue, continue
                continue
            except Exception as e:
                logger.error(f"Error in broadcast loop: {e}")
                await asyncio.sleep(1)
    
    async def send_system_status(self, status: Dict[str, Any]):
        """Send system status update to all connections"""
        message = {
            "type": "system_status",
            "data": status,
            "timestamp": datetime.now().isoformat()
        }
        await self.broadcast(message)
    
    async def send_voice_response(self, text: str, audio: str = None, intent: str = None):
        """Send voice response to all connections"""
        message = {
            "type": "voice_response",
            "text": text,
            "audio": audio,
            "intent": intent,
            "timestamp": datetime.now().isoformat()
        }
        await self.broadcast(message)
    
    async def send_ui_update(self, component: str, data: Dict[str, Any]):
        """Send UI update to all connections"""
        message = {
            "type": "ui_update",
            "component": component,
            "data": data,
            "timestamp": datetime.now().isoformat()
        }
        await self.broadcast(message)
    
    async def send_notification(self, title: str, message: str, level: str = "info"):
        """Send notification to all connections"""
        notification = {
            "type": "notification",
            "title": title,
            "message": message,
            "level": level,  # info, warning, error, success
            "timestamp": datetime.now().isoformat()
        }
        await self.broadcast(notification)
    
    async def send_alert(self, alert_type: str, message: str, data: Dict[str, Any] = None):
        """Send alert to all connections"""
        alert = {
            "type": "alert",
            "alert_type": alert_type,  # security, system, emergency
            "message": message,
            "data": data or {},
            "timestamp": datetime.now().isoformat()
        }
        await self.broadcast(alert)
    
    def get_connection_count(self) -> int:
        """Get number of active connections"""
        return len(self.active_connections)
    
    def get_connection_info(self) -> List[Dict[str, Any]]:
        """Get information about all connections"""
        connections = []
        for websocket, metadata in self.connection_metadata.items():
            connections.append({
                "id": metadata["id"],
                "connected_at": metadata["connected_at"].isoformat(),
                "last_activity": metadata["last_activity"].isoformat(),
                "message_count": metadata["message_count"],
                "is_active": websocket in self.active_connections
            })
        return connections
    
    async def ping_all_connections(self):
        """Send ping to all connections to check if they're alive"""
        ping_message = {
            "type": "ping",
            "timestamp": datetime.now().isoformat()
        }
        
        dead_connections = []
        for websocket in self.active_connections:
            try:
                await self.send_to_connection(websocket, ping_message)
            except Exception:
                dead_connections.append(websocket)
        
        # Remove dead connections
        for websocket in dead_connections:
            self.disconnect(websocket)
        
        if dead_connections:
            logger.info(f"Removed {len(dead_connections)} dead connections")
    
    async def disconnect_all(self):
        """Disconnect all active connections"""
        logger.info("Disconnecting all WebSocket connections...")
        
        # Stop broadcast task
        self.is_running = False
        if self.broadcast_task:
            self.broadcast_task.cancel()
        
        # Close all connections
        for websocket in list(self.active_connections):
            try:
                await websocket.close()
            except Exception as e:
                logger.error(f"Error closing connection: {e}")
        
        self.active_connections.clear()
        self.connection_metadata.clear()
        
        logger.info("All WebSocket connections closed")
    
    async def get_connection_stats(self) -> Dict[str, Any]:
        """Get connection statistics"""
        total_connections = len(self.active_connections)
        total_messages = sum(
            metadata["message_count"] 
            for metadata in self.connection_metadata.values()
        )
        
        return {
            "active_connections": total_connections,
            "total_messages_sent": total_messages,
            "queue_size": self.message_queue.qsize(),
            "is_broadcast_running": self.is_running,
            "connections": self.get_connection_info()
        }