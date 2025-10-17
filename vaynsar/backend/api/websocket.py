"""
VAYNSAR WebSocket Manager
Handles real-time WebSocket connections for live communication
"""

import asyncio
import logging
import json
from typing import Dict, List, Any
from fastapi import WebSocket, WebSocketDisconnect
from datetime import datetime

logger = logging.getLogger(__name__)

class WebSocketManager:
    """Manages WebSocket connections and real-time communication"""
    
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.connection_info: Dict[WebSocket, Dict[str, Any]] = {}
    
    async def connect(self, websocket: WebSocket):
        """Accept and manage new WebSocket connection"""
        try:
            await websocket.accept()
            self.active_connections.append(websocket)
            
            # Store connection info
            self.connection_info[websocket] = {
                "connected_at": datetime.now(),
                "user_id": "suryansh",  # Default user
                "session_id": "default"
            }
            
            logger.info(f"🔌 WebSocket connected. Total connections: {len(self.active_connections)}")
            
            # Send welcome message
            await self.send_personal_message({
                "type": "connection_established",
                "message": "Connected to VAYNSAR AI Assistant",
                "timestamp": datetime.now().isoformat()
            }, websocket)
            
        except Exception as e:
            logger.error(f"❌ Error connecting WebSocket: {e}")
    
    def disconnect(self, websocket: WebSocket):
        """Remove WebSocket connection"""
        try:
            if websocket in self.active_connections:
                self.active_connections.remove(websocket)
            
            if websocket in self.connection_info:
                del self.connection_info[websocket]
            
            logger.info(f"🔌 WebSocket disconnected. Total connections: {len(self.active_connections)}")
            
        except Exception as e:
            logger.error(f"❌ Error disconnecting WebSocket: {e}")
    
    async def send_personal_message(self, message: Dict[str, Any], websocket: WebSocket):
        """Send message to specific WebSocket connection"""
        try:
            if websocket in self.active_connections:
                # Ensure message has timestamp
                if "timestamp" not in message:
                    message["timestamp"] = datetime.now().isoformat()
                
                await websocket.send_text(json.dumps(message))
            else:
                logger.warning("⚠️ Attempted to send message to inactive WebSocket")
                
        except WebSocketDisconnect:
            logger.info("🔌 WebSocket disconnected during message send")
            self.disconnect(websocket)
        except Exception as e:
            logger.error(f"❌ Error sending personal message: {e}")
            self.disconnect(websocket)
    
    async def broadcast(self, message: Dict[str, Any]):
        """Broadcast message to all connected WebSocket clients"""
        try:
            if not self.active_connections:
                return
            
            # Ensure message has timestamp
            if "timestamp" not in message:
                message["timestamp"] = datetime.now().isoformat()
            
            message_text = json.dumps(message)
            
            # Send to all connections
            disconnected_connections = []
            
            for websocket in self.active_connections:
                try:
                    await websocket.send_text(message_text)
                except WebSocketDisconnect:
                    disconnected_connections.append(websocket)
                except Exception as e:
                    logger.error(f"❌ Error broadcasting to WebSocket: {e}")
                    disconnected_connections.append(websocket)
            
            # Clean up disconnected connections
            for websocket in disconnected_connections:
                self.disconnect(websocket)
            
            if disconnected_connections:
                logger.info(f"🔌 Cleaned up {len(disconnected_connections)} disconnected WebSockets")
                
        except Exception as e:
            logger.error(f"❌ Error broadcasting message: {e}")
    
    async def send_voice_response(self, response_data: Dict[str, Any]):
        """Send voice interaction response to all clients"""
        try:
            message = {
                "type": "voice_response",
                "data": response_data,
                "timestamp": datetime.now().isoformat()
            }
            
            await self.broadcast(message)
            
        except Exception as e:
            logger.error(f"❌ Error sending voice response: {e}")
    
    async def send_system_alert(self, alert_type: str, message: str, severity: str = "info"):
        """Send system alert to all clients"""
        try:
            alert_message = {
                "type": "system_alert",
                "alert_type": alert_type,
                "message": message,
                "severity": severity,
                "timestamp": datetime.now().isoformat()
            }
            
            await self.broadcast(alert_message)
            
            logger.info(f"📢 System alert sent: {alert_type} - {message}")
            
        except Exception as e:
            logger.error(f"❌ Error sending system alert: {e}")
    
    async def send_security_event(self, event_data: Dict[str, Any]):
        """Send security event notification"""
        try:
            message = {
                "type": "security_event",
                "event": event_data,
                "timestamp": datetime.now().isoformat()
            }
            
            await self.broadcast(message)
            
        except Exception as e:
            logger.error(f"❌ Error sending security event: {e}")
    
    async def send_device_status_update(self, device_id: str, status: Dict[str, Any]):
        """Send device status update"""
        try:
            message = {
                "type": "device_status_update",
                "device_id": device_id,
                "status": status,
                "timestamp": datetime.now().isoformat()
            }
            
            await self.broadcast(message)
            
        except Exception as e:
            logger.error(f"❌ Error sending device status update: {e}")
    
    async def send_health_metric_update(self, metric_data: Dict[str, Any]):
        """Send health metric update"""
        try:
            message = {
                "type": "health_metric_update",
                "metric": metric_data,
                "timestamp": datetime.now().isoformat()
            }
            
            await self.broadcast(message)
            
        except Exception as e:
            logger.error(f"❌ Error sending health metric update: {e}")
    
    async def send_workshop_update(self, update_data: Dict[str, Any]):
        """Send workshop status update"""
        try:
            message = {
                "type": "workshop_update",
                "update": update_data,
                "timestamp": datetime.now().isoformat()
            }
            
            await self.broadcast(message)
            
        except Exception as e:
            logger.error(f"❌ Error sending workshop update: {e}")
    
    async def send_conversation_update(self, conversation_data: Dict[str, Any]):
        """Send conversation update to clients"""
        try:
            message = {
                "type": "conversation_update",
                "conversation": conversation_data,
                "timestamp": datetime.now().isoformat()
            }
            
            await self.broadcast(message)
            
        except Exception as e:
            logger.error(f"❌ Error sending conversation update: {e}")
    
    async def handle_client_message(self, websocket: WebSocket, message_data: Dict[str, Any]):
        """Handle incoming message from WebSocket client"""
        try:
            message_type = message_data.get("type", "unknown")
            
            logger.info(f"📨 Received WebSocket message: {message_type}")
            
            if message_type == "ping":
                # Respond to ping with pong
                await self.send_personal_message({
                    "type": "pong",
                    "timestamp": datetime.now().isoformat()
                }, websocket)
            
            elif message_type == "subscribe":
                # Handle subscription to specific events
                subscription_type = message_data.get("subscription_type")
                await self.send_personal_message({
                    "type": "subscription_confirmed",
                    "subscription_type": subscription_type,
                    "message": f"Subscribed to {subscription_type} updates"
                }, websocket)
            
            elif message_type == "unsubscribe":
                # Handle unsubscription
                subscription_type = message_data.get("subscription_type")
                await self.send_personal_message({
                    "type": "unsubscription_confirmed",
                    "subscription_type": subscription_type,
                    "message": f"Unsubscribed from {subscription_type} updates"
                }, websocket)
            
            elif message_type == "get_status":
                # Send current system status
                await self.send_personal_message({
                    "type": "system_status",
                    "status": await self.get_system_status(),
                    "connections": len(self.active_connections)
                }, websocket)
            
            else:
                logger.warning(f"⚠️ Unknown WebSocket message type: {message_type}")
                await self.send_personal_message({
                    "type": "error",
                    "message": f"Unknown message type: {message_type}"
                }, websocket)
                
        except Exception as e:
            logger.error(f"❌ Error handling client message: {e}")
            await self.send_personal_message({
                "type": "error",
                "message": "Error processing message"
            }, websocket)
    
    async def get_system_status(self) -> Dict[str, Any]:
        """Get current system status for WebSocket clients"""
        try:
            return {
                "status": "operational",
                "active_connections": len(self.active_connections),
                "uptime": "running",
                "modules": {
                    "websocket_manager": "online",
                    "api_server": "online"
                }
            }
        except Exception as e:
            logger.error(f"❌ Error getting system status: {e}")
            return {"status": "error", "error": str(e)}
    
    def get_connection_count(self) -> int:
        """Get number of active connections"""
        return len(self.active_connections)
    
    def get_connection_info(self) -> List[Dict[str, Any]]:
        """Get information about all connections"""
        try:
            connections = []
            for websocket, info in self.connection_info.items():
                connections.append({
                    "connected_at": info["connected_at"].isoformat(),
                    "user_id": info["user_id"],
                    "session_id": info["session_id"],
                    "is_active": websocket in self.active_connections
                })
            return connections
        except Exception as e:
            logger.error(f"❌ Error getting connection info: {e}")
            return []
    
    async def cleanup(self):
        """Cleanup all WebSocket connections"""
        try:
            # Send shutdown notice to all clients
            await self.broadcast({
                "type": "system_shutdown",
                "message": "VAYNSAR is shutting down",
                "timestamp": datetime.now().isoformat()
            })
            
            # Close all connections
            for websocket in self.active_connections.copy():
                try:
                    await websocket.close()
                except Exception as e:
                    logger.error(f"❌ Error closing WebSocket: {e}")
            
            self.active_connections.clear()
            self.connection_info.clear()
            
            logger.info("✅ WebSocket Manager cleanup completed")
            
        except Exception as e:
            logger.error(f"❌ Error during WebSocket cleanup: {e}")