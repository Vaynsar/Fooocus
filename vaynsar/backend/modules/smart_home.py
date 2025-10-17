"""
VAYNSAR Smart Home Module
Handles smart home device control and automation
"""

import asyncio
import logging
from typing import Dict, Any, List, Optional
import httpx
from datetime import datetime

logger = logging.getLogger(__name__)

class SmartHomeModule:
    """Smart home device control and automation"""
    
    def __init__(self, db_manager):
        self.db_manager = db_manager
        self.homeassistant_url = None
        self.homeassistant_token = None
        self.devices = {}
        self.is_initialized = False
    
    async def initialize(self):
        """Initialize smart home module"""
        try:
            logger.info("🏠 Initializing Smart Home Module...")
            
            # Load configuration from settings or database
            settings = await self.db_manager.get_system_settings() if self.db_manager else {}
            
            self.homeassistant_url = settings.get("homeassistant_url", "http://homeassistant:8123")
            self.homeassistant_token = settings.get("homeassistant_token")
            
            # Load devices from database
            if self.db_manager:
                devices = await self.db_manager.get_smart_devices()
                for device in devices:
                    self.devices[device["id"]] = device
            
            # Test Home Assistant connection if configured
            if self.homeassistant_token:
                await self._test_homeassistant_connection()
            else:
                logger.warning("⚠️ Home Assistant not configured, using mock devices")
                await self._setup_mock_devices()
            
            self.is_initialized = True
            logger.info("✅ Smart Home Module ready!")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize Smart Home Module: {e}")
            # Continue with mock devices
            await self._setup_mock_devices()
            self.is_initialized = True
    
    async def _test_homeassistant_connection(self):
        """Test connection to Home Assistant"""
        try:
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": f"Bearer {self.homeassistant_token}",
                    "Content-Type": "application/json"
                }
                
                response = await client.get(
                    f"{self.homeassistant_url}/api/",
                    headers=headers,
                    timeout=10.0
                )
                
                if response.status_code == 200:
                    logger.info("✅ Connected to Home Assistant")
                    return True
                else:
                    logger.warning(f"⚠️ Home Assistant connection failed: {response.status_code}")
                    return False
                    
        except Exception as e:
            logger.warning(f"⚠️ Cannot connect to Home Assistant: {e}")
            return False
    
    async def _setup_mock_devices(self):
        """Setup mock smart devices for testing"""
        mock_devices = [
            {
                "id": 1,
                "name": "Living Room Lights",
                "device_type": "light",
                "location": "living_room",
                "is_online": True,
                "configuration": {"brightness": 80, "color": "warm_white"}
            },
            {
                "id": 2,
                "name": "Bedroom Lights", 
                "device_type": "light",
                "location": "bedroom",
                "is_online": True,
                "configuration": {"brightness": 60, "color": "soft_white"}
            },
            {
                "id": 3,
                "name": "Main Thermostat",
                "device_type": "thermostat",
                "location": "main",
                "is_online": True,
                "configuration": {"temperature": 22, "mode": "auto"}
            },
            {
                "id": 4,
                "name": "Security Camera - Front Door",
                "device_type": "camera",
                "location": "front_door",
                "is_online": True,
                "configuration": {"recording": True, "motion_detection": True}
            },
            {
                "id": 5,
                "name": "Smart Lock - Main Door",
                "device_type": "lock",
                "location": "main_door",
                "is_online": True,
                "configuration": {"locked": True, "auto_lock": True}
            }
        ]
        
        for device in mock_devices:
            self.devices[device["id"]] = device
        
        logger.info(f"✅ Setup {len(mock_devices)} mock devices")
    
    async def handle_command(self, intent: str, entities: Dict[str, Any], parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Handle smart home commands"""
        try:
            if intent == "control_lights":
                return await self._control_lights(entities, parameters)
            elif intent == "control_temperature":
                return await self._control_temperature(entities, parameters)
            elif intent == "control_music":
                return await self._control_music(entities, parameters)
            else:
                return {
                    "success": False,
                    "error": f"Unknown smart home command: {intent}"
                }
                
        except Exception as e:
            logger.error(f"❌ Error handling smart home command: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _control_lights(self, entities: Dict[str, Any], parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Control lighting systems"""
        try:
            # Extract parameters
            action = entities.get("param_0", "toggle")  # on, off, dim, brighten
            location = entities.get("location", "all")
            brightness = entities.get("brightness", 80)
            
            # Find light devices
            light_devices = [d for d in self.devices.values() if d["device_type"] == "light"]
            
            if location != "all":
                light_devices = [d for d in light_devices if location.lower() in d["location"].lower()]
            
            if not light_devices:
                return {
                    "success": False,
                    "error": f"No lights found for location: {location}"
                }
            
            results = []
            for device in light_devices:
                if self.homeassistant_token:
                    # Use Home Assistant API
                    result = await self._call_homeassistant_service(
                        "light", action, device["name"], {"brightness_pct": brightness}
                    )
                else:
                    # Mock control
                    result = await self._mock_device_control(device, action, {"brightness": brightness})
                
                results.append(result)
            
            # Update device states
            for device in light_devices:
                if action == "on":
                    device["configuration"]["brightness"] = brightness
                elif action == "off":
                    device["configuration"]["brightness"] = 0
                
                # Update in database
                if self.db_manager:
                    await self.db_manager.update_device_status(device["id"], True)
            
            success_count = sum(1 for r in results if r.get("success", False))
            
            return {
                "success": success_count > 0,
                "result": {
                    "action": action,
                    "devices_affected": len(light_devices),
                    "devices_successful": success_count,
                    "message": f"Lights {action} - {success_count}/{len(light_devices)} devices responded"
                }
            }
            
        except Exception as e:
            logger.error(f"❌ Error controlling lights: {e}")
            return {"success": False, "error": str(e)}
    
    async def _control_temperature(self, entities: Dict[str, Any], parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Control temperature/thermostat"""
        try:
            # Extract parameters
            temperature = None
            action = None
            
            # Parse entities for temperature or action
            for key, value in entities.items():
                if key.startswith("param_") and value.isdigit():
                    temperature = int(value)
                elif value in ["warmer", "cooler", "hotter", "colder"]:
                    action = value
            
            # Find thermostat devices
            thermostat_devices = [d for d in self.devices.values() if d["device_type"] == "thermostat"]
            
            if not thermostat_devices:
                return {
                    "success": False,
                    "error": "No thermostat devices found"
                }
            
            results = []
            for device in thermostat_devices:
                current_temp = device["configuration"].get("temperature", 20)
                
                if temperature:
                    new_temp = temperature
                elif action:
                    if action in ["warmer", "hotter"]:
                        new_temp = current_temp + 2
                    else:  # cooler, colder
                        new_temp = current_temp - 2
                else:
                    new_temp = current_temp
                
                if self.homeassistant_token:
                    result = await self._call_homeassistant_service(
                        "climate", "set_temperature", device["name"], {"temperature": new_temp}
                    )
                else:
                    result = await self._mock_device_control(device, "set_temperature", {"temperature": new_temp})
                
                results.append(result)
                
                # Update device state
                device["configuration"]["temperature"] = new_temp
            
            success_count = sum(1 for r in results if r.get("success", False))
            avg_temp = sum(d["configuration"]["temperature"] for d in thermostat_devices) / len(thermostat_devices)
            
            return {
                "success": success_count > 0,
                "result": {
                    "action": "temperature_control",
                    "new_temperature": avg_temp,
                    "devices_affected": len(thermostat_devices),
                    "message": f"Temperature set to {avg_temp}°C"
                }
            }
            
        except Exception as e:
            logger.error(f"❌ Error controlling temperature: {e}")
            return {"success": False, "error": str(e)}
    
    async def _control_music(self, entities: Dict[str, Any], parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Control music playback"""
        try:
            # Extract action
            action = entities.get("param_0", "play")  # play, pause, stop, skip, volume
            
            # Mock music control (in production, integrate with Spotify, etc.)
            music_actions = {
                "play": "Music playback started",
                "pause": "Music paused", 
                "stop": "Music stopped",
                "skip": "Skipped to next track",
                "volume": "Volume adjusted"
            }
            
            message = music_actions.get(action, f"Music action: {action}")
            
            return {
                "success": True,
                "result": {
                    "action": action,
                    "message": message
                }
            }
            
        except Exception as e:
            logger.error(f"❌ Error controlling music: {e}")
            return {"success": False, "error": str(e)}
    
    async def _call_homeassistant_service(self, domain: str, service: str, entity_id: str, service_data: Dict = None) -> Dict[str, Any]:
        """Call Home Assistant service"""
        try:
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": f"Bearer {self.homeassistant_token}",
                    "Content-Type": "application/json"
                }
                
                payload = {
                    "entity_id": entity_id
                }
                
                if service_data:
                    payload.update(service_data)
                
                response = await client.post(
                    f"{self.homeassistant_url}/api/services/{domain}/{service}",
                    headers=headers,
                    json=payload,
                    timeout=10.0
                )
                
                if response.status_code == 200:
                    return {"success": True, "response": response.json()}
                else:
                    return {"success": False, "error": f"HTTP {response.status_code}"}
                    
        except Exception as e:
            logger.error(f"❌ Error calling Home Assistant service: {e}")
            return {"success": False, "error": str(e)}
    
    async def _mock_device_control(self, device: Dict[str, Any], action: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Mock device control for testing"""
        try:
            logger.info(f"🏠 Mock control: {device['name']} - {action} - {data}")
            
            # Simulate device response delay
            await asyncio.sleep(0.1)
            
            return {
                "success": True,
                "device_id": device["id"],
                "device_name": device["name"],
                "action": action,
                "data": data
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def unlock_emergency_exits(self) -> Dict[str, Any]:
        """Unlock emergency exits during emergencies"""
        try:
            # Find lock devices
            lock_devices = [d for d in self.devices.values() if d["device_type"] == "lock"]
            
            results = []
            for device in lock_devices:
                if "emergency" in device["location"].lower() or "exit" in device["location"].lower():
                    if self.homeassistant_token:
                        result = await self._call_homeassistant_service("lock", "unlock", device["name"])
                    else:
                        result = await self._mock_device_control(device, "unlock", {})
                    
                    results.append(result)
                    device["configuration"]["locked"] = False
            
            return {
                "success": len(results) > 0,
                "unlocked_exits": len(results),
                "message": f"Unlocked {len(results)} emergency exits"
            }
            
        except Exception as e:
            logger.error(f"❌ Error unlocking emergency exits: {e}")
            return {"success": False, "error": str(e)}
    
    async def get_device_status(self, device_type: str = None) -> Dict[str, Any]:
        """Get status of smart home devices"""
        try:
            devices = list(self.devices.values())
            
            if device_type:
                devices = [d for d in devices if d["device_type"] == device_type]
            
            online_count = sum(1 for d in devices if d.get("is_online", False))
            
            return {
                "total_devices": len(devices),
                "online_devices": online_count,
                "offline_devices": len(devices) - online_count,
                "devices": devices
            }
            
        except Exception as e:
            logger.error(f"❌ Error getting device status: {e}")
            return {"error": str(e)}
    
    async def get_status(self) -> Dict[str, Any]:
        """Get module status"""
        return {
            "initialized": self.is_initialized,
            "homeassistant_connected": self.homeassistant_token is not None,
            "total_devices": len(self.devices),
            "device_types": list(set(d["device_type"] for d in self.devices.values()))
        }
    
    async def cleanup(self):
        """Cleanup resources"""
        try:
            logger.info("✅ Smart Home Module cleanup completed")
        except Exception as e:
            logger.error(f"❌ Error during Smart Home cleanup: {e}")