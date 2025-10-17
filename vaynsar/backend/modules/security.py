"""
Security Module for VAYNSAR
Handles surveillance, threat detection, and property defense
"""

import asyncio
import logging
from typing import List, Dict, Optional, Tuple
from datetime import datetime, timedelta
from enum import Enum
import numpy as np

logger = logging.getLogger(__name__)


class ThreatLevel(Enum):
    """Threat severity levels"""
    NONE = 0
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4


class SecurityEvent:
    """Security event representation"""
    
    def __init__(
        self,
        event_type: str,
        threat_level: ThreatLevel,
        description: str,
        location: str,
        timestamp: Optional[datetime] = None
    ):
        self.event_type = event_type
        self.threat_level = threat_level
        self.description = description
        self.location = location
        self.timestamp = timestamp or datetime.now()
        self.id = f"{self.timestamp.timestamp()}_{event_type}"
    
    def to_dict(self):
        return {
            "id": self.id,
            "type": self.event_type,
            "threat_level": self.threat_level.name,
            "description": self.description,
            "location": self.location,
            "timestamp": self.timestamp.isoformat()
        }


class CameraMonitor:
    """
    Security camera monitoring and analysis
    """
    
    def __init__(self):
        self.cameras: Dict[str, Dict] = {}
        self.yolo_model = None
        self.face_recognizer = None
        self.recording = {}
    
    def add_camera(self, camera_id: str, rtsp_url: str, location: str):
        """
        Add security camera
        
        Args:
            camera_id: Unique camera identifier
            rtsp_url: RTSP stream URL
            location: Physical location
        """
        self.cameras[camera_id] = {
            "url": rtsp_url,
            "location": location,
            "active": False,
            "last_frame": None
        }
        logger.info(f"Camera added: {camera_id} at {location}")
    
    def load_detection_models(self):
        """Load YOLO and face recognition models"""
        if self.yolo_model is None:
            try:
                import cv2
                from ultralytics import YOLO
                
                logger.info("Loading YOLO model...")
                self.yolo_model = YOLO("yolov8n.pt")  # Nano model for speed
                
                # Load face recognition
                import face_recognition
                self.face_recognizer = face_recognition
                
                logger.info("Detection models loaded")
            except ImportError as e:
                logger.error(f"Required packages not installed: {e}")
                logger.info("Install: pip install opencv-python ultralytics face_recognition")
    
    async def start_monitoring(self, camera_id: str):
        """
        Start monitoring specific camera
        
        Args:
            camera_id: Camera to monitor
        """
        if camera_id not in self.cameras:
            logger.error(f"Camera not found: {camera_id}")
            return
        
        self.load_detection_models()
        
        camera = self.cameras[camera_id]
        camera["active"] = True
        
        logger.info(f"Starting monitoring: {camera_id}")
        
        # In production, this would be a continuous process
        # For now, return immediately
        # asyncio.create_task(self._monitor_camera(camera_id))
    
    async def _monitor_camera(self, camera_id: str):
        """
        Continuous camera monitoring loop
        
        Args:
            camera_id: Camera to monitor
        """
        import cv2
        
        camera = self.cameras[camera_id]
        cap = cv2.VideoCapture(camera["url"])
        
        try:
            while camera["active"]:
                ret, frame = cap.read()
                if not ret:
                    await asyncio.sleep(1)
                    continue
                
                # Analyze frame
                events = await self.analyze_frame(frame, camera["location"])
                
                # Handle detected events
                for event in events:
                    await self._handle_security_event(event)
                
                camera["last_frame"] = frame
                
                # Process at ~10 FPS to reduce CPU usage
                await asyncio.sleep(0.1)
                
        finally:
            cap.release()
            camera["active"] = False
    
    async def analyze_frame(self, frame: np.ndarray, location: str) -> List[SecurityEvent]:
        """
        Analyze video frame for threats
        
        Args:
            frame: Video frame
            location: Camera location
            
        Returns:
            List of detected security events
        """
        events = []
        
        if self.yolo_model is None:
            return events
        
        try:
            # Run YOLO detection
            results = self.yolo_model(frame)
            
            for result in results:
                boxes = result.boxes
                for box in boxes:
                    cls = int(box.cls[0])
                    conf = float(box.conf[0])
                    class_name = result.names[cls]
                    
                    # Detect persons
                    if class_name == "person" and conf > 0.7:
                        # Check if authorized person
                        is_authorized = await self._check_face_recognition(frame, box)
                        
                        if not is_authorized:
                            event = SecurityEvent(
                                event_type="unauthorized_person",
                                threat_level=ThreatLevel.HIGH,
                                description=f"Unrecognized person detected",
                                location=location
                            )
                            events.append(event)
                    
                    # Detect weapons (if trained)
                    elif class_name in ["knife", "gun"] and conf > 0.6:
                        event = SecurityEvent(
                            event_type="weapon_detected",
                            threat_level=ThreatLevel.CRITICAL,
                            description=f"{class_name.capitalize()} detected",
                            location=location
                        )
                        events.append(event)
        
        except Exception as e:
            logger.error(f"Error analyzing frame: {e}")
        
        return events
    
    async def _check_face_recognition(self, frame: np.ndarray, box) -> bool:
        """
        Check if detected face is authorized
        
        Args:
            frame: Video frame
            box: Bounding box of detected person
            
        Returns:
            True if authorized
        """
        if self.face_recognizer is None:
            return False
        
        try:
            # Extract face region
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            face_image = frame[y1:y2, x1:x2]
            
            # Detect faces
            face_locations = self.face_recognizer.face_locations(face_image)
            
            if not face_locations:
                return False
            
            # Get face encodings
            face_encodings = self.face_recognizer.face_encodings(face_image, face_locations)
            
            # Compare with known faces (load from database)
            # For now, return False (unrecognized)
            return False
            
        except Exception as e:
            logger.error(f"Face recognition error: {e}")
            return False
    
    async def _handle_security_event(self, event: SecurityEvent):
        """Handle detected security event"""
        logger.warning(f"Security event: {event.description} at {event.location}")
        
        # In production:
        # - Send notifications
        # - Record video
        # - Trigger alarms
        # - Call authorities if critical
    
    def stop_monitoring(self, camera_id: str):
        """Stop monitoring camera"""
        if camera_id in self.cameras:
            self.cameras[camera_id]["active"] = False
            logger.info(f"Stopped monitoring: {camera_id}")
    
    async def get_camera_snapshot(self, camera_id: str) -> Optional[np.ndarray]:
        """Get current snapshot from camera"""
        if camera_id in self.cameras:
            return self.cameras[camera_id].get("last_frame")
        return None


class IntrusionDetection:
    """
    Intrusion detection system
    """
    
    def __init__(self):
        self.sensors: Dict[str, Dict] = {}
        self.armed = False
    
    def add_sensor(self, sensor_id: str, sensor_type: str, location: str):
        """
        Add sensor to system
        
        Args:
            sensor_id: Unique sensor ID
            sensor_type: Type (motion, door, window, etc.)
            location: Physical location
        """
        self.sensors[sensor_id] = {
            "type": sensor_type,
            "location": location,
            "triggered": False,
            "last_triggered": None
        }
        logger.info(f"Sensor added: {sensor_id} ({sensor_type}) at {location}")
    
    def arm_system(self):
        """Arm intrusion detection"""
        self.armed = True
        logger.info("Intrusion detection armed")
    
    def disarm_system(self):
        """Disarm intrusion detection"""
        self.armed = False
        logger.info("Intrusion detection disarmed")
    
    async def sensor_triggered(self, sensor_id: str) -> Optional[SecurityEvent]:
        """
        Handle sensor trigger
        
        Args:
            sensor_id: Triggered sensor
            
        Returns:
            Security event if armed
        """
        if sensor_id not in self.sensors:
            logger.error(f"Unknown sensor: {sensor_id}")
            return None
        
        sensor = self.sensors[sensor_id]
        sensor["triggered"] = True
        sensor["last_triggered"] = datetime.now()
        
        logger.info(f"Sensor triggered: {sensor_id} at {sensor['location']}")
        
        if self.armed:
            event = SecurityEvent(
                event_type="intrusion_detected",
                threat_level=ThreatLevel.HIGH,
                description=f"{sensor['type']} sensor triggered",
                location=sensor["location"]
            )
            return event
        
        return None


class CyberSecurityMonitor:
    """
    Cybersecurity monitoring and defense
    """
    
    def __init__(self):
        self.firewall_active = False
        self.vpn_active = False
        self.port_scan_detected = False
    
    async def monitor_network_traffic(self):
        """Monitor network for suspicious activity"""
        logger.info("Network monitoring started")
        
        # In production, integrate with:
        # - Wireshark/tshark for packet analysis
        # - Snort for intrusion detection
        # - Custom firewall rules
        pass
    
    async def check_open_ports(self) -> List[int]:
        """
        Scan for open ports on system
        
        Returns:
            List of open ports
        """
        import socket
        
        open_ports = []
        common_ports = [21, 22, 23, 25, 80, 443, 3306, 5432, 6379, 8080, 8443]
        
        for port in common_ports:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            result = sock.connect_ex(('localhost', port))
            if result == 0:
                open_ports.append(port)
            sock.close()
        
        logger.info(f"Open ports: {open_ports}")
        return open_ports
    
    async def enable_firewall(self):
        """Enable firewall protection"""
        try:
            # On Linux, use ufw
            import subprocess
            subprocess.run(['sudo', 'ufw', 'enable'], check=True)
            self.firewall_active = True
            logger.info("Firewall enabled")
        except Exception as e:
            logger.error(f"Failed to enable firewall: {e}")
    
    async def analyze_logs(self) -> List[Dict]:
        """
        Analyze system logs for suspicious activity
        
        Returns:
            List of suspicious log entries
        """
        suspicious = []
        
        # Analyze auth logs
        log_paths = [
            "/var/log/auth.log",
            "/var/log/syslog",
            "/var/log/secure"
        ]
        
        keywords = ["failed", "error", "unauthorized", "denied", "attack"]
        
        for log_path in log_paths:
            try:
                with open(log_path, 'r') as f:
                    for line in f.readlines()[-1000:]:  # Last 1000 lines
                        if any(kw in line.lower() for kw in keywords):
                            suspicious.append({
                                "log": log_path,
                                "entry": line.strip()
                            })
            except (FileNotFoundError, PermissionError):
                continue
        
        return suspicious


class SecurityModule:
    """
    Main security module coordinating all security systems
    """
    
    def __init__(self):
        self.camera_monitor = CameraMonitor()
        self.intrusion_detection = IntrusionDetection()
        self.cyber_security = CyberSecurityMonitor()
        self.security_events: List[SecurityEvent] = []
        self.lockdown_mode = False
    
    async def get_security_status(self) -> Dict:
        """
        Get current security system status
        
        Returns:
            Security status dictionary
        """
        return {
            "cameras": {
                "total": len(self.camera_monitor.cameras),
                "active": sum(1 for c in self.camera_monitor.cameras.values() if c["active"])
            },
            "intrusion_detection": {
                "armed": self.intrusion_detection.armed,
                "sensors": len(self.intrusion_detection.sensors)
            },
            "cyber_security": {
                "firewall": self.cyber_security.firewall_active,
                "vpn": self.cyber_security.vpn_active
            },
            "recent_events": [e.to_dict() for e in self.security_events[-10:]],
            "lockdown": self.lockdown_mode
        }
    
    async def activate_lockdown(self):
        """Activate lockdown mode"""
        logger.warning("LOCKDOWN MODE ACTIVATED")
        self.lockdown_mode = True
        
        # Lock all doors
        # Arm all sensors
        self.intrusion_detection.arm_system()
        
        # Start all cameras
        for camera_id in self.camera_monitor.cameras:
            await self.camera_monitor.start_monitoring(camera_id)
        
        # Enable firewall
        await self.cyber_security.enable_firewall()
        
        # Send alert
        await self._send_emergency_alert("Lockdown mode activated")
    
    async def deactivate_lockdown(self):
        """Deactivate lockdown mode"""
        logger.info("Lockdown mode deactivated")
        self.lockdown_mode = False
        
        self.intrusion_detection.disarm_system()
    
    async def _send_emergency_alert(self, message: str):
        """Send emergency notification"""
        logger.critical(f"EMERGENCY ALERT: {message}")
        
        # In production:
        # - Send push notification
        # - Send SMS
        # - Send email
        # - Call emergency contacts
        # - Contact authorities if needed


if __name__ == "__main__":
    # Test security module
    async def test_security():
        security = SecurityModule()
        
        # Add camera
        security.camera_monitor.add_camera(
            "cam_001",
            "rtsp://192.168.1.100:554/stream",
            "front_door"
        )
        
        # Add sensors
        security.intrusion_detection.add_sensor("sensor_001", "motion", "living_room")
        security.intrusion_detection.add_sensor("sensor_002", "door", "front_door")
        
        # Get status
        status = await security.get_security_status()
        print(json.dumps(status, indent=2))
    
    asyncio.run(test_security())
