"""
Tests for Automation Module
"""

import pytest
import asyncio
from modules.automation import AutomationModule, DeviceType


class TestAutomationModule:
    """Test automation module functionality"""
    
    @pytest.fixture
    def automation(self):
        """Create automation module instance"""
        return AutomationModule()
    
    def test_device_registration(self, automation):
        """Test device registration"""
        automation.controller.register_device(
            "light_001",
            "Test Light",
            DeviceType.LIGHT,
            "test_room"
        )
        
        assert "light_001" in automation.controller.devices
        device = automation.controller.devices["light_001"]
        assert device.name == "Test Light"
        assert device.device_type == DeviceType.LIGHT
    
    @pytest.mark.asyncio
    async def test_light_control(self, automation):
        """Test light control"""
        # Register device
        automation.controller.register_device(
            "light_001",
            "Test Light",
            DeviceType.LIGHT,
            "test_room"
        )
        
        # Turn on
        success = await automation.controller.control_light("light_001", True, brightness=80)
        assert success
        
        device = automation.controller.devices["light_001"]
        assert device.state["on"] == True
        assert device.state["brightness"] == 80
    
    @pytest.mark.asyncio
    async def test_scene_activation(self, automation):
        """Test scene activation"""
        # Register test device
        automation.controller.register_device(
            "light_001",
            "Living Room Light",
            DeviceType.LIGHT,
            "living_room"
        )
        
        # Activate good morning scene
        success = await automation.scene_manager.activate_scene("good_morning")
        assert success
    
    def test_device_location_filter(self, automation):
        """Test getting devices by location"""
        automation.controller.register_device(
            "light_001", "Light 1", DeviceType.LIGHT, "living_room"
        )
        automation.controller.register_device(
            "light_002", "Light 2", DeviceType.LIGHT, "bedroom"
        )
        automation.controller.register_device(
            "light_003", "Light 3", DeviceType.LIGHT, "living_room"
        )
        
        living_room_devices = automation.controller.get_devices_by_location("living_room")
        assert len(living_room_devices) == 2
    
    @pytest.mark.asyncio
    async def test_automation_status(self, automation):
        """Test getting automation status"""
        status = await automation.get_status()
        
        assert "devices" in status
        assert "scenes" in status
        assert isinstance(status["devices"], int)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
