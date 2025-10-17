"""
Smart Home Module
Handles smart home device control and automation
"""

import asyncio
import logging
from typing import Dict, List, Optional, Any
import aiohttp
import json
from datetime import datetime

logger = logging.getLogger(__name__)

class SmartHomeModule:
    """Smart home control and automation module"""
    
    def __init__(self):
        self.homeassistant_url = "http://homeassistant:8123"
        self.api_token = None  # Would be loaded from config
        self.devices = {}
        self.scenes = {}
        self.automations = {}
        self.is_connected = False
    
    async def initialize(self):
        """Initialize smart home module"""
        try:
            # Load configuration
            await self._load_config()
            
            # Test connection to Home Assistant
            await self._test_connection()
            
            # Load devices and scenes
            await self._load_devices()
            await self._load_scenes()
            await self._load_automations()
            
            logger.info("✅ Smart Home module initialized")
        
        except Exception as e:
            logger.error(f"❌ Failed to initialize Smart Home module: {e}")
            self.is_connected = False
    
    async def _load_config(self):
        """Load smart home configuration"""
        # This would typically load from config file or environment
        self.api_token = "your_homeassistant_token"  # Placeholder
    
    async def _test_connection(self):
        """Test connection to Home Assistant"""
        try:
            headers = {
                "Authorization": f"Bearer {self.api_token}",
                "Content-Type": "application/json"
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    f"{self.homeassistant_url}/api/",
                    headers=headers
                ) as response:
                    if response.status == 200:
                        self.is_connected = True
                        logger.info("✅ Connected to Home Assistant")
                    else:
                        self.is_connected = False
                        logger.warning("⚠️ Home Assistant connection failed")
        
        except Exception as e:
            logger.error(f"Home Assistant connection error: {e}")
            self.is_connected = False
    
    async def _load_devices(self):
        """Load available devices from Home Assistant"""
        if not self.is_connected:
            return
        
        try:
            headers = {
                "Authorization": f"Bearer {self.api_token}",
                "Content-Type": "application/json"
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    f"{self.homeassistant_url}/api/states",
                    headers=headers
                ) as response:
                    if response.status == 200:
                        states = await response.json()
                        
                        # Categorize devices
                        for state in states:
                            entity_id = state.get("entity_id", "")
                            
                            if entity_id.startswith("light."):
                                self.devices[entity_id] = {
                                    "type": "light",
                                    "name": state.get("attributes", {}).get("friendly_name", entity_id),
                                    "state": state.get("state"),
                                    "attributes": state.get("attributes", {})
                                }
                            
                            elif entity_id.startswith("climate."):
                                self.devices[entity_id] = {
                                    "type": "thermostat",
                                    "name": state.get("attributes", {}).get("friendly_name", entity_id),
                                    "state": state.get("state"),
                                    "attributes": state.get("attributes", {})
                                }
                            
                            elif entity_id.startswith("lock."):
                                self.devices[entity_id] = {
                                    "type": "lock",
                                    "name": state.get("attributes", {}).get("friendly_name", entity_id),
                                    "state": state.get("state"),
                                    "attributes": state.get("attributes", {})
                                }
                            
                            elif entity_id.startswith("camera."):
                                self.devices[entity_id] = {
                                    "type": "camera",
                                    "name": state.get("attributes", {}).get("friendly_name", entity_id),
                                    "state": state.get("state"),
                                    "attributes": state.get("attributes", {})
                                }
        
        except Exception as e:
            logger.error(f"Error loading devices: {e}")
    
    async def _load_scenes(self):
        """Load available scenes from Home Assistant"""
        if not self.is_connected:
            return
        
        try:
            headers = {
                "Authorization": f"Bearer {self.api_token}",
                "Content-Type": "application/json"
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    f"{self.homeassistant_url}/api/states",
                    headers=headers
                ) as response:
                    if response.status == 200:
                        states = await response.json()
                        
                        for state in states:
                            entity_id = state.get("entity_id", "")
                            if entity_id.startswith("scene."):
                                self.scenes[entity_id] = {
                                    "name": state.get("attributes", {}).get("friendly_name", entity_id),
                                    "state": state.get("state"),
                                    "attributes": state.get("attributes", {})
                                }
        
        except Exception as e:
            logger.error(f"Error loading scenes: {e}")
    
    async def _load_automations(self):
        """Load available automations from Home Assistant"""
        if not self.is_connected:
            return
        
        try:
            headers = {
                "Authorization": f"Bearer {self.api_token}",
                "Content-Type": "application/json"
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    f"{self.homeassistant_url}/api/config/automation",
                    headers=headers
                ) as response:
                    if response.status == 200:
                        automations = await response.json()
                        
                        for automation in automations:
                            automation_id = automation.get("id", "")
                            self.automations[automation_id] = {
                                "name": automation.get("name", automation_id),
                                "enabled": automation.get("enabled", False),
                                "state": automation.get("state", "unknown")
                            }
        
        except Exception as e:
            logger.error(f"Error loading automations: {e}")
    
    async def handle_command(self, intent: str, entities: Dict[str, List[str]], params: Dict[str, Any]) -> Dict[str, Any]:
        """Handle smart home commands"""
        try:
            if not self.is_connected:
                return {
                    "success": False,
                    "message": "Smart home system is not connected"
                }
            
            # Extract device and action from entities
            devices = entities.get("device", [])
            actions = entities.get("action", [])
            
            if not devices:
                return {
                    "success": False,
                    "message": "No device specified. What would you like to control?"
                }
            
            if not actions:
                return {
                    "success": False,
                    "message": "No action specified. What would you like to do?"
                }
            
            device_name = devices[0].lower()
            action = actions[0].lower()
            
            # Find matching device
            device = self._find_device(device_name)
            if not device:
                return {
                    "success": False,
                    "message": f"Device '{device_name}' not found. Available devices: {list(self.devices.keys())}"
                }
            
            # Execute action based on device type
            if device["type"] == "light":
                return await self._control_light(device, action, params)
            elif device["type"] == "thermostat":
                return await self._control_thermostat(device, action, params)
            elif device["type"] == "lock":
                return await self._control_lock(device, action, params)
            elif device["type"] == "camera":
                return await self._control_camera(device, action, params)
            else:
                return {
                    "success": False,
                    "message": f"Device type '{device['type']}' not supported yet"
                }
        
        except Exception as e:
            logger.error(f"Error handling smart home command: {e}")
            return {
                "success": False,
                "message": f"Error controlling smart home: {str(e)}"
            }
    
    def _find_device(self, device_name: str) -> Optional[Dict[str, Any]]:
        """Find device by name or partial match"""
        device_name_lower = device_name.lower()
        
        # Exact match first
        for entity_id, device in self.devices.items():
            if device_name_lower in device["name"].lower():
                return device
        
        # Partial match
        for entity_id, device in self.devices.items():
            if any(word in device["name"].lower() for word in device_name_lower.split()):
                return device
        
        return None
    
    async def _control_light(self, device: Dict[str, Any], action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Control light device"""
        entity_id = device.get("entity_id", "")
        
        if action in ["turn on", "switch on", "on"]:
            return await self._call_service("light.turn_on", {"entity_id": entity_id})
        elif action in ["turn off", "switch off", "off"]:
            return await self._call_service("light.turn_off", {"entity_id": entity_id})
        elif action in ["toggle"]:
            return await self._call_service("light.toggle", {"entity_id": entity_id})
        else:
            return {
                "success": False,
                "message": f"Unknown light action: {action}"
            }
    
    async def _control_thermostat(self, device: Dict[str, Any], action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Control thermostat device"""
        entity_id = device.get("entity_id", "")
        
        if action in ["set temperature", "set temp"]:
            temperature = params.get("temperature", 72)
            return await self._call_service("climate.set_temperature", {
                "entity_id": entity_id,
                "temperature": temperature
            })
        elif action in ["turn on", "on"]:
            return await self._call_service("climate.set_hvac_mode", {
                "entity_id": entity_id,
                "hvac_mode": "heat"
            })
        elif action in ["turn off", "off"]:
            return await self._call_service("climate.set_hvac_mode", {
                "entity_id": entity_id,
                "hvac_mode": "off"
            })
        else:
            return {
                "success": False,
                "message": f"Unknown thermostat action: {action}"
            }
    
    async def _control_lock(self, device: Dict[str, Any], action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Control lock device"""
        entity_id = device.get("entity_id", "")
        
        if action in ["lock", "lock door"]:
            return await self._call_service("lock.lock", {"entity_id": entity_id})
        elif action in ["unlock", "unlock door"]:
            return await self._call_service("lock.unlock", {"entity_id": entity_id})
        else:
            return {
                "success": False,
                "message": f"Unknown lock action: {action}"
            }
    
    async def _control_camera(self, device: Dict[str, Any], action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Control camera device"""
        entity_id = device.get("entity_id", "")
        
        if action in ["show", "display", "view"]:
            # Get camera snapshot
            return await self._call_service("camera.snapshot", {"entity_id": entity_id})
        elif action in ["record", "start recording"]:
            return await self._call_service("camera.record", {"entity_id": entity_id})
        else:
            return {
                "success": False,
                "message": f"Unknown camera action: {action}"
            }
    
    async def _call_service(self, service: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Call Home Assistant service"""
        try:
            headers = {
                "Authorization": f"Bearer {self.api_token}",
                "Content-Type": "application/json"
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.homeassistant_url}/api/services/{service.replace('.', '/')}",
                    headers=headers,
                    json=data
                ) as response:
                    if response.status == 200:
                        result = await response.json()
                        return {
                            "success": True,
                            "message": f"Service {service} executed successfully",
                            "result": result
                        }
                    else:
                        error_text = await response.text()
                        return {
                            "success": False,
                            "message": f"Service call failed: {error_text}"
                        }
        
        except Exception as e:
            logger.error(f"Error calling service {service}: {e}")
            return {
                "success": False,
                "message": f"Error calling service: {str(e)}"
            }
    
    async def get_status(self) -> Dict[str, Any]:
        """Get smart home module status"""
        return {
            "connected": self.is_connected,
            "device_count": len(self.devices),
            "scene_count": len(self.scenes),
            "automation_count": len(self.automations),
            "devices": list(self.devices.keys()),
            "scenes": list(self.scenes.keys())
        }
    
    async def execute_action(self, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a specific smart home action"""
        # This would be called by the action executor
        return await self.handle_command("command", {"device": [params.get("device", "")], "action": [action]}, params)
    
    async def shutdown(self):
        """Shutdown smart home module"""
        logger.info("Smart Home module shutdown complete")