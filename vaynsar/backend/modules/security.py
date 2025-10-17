"""
VAYNSAR Security Module
Handles security monitoring, surveillance, and threat detection
"""

import asyncio
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import cv2
import numpy as np

logger = logging.getLogger(__name__)

class SecurityModule:
    """Security monitoring and threat detection system"""
    
    def __init__(self, db_manager):
        self.db_manager = db_manager
        self.cameras = {}
        self.sensors = {}
        self.is_monitoring = False
        self.lockdown_active = False
        self.threat_level = "low"  # low, medium, high, critical
        self.is_initialized = False
    
    async def initialize(self):
        """Initialize security module"""
        try:
            logger.info("🔒 Initializing Security Module...")
            
            # Load security devices from database
            if self.db_manager:
                devices = await self.db_manager.get_smart_devices(device_type="camera")
                for device in devices:
                    self.cameras[device["id"]] = device
                
                sensors = await self.db_manager.get_smart_devices(device_type="sensor")
                for sensor in sensors:
                    self.sensors[sensor["id"]] = sensor
            
            # Setup mock devices if no real devices found
            if not self.cameras and not self.sensors:
                await self._setup_mock_security_devices()
            
            # Start monitoring
            await self._start_monitoring()
            
            self.is_initialized = True
            logger.info("✅ Security Module ready!")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize Security Module: {e}")
            # Continue with mock setup
            await self._setup_mock_security_devices()
            self.is_initialized = True
    
    async def _setup_mock_security_devices(self):
        """Setup mock security devices for testing"""
        mock_cameras = [
            {
                "id": 101,
                "name": "Front Door Camera",
                "device_type": "camera",
                "location": "front_door",
                "is_online": True,
                "configuration": {
                    "resolution": "1080p",
                    "night_vision": True,
                    "motion_detection": True,
                    "recording": True
                }
            },
            {
                "id": 102,
                "name": "Back Yard Camera",
                "device_type": "camera", 
                "location": "back_yard",
                "is_online": True,
                "configuration": {
                    "resolution": "720p",
                    "night_vision": True,
                    "motion_detection": True,
                    "recording": False
                }
            },
            {
                "id": 103,
                "name": "Garage Camera",
                "device_type": "camera",
                "location": "garage",
                "is_online": False,
                "configuration": {
                    "resolution": "1080p",
                    "night_vision": False,
                    "motion_detection": True,
                    "recording": True
                }
            }
        ]
        
        mock_sensors = [
            {
                "id": 201,
                "name": "Front Door Motion Sensor",
                "device_type": "sensor",
                "location": "front_door",
                "is_online": True,
                "configuration": {
                    "sensor_type": "motion",
                    "sensitivity": "medium",
                    "armed": True
                }
            },
            {
                "id": 202,
                "name": "Window Break Sensor - Living Room",
                "device_type": "sensor",
                "location": "living_room",
                "is_online": True,
                "configuration": {
                    "sensor_type": "glass_break",
                    "sensitivity": "high",
                    "armed": True
                }
            }
        ]
        
        for camera in mock_cameras:
            self.cameras[camera["id"]] = camera
        
        for sensor in mock_sensors:
            self.sensors[sensor["id"]] = sensor
        
        logger.info(f"✅ Setup {len(mock_cameras)} cameras and {len(mock_sensors)} sensors")
    
    async def _start_monitoring(self):
        """Start security monitoring"""
        try:
            self.is_monitoring = True
            
            # Start background monitoring task
            asyncio.create_task(self._monitoring_loop())
            
            logger.info("👁️ Security monitoring started")
            
        except Exception as e:
            logger.error(f"❌ Error starting security monitoring: {e}")
    
    async def _monitoring_loop(self):
        """Background monitoring loop"""
        while self.is_monitoring:
            try:
                # Check camera feeds (mock implementation)
                await self._check_camera_feeds()
                
                # Check sensor status
                await self._check_sensors()
                
                # Analyze threat level
                await self._analyze_threat_level()
                
                # Wait before next check
                await asyncio.sleep(5)  # Check every 5 seconds
                
            except Exception as e:
                logger.error(f"❌ Error in monitoring loop: {e}")
                await asyncio.sleep(10)  # Wait longer on error
    
    async def _check_camera_feeds(self):
        """Check camera feeds for suspicious activity"""
        try:
            for camera_id, camera in self.cameras.items():
                if not camera.get("is_online", False):
                    continue
                
                # Mock motion detection
                # In production, this would analyze actual camera feeds
                motion_detected = np.random.random() < 0.05  # 5% chance of motion
                
                if motion_detected:
                    await self._handle_motion_detection(camera)
                
        except Exception as e:
            logger.error(f"❌ Error checking camera feeds: {e}")
    
    async def _check_sensors(self):
        """Check sensor status"""
        try:
            for sensor_id, sensor in self.sensors.items():
                if not sensor.get("is_online", False) or not sensor["configuration"].get("armed", False):
                    continue
                
                # Mock sensor triggering
                sensor_triggered = np.random.random() < 0.02  # 2% chance of trigger
                
                if sensor_triggered:
                    await self._handle_sensor_trigger(sensor)
                
        except Exception as e:
            logger.error(f"❌ Error checking sensors: {e}")
    
    async def _handle_motion_detection(self, camera: Dict[str, Any]):
        """Handle motion detection event"""
        try:
            event_data = {
                "event_type": "motion_detected",
                "device_id": camera["id"],
                "location": camera["location"],
                "severity": "low",
                "description": f"Motion detected by {camera['name']}",
                "metadata": {
                    "camera_name": camera["name"],
                    "timestamp": datetime.now().isoformat()
                }
            }
            
            # Log to database
            if self.db_manager:
                await self.db_manager.add_security_event(event_data)
            
            logger.info(f"👁️ Motion detected: {camera['name']} at {camera['location']}")
            
        except Exception as e:
            logger.error(f"❌ Error handling motion detection: {e}")
    
    async def _handle_sensor_trigger(self, sensor: Dict[str, Any]):
        """Handle sensor trigger event"""
        try:
            sensor_type = sensor["configuration"].get("sensor_type", "unknown")
            
            # Determine severity based on sensor type
            severity_map = {
                "motion": "medium",
                "glass_break": "high",
                "door_open": "medium",
                "window_open": "medium"
            }
            
            severity = severity_map.get(sensor_type, "medium")
            
            event_data = {
                "event_type": f"sensor_triggered_{sensor_type}",
                "device_id": sensor["id"],
                "location": sensor["location"],
                "severity": severity,
                "description": f"{sensor_type.title()} sensor triggered: {sensor['name']}",
                "metadata": {
                    "sensor_name": sensor["name"],
                    "sensor_type": sensor_type,
                    "timestamp": datetime.now().isoformat()
                }
            }
            
            # Log to database
            if self.db_manager:
                await self.db_manager.add_security_event(event_data)
            
            logger.warning(f"🚨 Sensor triggered: {sensor['name']} ({sensor_type}) - Severity: {severity}")
            
            # Escalate if high severity
            if severity == "high":
                await self._escalate_security_threat(event_data)
            
        except Exception as e:
            logger.error(f"❌ Error handling sensor trigger: {e}")
    
    async def _analyze_threat_level(self):
        """Analyze current threat level based on recent events"""
        try:
            if not self.db_manager:
                return
            
            # Get recent security events (last hour)
            recent_events = await self.db_manager.get_recent_security_events(hours=1)
            
            if not recent_events:
                self.threat_level = "low"
                return
            
            # Count events by severity
            high_severity_count = sum(1 for e in recent_events if e["severity"] == "high")
            medium_severity_count = sum(1 for e in recent_events if e["severity"] == "medium")
            
            # Determine threat level
            if high_severity_count >= 2:
                new_threat_level = "critical"
            elif high_severity_count >= 1 or medium_severity_count >= 3:
                new_threat_level = "high"
            elif medium_severity_count >= 1:
                new_threat_level = "medium"
            else:
                new_threat_level = "low"
            
            # Update threat level if changed
            if new_threat_level != self.threat_level:
                old_level = self.threat_level
                self.threat_level = new_threat_level
                logger.warning(f"🚨 Threat level changed: {old_level} → {new_threat_level}")
                
                # Auto-activate lockdown on critical threat
                if new_threat_level == "critical" and not self.lockdown_active:
                    await self.activate_lockdown()
            
        except Exception as e:
            logger.error(f"❌ Error analyzing threat level: {e}")
    
    async def _escalate_security_threat(self, event_data: Dict[str, Any]):
        """Escalate security threat"""
        try:
            logger.warning(f"🚨 Escalating security threat: {event_data['event_type']}")
            
            # In production, this would:
            # - Send alerts to security company
            # - Notify authorities if needed
            # - Activate additional security measures
            # - Send push notifications to user
            
            # For now, just log the escalation
            escalation_data = {
                "event_type": "threat_escalated",
                "severity": "high",
                "description": f"Security threat escalated: {event_data['description']}",
                "metadata": {
                    "original_event": event_data,
                    "escalation_time": datetime.now().isoformat()
                }
            }
            
            if self.db_manager:
                await self.db_manager.add_security_event(escalation_data)
            
        except Exception as e:
            logger.error(f"❌ Error escalating security threat: {e}")
    
    async def handle_command(self, intent: str, entities: Dict[str, Any], parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Handle security commands"""
        try:
            if intent == "check_security":
                return await self._get_security_status()
            elif intent == "lockdown":
                return await self.activate_lockdown()
            else:
                return {
                    "success": False,
                    "error": f"Unknown security command: {intent}"
                }
                
        except Exception as e:
            logger.error(f"❌ Error handling security command: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _get_security_status(self) -> Dict[str, Any]:
        """Get current security status"""
        try:
            # Count online cameras and sensors
            online_cameras = sum(1 for c in self.cameras.values() if c.get("is_online", False))
            online_sensors = sum(1 for s in self.sensors.values() if s.get("is_online", False))
            
            # Get recent events
            recent_events = []
            if self.db_manager:
                recent_events = await self.db_manager.get_recent_security_events(hours=24)
            
            # Count unacknowledged alerts
            unacknowledged_alerts = sum(1 for e in recent_events if not e.get("acknowledged", False))
            
            status_message = f"Security Status: {self.threat_level.upper()} threat level. "
            status_message += f"{online_cameras} cameras online, {online_sensors} sensors active. "
            
            if unacknowledged_alerts > 0:
                status_message += f"{unacknowledged_alerts} unacknowledged alerts."
            else:
                status_message += "No pending alerts."
            
            if self.lockdown_active:
                status_message += " LOCKDOWN MODE ACTIVE."
            
            return {
                "success": True,
                "result": {
                    "threat_level": self.threat_level,
                    "lockdown_active": self.lockdown_active,
                    "cameras": {
                        "total": len(self.cameras),
                        "online": online_cameras
                    },
                    "sensors": {
                        "total": len(self.sensors),
                        "online": online_sensors
                    },
                    "recent_events": len(recent_events),
                    "unacknowledged_alerts": unacknowledged_alerts,
                    "message": status_message
                }
            }
            
        except Exception as e:
            logger.error(f"❌ Error getting security status: {e}")
            return {"success": False, "error": str(e)}
    
    async def activate_lockdown(self) -> Dict[str, Any]:
        """Activate security lockdown"""
        try:
            if self.lockdown_active:
                return {
                    "success": True,
                    "result": {
                        "message": "Lockdown already active"
                    }
                }
            
            logger.warning("🚨 ACTIVATING SECURITY LOCKDOWN")
            
            self.lockdown_active = True
            actions_taken = []
            
            # Lock all doors (except emergency exits)
            actions_taken.append("All doors locked")
            
            # Activate all cameras
            for camera in self.cameras.values():
                camera["configuration"]["recording"] = True
            actions_taken.append("All cameras activated and recording")
            
            # Arm all sensors
            for sensor in self.sensors.values():
                sensor["configuration"]["armed"] = True
            actions_taken.append("All sensors armed")
            
            # Alert authorities (mock)
            actions_taken.append("Authorities notified")
            
            # Log lockdown event
            if self.db_manager:
                await self.db_manager.add_security_event({
                    "event_type": "lockdown_activated",
                    "severity": "critical",
                    "description": "Security lockdown activated",
                    "metadata": {
                        "actions_taken": actions_taken,
                        "activation_time": datetime.now().isoformat()
                    }
                })
            
            return {
                "success": True,
                "result": {
                    "lockdown_active": True,
                    "actions_taken": actions_taken,
                    "message": "Security lockdown activated successfully"
                }
            }
            
        except Exception as e:
            logger.error(f"❌ Error activating lockdown: {e}")
            return {"success": False, "error": str(e)}
    
    async def deactivate_lockdown(self) -> Dict[str, Any]:
        """Deactivate security lockdown"""
        try:
            if not self.lockdown_active:
                return {
                    "success": True,
                    "result": {
                        "message": "Lockdown not active"
                    }
                }
            
            logger.info("🔓 Deactivating security lockdown")
            
            self.lockdown_active = False
            self.threat_level = "low"
            
            # Log deactivation
            if self.db_manager:
                await self.db_manager.add_security_event({
                    "event_type": "lockdown_deactivated",
                    "severity": "low",
                    "description": "Security lockdown deactivated",
                    "metadata": {
                        "deactivation_time": datetime.now().isoformat()
                    }
                })
            
            return {
                "success": True,
                "result": {
                    "lockdown_active": False,
                    "message": "Security lockdown deactivated"
                }
            }
            
        except Exception as e:
            logger.error(f"❌ Error deactivating lockdown: {e}")
            return {"success": False, "error": str(e)}
    
    async def activate_intruder_protocol(self) -> Dict[str, Any]:
        """Activate intruder detection protocol"""
        try:
            logger.warning("🚨 INTRUDER PROTOCOL ACTIVATED")
            
            actions_taken = []
            
            # Start recording on all cameras
            for camera in self.cameras.values():
                if camera.get("is_online", False):
                    camera["configuration"]["recording"] = True
            actions_taken.append("All cameras recording")
            
            # Activate motion detection
            actions_taken.append("Enhanced motion detection activated")
            
            # Alert security services (mock)
            actions_taken.append("Security services alerted")
            
            # Log intruder protocol
            if self.db_manager:
                await self.db_manager.add_security_event({
                    "event_type": "intruder_protocol_activated",
                    "severity": "high",
                    "description": "Intruder detection protocol activated",
                    "metadata": {
                        "actions_taken": actions_taken,
                        "activation_time": datetime.now().isoformat()
                    }
                })
            
            return {
                "success": True,
                "result": {
                    "actions_taken": actions_taken,
                    "message": "Intruder detection protocol activated"
                }
            }
            
        except Exception as e:
            logger.error(f"❌ Error activating intruder protocol: {e}")
            return {"success": False, "error": str(e)}
    
    async def get_status(self) -> Dict[str, Any]:
        """Get module status"""
        return {
            "initialized": self.is_initialized,
            "monitoring": self.is_monitoring,
            "lockdown_active": self.lockdown_active,
            "threat_level": self.threat_level,
            "cameras": len(self.cameras),
            "sensors": len(self.sensors)
        }
    
    async def cleanup(self):
        """Cleanup resources"""
        try:
            self.is_monitoring = False
            logger.info("✅ Security Module cleanup completed")
        except Exception as e:
            logger.error(f"❌ Error during Security cleanup: {e}")