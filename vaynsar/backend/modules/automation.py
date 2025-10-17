"""
Home Automation Module for VAYNSAR
Smart home control and automation routines
"""

import asyncio
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime, time
from enum import Enum

logger = logging.getLogger(__name__)


class DeviceType(Enum):
    """Types of smart home devices"""
    LIGHT = "light"
    LOCK = "lock"
    THERMOSTAT = "thermostat"
    SPEAKER = "speaker"
    CAMERA = "camera"
    SWITCH = "switch"
    SENSOR = "sensor"
    BLIND = "blind"
    FAN = "fan"


class Device:
    """Smart home device representation"""
    
    def __init__(
        self,
        device_id: str,
        name: str,
        device_type: DeviceType,
        location: str,
        state: Dict = None
    ):
        self.device_id = device_id
        self.name = name
        self.device_type = device_type
        self.location = location
        self.state = state or {}
        self.available = True
    
    def to_dict(self):
        return {
            "id": self.device_id,
            "name": self.name,
            "type": self.device_type.value,
            "location": self.location,
            "state": self.state,
            "available": self.available
        }


class SmartHomeController:
    """
    Smart home device controller
    Integrates with Home Assistant or direct device control
    """
    
    def __init__(self, home_assistant_url: Optional[str] = None):
        """
        Initialize controller
        
        Args:
            home_assistant_url: Home Assistant API URL
        """
        self.devices: Dict[str, Device] = {}
        self.ha_url = home_assistant_url
        self.ha_token = None
    
    def register_device(
        self,
        device_id: str,
        name: str,
        device_type: DeviceType,
        location: str
    ):
        """
        Register new device
        
        Args:
            device_id: Unique device identifier
            name: Friendly device name
            device_type: Type of device
            location: Physical location
        """
        device = Device(device_id, name, device_type, location)
        self.devices[device_id] = device
        logger.info(f"Device registered: {name} ({device_type.value}) in {location}")
    
    async def control_light(
        self,
        device_id: str,
        state: bool,
        brightness: Optional[int] = None,
        color: Optional[tuple] = None
    ) -> bool:
        """
        Control light device
        
        Args:
            device_id: Device to control
            state: On/Off
            brightness: Brightness level (0-100)
            color: RGB color tuple
            
        Returns:
            Success status
        """
        if device_id not in self.devices:
            logger.error(f"Device not found: {device_id}")
            return False
        
        device = self.devices[device_id]
        
        if device.device_type != DeviceType.LIGHT:
            logger.error(f"Device {device_id} is not a light")
            return False
        
        # Update device state
        device.state["on"] = state
        if brightness is not None:
            device.state["brightness"] = brightness
        if color is not None:
            device.state["color"] = color
        
        logger.info(f"Light {device.name}: {'ON' if state else 'OFF'}")
        
        # Send command to Home Assistant if configured
        if self.ha_url:
            await self._send_ha_command(device_id, "light", device.state)
        
        return True
    
    async def control_lock(self, device_id: str, lock: bool) -> bool:
        """
        Control door lock
        
        Args:
            device_id: Lock device ID
            lock: True to lock, False to unlock
            
        Returns:
            Success status
        """
        if device_id not in self.devices:
            return False
        
        device = self.devices[device_id]
        device.state["locked"] = lock
        
        logger.info(f"Lock {device.name}: {'LOCKED' if lock else 'UNLOCKED'}")
        
        if self.ha_url:
            await self._send_ha_command(device_id, "lock", device.state)
        
        return True
    
    async def set_thermostat(
        self,
        device_id: str,
        temperature: float,
        mode: str = "heat"
    ) -> bool:
        """
        Set thermostat temperature
        
        Args:
            device_id: Thermostat device ID
            temperature: Target temperature
            mode: heat, cool, auto
            
        Returns:
            Success status
        """
        if device_id not in self.devices:
            return False
        
        device = self.devices[device_id]
        device.state["temperature"] = temperature
        device.state["mode"] = mode
        
        logger.info(f"Thermostat {device.name}: {temperature}°F ({mode} mode)")
        
        if self.ha_url:
            await self._send_ha_command(device_id, "climate", device.state)
        
        return True
    
    async def control_blinds(self, device_id: str, position: int) -> bool:
        """
        Control window blinds
        
        Args:
            device_id: Blind device ID
            position: Position 0-100 (0=closed, 100=open)
            
        Returns:
            Success status
        """
        if device_id not in self.devices:
            return False
        
        device = self.devices[device_id]
        device.state["position"] = position
        
        logger.info(f"Blinds {device.name}: {position}% open")
        
        if self.ha_url:
            await self._send_ha_command(device_id, "cover", device.state)
        
        return True
    
    async def _send_ha_command(self, device_id: str, domain: str, state: Dict):
        """
        Send command to Home Assistant
        
        Args:
            device_id: Device ID
            domain: HA domain (light, lock, climate, etc.)
            state: State to set
        """
        if not self.ha_url or not self.ha_token:
            return
        
        try:
            import aiohttp
            
            url = f"{self.ha_url}/api/services/{domain}/turn_on"
            headers = {
                "Authorization": f"Bearer {self.ha_token}",
                "Content-Type": "application/json"
            }
            data = {
                "entity_id": device_id,
                **state
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(url, headers=headers, json=data) as resp:
                    if resp.status == 200:
                        logger.debug(f"HA command sent: {device_id}")
                    else:
                        logger.error(f"HA command failed: {resp.status}")
        
        except Exception as e:
            logger.error(f"Error sending HA command: {e}")
    
    async def get_device_state(self, device_id: str) -> Optional[Dict]:
        """Get current device state"""
        if device_id in self.devices:
            return self.devices[device_id].to_dict()
        return None
    
    def get_devices_by_location(self, location: str) -> List[Device]:
        """Get all devices in specific location"""
        return [d for d in self.devices.values() if d.location == location]
    
    def get_devices_by_type(self, device_type: DeviceType) -> List[Device]:
        """Get all devices of specific type"""
        return [d for d in self.devices.values() if d.device_type == device_type]


class Scene:
    """Smart home scene (collection of device states)"""
    
    def __init__(self, name: str, description: str = ""):
        self.name = name
        self.description = description
        self.actions: List[Dict] = []
    
    def add_action(
        self,
        device_id: str,
        action: str,
        params: Dict
    ):
        """Add action to scene"""
        self.actions.append({
            "device_id": device_id,
            "action": action,
            "params": params
        })


class SceneManager:
    """
    Manage and execute smart home scenes
    """
    
    def __init__(self, controller: SmartHomeController):
        self.controller = controller
        self.scenes: Dict[str, Scene] = {}
        
        # Create default scenes
        self._create_default_scenes()
    
    def _create_default_scenes(self):
        """Create common scenes"""
        
        # Good morning scene
        morning = Scene("good_morning", "Morning routine")
        morning.add_action("blinds_bedroom", "open", {"position": 100})
        morning.add_action("light_kitchen", "turn_on", {"brightness": 80})
        morning.add_action("thermostat_main", "set", {"temperature": 72})
        self.scenes["good_morning"] = morning
        
        # Good night scene
        night = Scene("good_night", "Night routine")
        night.add_action("light_all", "turn_off", {})
        night.add_action("lock_all", "lock", {})
        night.add_action("thermostat_main", "set", {"temperature": 68})
        self.scenes["good_night"] = night
        
        # Away scene
        away = Scene("away", "Leaving home")
        away.add_action("light_all", "turn_off", {})
        away.add_action("lock_all", "lock", {})
        away.add_action("thermostat_main", "set", {"mode": "away"})
        self.scenes["away"] = away
        
        # Movie scene
        movie = Scene("movie", "Movie time")
        movie.add_action("light_living_room", "turn_on", {"brightness": 20})
        movie.add_action("blinds_living_room", "close", {"position": 0})
        self.scenes["movie"] = movie
        
        logger.info(f"Created {len(self.scenes)} default scenes")
    
    async def activate_scene(self, scene_name: str) -> bool:
        """
        Activate scene
        
        Args:
            scene_name: Name of scene to activate
            
        Returns:
            Success status
        """
        if scene_name not in self.scenes:
            logger.error(f"Scene not found: {scene_name}")
            return False
        
        scene = self.scenes[scene_name]
        logger.info(f"Activating scene: {scene.name}")
        
        # Execute all actions
        for action in scene.actions:
            device_id = action["device_id"]
            
            # Handle special device IDs (all, room-specific)
            if "_all" in device_id:
                device_type = device_id.split("_")[0]
                devices = self._get_devices_by_type_name(device_type)
            else:
                devices = [device_id]
            
            for dev_id in devices:
                if action["action"] == "turn_on":
                    if dev_id in self.controller.devices:
                        device = self.controller.devices[dev_id]
                        if device.device_type == DeviceType.LIGHT:
                            await self.controller.control_light(dev_id, True, **action["params"])
                
                elif action["action"] == "turn_off":
                    if dev_id in self.controller.devices:
                        device = self.controller.devices[dev_id]
                        if device.device_type == DeviceType.LIGHT:
                            await self.controller.control_light(dev_id, False)
                
                elif action["action"] == "lock":
                    await self.controller.control_lock(dev_id, True)
                
                elif action["action"] == "open":
                    await self.controller.control_blinds(dev_id, action["params"].get("position", 100))
                
                elif action["action"] == "close":
                    await self.controller.control_blinds(dev_id, action["params"].get("position", 0))
                
                elif action["action"] == "set":
                    if dev_id in self.controller.devices:
                        device = self.controller.devices[dev_id]
                        if device.device_type == DeviceType.THERMOSTAT:
                            await self.controller.set_thermostat(dev_id, **action["params"])
        
        return True
    
    def _get_devices_by_type_name(self, type_name: str) -> List[str]:
        """Get device IDs by type name"""
        type_map = {
            "light": DeviceType.LIGHT,
            "lock": DeviceType.LOCK,
            "blind": DeviceType.BLIND
        }
        
        if type_name in type_map:
            devices = self.controller.get_devices_by_type(type_map[type_name])
            return [d.device_id for d in devices]
        
        return []
    
    def create_scene(self, scene: Scene):
        """Add custom scene"""
        self.scenes[scene.name] = scene
        logger.info(f"Scene created: {scene.name}")


class AutomationRule:
    """Automation rule for triggering actions"""
    
    def __init__(
        self,
        rule_id: str,
        trigger: Dict,
        conditions: List[Dict],
        actions: List[Dict]
    ):
        self.rule_id = rule_id
        self.trigger = trigger
        self.conditions = conditions
        self.actions = actions
        self.enabled = True


class AutomationEngine:
    """
    Automation engine for time-based and event-based automation
    """
    
    def __init__(self, controller: SmartHomeController):
        self.controller = controller
        self.rules: Dict[str, AutomationRule] = {}
        self.schedules: Dict[str, Dict] = {}
    
    def add_schedule(
        self,
        name: str,
        time_trigger: time,
        action: str,
        params: Dict
    ):
        """
        Add scheduled automation
        
        Args:
            name: Schedule name
            time_trigger: Time to trigger
            action: Action to perform
            params: Action parameters
        """
        self.schedules[name] = {
            "time": time_trigger,
            "action": action,
            "params": params,
            "last_run": None
        }
        logger.info(f"Schedule added: {name} at {time_trigger}")
    
    async def check_schedules(self):
        """Check and execute scheduled automations"""
        now = datetime.now().time()
        
        for name, schedule in self.schedules.items():
            trigger_time = schedule["time"]
            
            # Check if time matches (within 1 minute)
            if (now.hour == trigger_time.hour and 
                now.minute == trigger_time.minute):
                
                # Check if already ran today
                last_run = schedule.get("last_run")
                if last_run and last_run.date() == datetime.now().date():
                    continue
                
                logger.info(f"Executing schedule: {name}")
                
                # Execute action
                # Implementation depends on action type
                
                schedule["last_run"] = datetime.now()


class AutomationModule:
    """
    Main automation module
    """
    
    def __init__(self, home_assistant_url: Optional[str] = None):
        self.controller = SmartHomeController(home_assistant_url)
        self.scene_manager = SceneManager(self.controller)
        self.automation_engine = AutomationEngine(self.controller)
    
    async def execute_command(self, command: str, entities: Dict) -> str:
        """
        Execute natural language command
        
        Args:
            command: Natural language command
            entities: Extracted entities
            
        Returns:
            Response message
        """
        command_lower = command.lower()
        
        # Light control
        if "light" in entities.get("devices", []):
            location = entities.get("locations", [""])[0]
            
            if "turn on" in command_lower or "on" in command_lower:
                # Find lights in location
                devices = self.controller.get_devices_by_location(location)
                lights = [d for d in devices if d.device_type == DeviceType.LIGHT]
                
                for light in lights:
                    await self.controller.control_light(light.device_id, True)
                
                return f"Turned on {len(lights)} light(s) in {location}"
            
            elif "turn off" in command_lower or "off" in command_lower:
                devices = self.controller.get_devices_by_location(location)
                lights = [d for d in devices if d.device_type == DeviceType.LIGHT]
                
                for light in lights:
                    await self.controller.control_light(light.device_id, False)
                
                return f"Turned off {len(lights)} light(s) in {location}"
        
        # Scene activation
        for scene_name in self.scene_manager.scenes:
            if scene_name.replace("_", " ") in command_lower:
                await self.scene_manager.activate_scene(scene_name)
                return f"Activated {scene_name} scene"
        
        return "Command executed"
    
    async def get_status(self) -> Dict:
        """Get automation system status"""
        return {
            "devices": len(self.controller.devices),
            "scenes": len(self.scene_manager.scenes),
            "automations": len(self.automation_engine.rules),
            "schedules": len(self.automation_engine.schedules)
        }


if __name__ == "__main__":
    # Test automation
    async def test_automation():
        automation = AutomationModule()
        
        # Register devices
        automation.controller.register_device(
            "light_001", "Living Room Light", DeviceType.LIGHT, "living_room"
        )
        automation.controller.register_device(
            "lock_001", "Front Door Lock", DeviceType.LOCK, "entrance"
        )
        
        # Control devices
        await automation.controller.control_light("light_001", True, brightness=80)
        await automation.controller.control_lock("lock_001", True)
        
        # Activate scene
        await automation.scene_manager.activate_scene("good_morning")
        
        # Get status
        status = await automation.get_status()
        print(f"Automation status: {status}")
    
    asyncio.run(test_automation())
