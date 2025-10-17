"""
Workshop & Laboratory Automation Module for VAYNSAR
3D printing, CNC, robotics, and inventory management
"""

import asyncio
import logging
from typing import Dict, List, Optional, Tuple
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class MachineStatus(Enum):
    """Machine operational status"""
    IDLE = "idle"
    RUNNING = "running"
    PAUSED = "paused"
    ERROR = "error"
    MAINTENANCE = "maintenance"


class Printer3D:
    """
    3D Printer control (OctoPrint integration)
    """
    
    def __init__(
        self,
        printer_id: str,
        name: str,
        octoprint_url: str,
        api_key: str
    ):
        self.printer_id = printer_id
        self.name = name
        self.octoprint_url = octoprint_url
        self.api_key = api_key
        self.status = MachineStatus.IDLE
        self.current_job: Optional[Dict] = None
    
    async def get_status(self) -> Dict:
        """
        Get printer status from OctoPrint
        
        Returns:
            Printer status
        """
        try:
            import aiohttp
            
            headers = {"X-Api-Key": self.api_key}
            url = f"{self.octoprint_url}/api/printer"
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=headers) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        
                        return {
                            "printer_id": self.printer_id,
                            "name": self.name,
                            "state": data.get("state", {}).get("text", "Unknown"),
                            "temperatures": data.get("temperature", {}),
                            "ready": data.get("state", {}).get("flags", {}).get("ready", False)
                        }
        
        except Exception as e:
            logger.error(f"Error getting printer status: {e}")
        
        return {"printer_id": self.printer_id, "error": "Failed to get status"}
    
    async def start_print(self, gcode_file: str) -> bool:
        """
        Start print job
        
        Args:
            gcode_file: Path to G-code file on OctoPrint
            
        Returns:
            Success status
        """
        try:
            import aiohttp
            
            headers = {"X-Api-Key": self.api_key, "Content-Type": "application/json"}
            url = f"{self.octoprint_url}/api/files/local/{gcode_file}"
            
            data = {"command": "select", "print": True}
            
            async with aiohttp.ClientSession() as session:
                async with session.post(url, headers=headers, json=data) as resp:
                    if resp.status == 204:
                        logger.info(f"Print started: {gcode_file}")
                        self.status = MachineStatus.RUNNING
                        return True
        
        except Exception as e:
            logger.error(f"Error starting print: {e}")
        
        return False
    
    async def pause_print(self) -> bool:
        """Pause current print"""
        try:
            import aiohttp
            
            headers = {"X-Api-Key": self.api_key, "Content-Type": "application/json"}
            url = f"{self.octoprint_url}/api/job"
            
            data = {"command": "pause", "action": "pause"}
            
            async with aiohttp.ClientSession() as session:
                async with session.post(url, headers=headers, json=data) as resp:
                    if resp.status == 204:
                        self.status = MachineStatus.PAUSED
                        return True
        
        except Exception as e:
            logger.error(f"Error pausing print: {e}")
        
        return False
    
    async def cancel_print(self) -> bool:
        """Cancel current print"""
        try:
            import aiohttp
            
            headers = {"X-Api-Key": self.api_key, "Content-Type": "application/json"}
            url = f"{self.octoprint_url}/api/job"
            
            data = {"command": "cancel"}
            
            async with aiohttp.ClientSession() as session:
                async with session.post(url, headers=headers, json=data) as resp:
                    if resp.status == 204:
                        self.status = MachineStatus.IDLE
                        return True
        
        except Exception as e:
            logger.error(f"Error cancelling print: {e}")
        
        return False


class CNCMachine:
    """
    CNC machine control (GRBL controller)
    """
    
    def __init__(
        self,
        machine_id: str,
        name: str,
        serial_port: str,
        baud_rate: int = 115200
    ):
        self.machine_id = machine_id
        self.name = name
        self.serial_port = serial_port
        self.baud_rate = baud_rate
        self.status = MachineStatus.IDLE
        self.connection = None
    
    async def connect(self) -> bool:
        """Connect to CNC controller"""
        try:
            import serial
            
            self.connection = serial.Serial(
                self.serial_port,
                self.baud_rate,
                timeout=1
            )
            
            logger.info(f"Connected to CNC: {self.name}")
            return True
        
        except Exception as e:
            logger.error(f"Error connecting to CNC: {e}")
            return False
    
    async def send_gcode(self, gcode_line: str) -> str:
        """
        Send G-code command to CNC
        
        Args:
            gcode_line: G-code command
            
        Returns:
            Response from controller
        """
        if not self.connection:
            await self.connect()
        
        try:
            self.connection.write(f"{gcode_line}\n".encode())
            response = self.connection.readline().decode().strip()
            logger.debug(f"CNC response: {response}")
            return response
        
        except Exception as e:
            logger.error(f"Error sending G-code: {e}")
            return ""
    
    async def home_machine(self):
        """Home all axes"""
        logger.info("Homing CNC machine...")
        await self.send_gcode("$H")
    
    async def get_position(self) -> Tuple[float, float, float]:
        """Get current position"""
        response = await self.send_gcode("?")
        # Parse position from response
        # Format: <Idle|MPos:0.000,0.000,0.000|...>
        return (0.0, 0.0, 0.0)  # Placeholder


class RoboticArm:
    """
    Robotic arm control (ROS integration)
    """
    
    def __init__(
        self,
        arm_id: str,
        name: str,
        dof: int = 6  # Degrees of freedom
    ):
        self.arm_id = arm_id
        self.name = name
        self.dof = dof
        self.status = MachineStatus.IDLE
        self.current_position = [0.0] * dof
        self.tools: Dict[str, Dict] = {}
    
    def add_tool(self, tool_id: str, tool_name: str, offset: List[float]):
        """Add tool to arm"""
        self.tools[tool_id] = {
            "name": tool_name,
            "offset": offset
        }
        logger.info(f"Tool added to {self.name}: {tool_name}")
    
    async def move_to_position(
        self,
        position: List[float],
        speed: float = 1.0
    ) -> bool:
        """
        Move arm to position
        
        Args:
            position: Joint angles or cartesian coordinates
            speed: Movement speed (0.0-1.0)
            
        Returns:
            Success status
        """
        if len(position) != self.dof:
            logger.error(f"Invalid position: expected {self.dof} values")
            return False
        
        logger.info(f"Moving {self.name} to position: {position}")
        
        # In production, integrate with ROS
        # Example: rospy.ServiceProxy('/move_group/...')
        
        self.current_position = position
        return True
    
    async def pick_object(self, x: float, y: float, z: float) -> bool:
        """Pick object at coordinates"""
        logger.info(f"Picking object at ({x}, {y}, {z})")
        
        # Move to position
        await self.move_to_position([x, y, z, 0, 0, 0])
        
        # Close gripper
        await self.close_gripper()
        
        return True
    
    async def place_object(self, x: float, y: float, z: float) -> bool:
        """Place object at coordinates"""
        logger.info(f"Placing object at ({x}, {y}, {z})")
        
        await self.move_to_position([x, y, z, 0, 0, 0])
        await self.open_gripper()
        
        return True
    
    async def open_gripper(self):
        """Open gripper"""
        logger.debug("Opening gripper")
    
    async def close_gripper(self):
        """Close gripper"""
        logger.debug("Closing gripper")


class InventoryManager:
    """
    Parts and materials inventory management
    """
    
    def __init__(self):
        self.inventory: Dict[str, Dict] = {}
        self.low_stock_threshold = 5
    
    def add_item(
        self,
        item_id: str,
        name: str,
        category: str,
        quantity: int,
        location: str,
        reorder_point: int = 5
    ):
        """
        Add item to inventory
        
        Args:
            item_id: Unique item ID
            name: Item name
            category: Category (electronics, hardware, materials, etc.)
            quantity: Current quantity
            location: Storage location
            reorder_point: Minimum quantity before reorder
        """
        self.inventory[item_id] = {
            "name": name,
            "category": category,
            "quantity": quantity,
            "location": location,
            "reorder_point": reorder_point,
            "last_updated": datetime.now().isoformat()
        }
        
        logger.info(f"Item added to inventory: {name}")
    
    def update_quantity(self, item_id: str, change: int):
        """
        Update item quantity
        
        Args:
            item_id: Item to update
            change: Quantity change (positive or negative)
        """
        if item_id not in self.inventory:
            logger.error(f"Item not found: {item_id}")
            return
        
        item = self.inventory[item_id]
        item["quantity"] += change
        item["last_updated"] = datetime.now().isoformat()
        
        logger.info(f"Updated {item['name']}: {item['quantity']} units")
        
        # Check if reorder needed
        if item["quantity"] <= item["reorder_point"]:
            logger.warning(f"Low stock alert: {item['name']} ({item['quantity']} units)")
    
    def get_low_stock_items(self) -> List[Dict]:
        """Get list of low stock items"""
        low_stock = []
        
        for item_id, item in self.inventory.items():
            if item["quantity"] <= item["reorder_point"]:
                low_stock.append({
                    "id": item_id,
                    **item
                })
        
        return low_stock
    
    def search_items(self, query: str) -> List[Dict]:
        """Search inventory"""
        results = []
        query_lower = query.lower()
        
        for item_id, item in self.inventory.items():
            if (query_lower in item["name"].lower() or
                query_lower in item["category"].lower()):
                results.append({
                    "id": item_id,
                    **item
                })
        
        return results
    
    def get_inventory_by_category(self, category: str) -> List[Dict]:
        """Get all items in category"""
        return [
            {"id": item_id, **item}
            for item_id, item in self.inventory.items()
            if item["category"] == category
        ]


class ProjectManager:
    """
    Manage workshop projects
    """
    
    def __init__(self):
        self.projects: Dict[str, Dict] = {}
    
    def create_project(
        self,
        project_id: str,
        name: str,
        description: str,
        materials_needed: List[str]
    ):
        """Create new project"""
        self.projects[project_id] = {
            "name": name,
            "description": description,
            "materials_needed": materials_needed,
            "status": "planning",
            "created": datetime.now().isoformat(),
            "tasks": [],
            "files": []
        }
        
        logger.info(f"Project created: {name}")
    
    def add_task(self, project_id: str, task: str):
        """Add task to project"""
        if project_id in self.projects:
            self.projects[project_id]["tasks"].append({
                "description": task,
                "completed": False,
                "created": datetime.now().isoformat()
            })
    
    def add_file(self, project_id: str, file_path: str, file_type: str):
        """Add file to project"""
        if project_id in self.projects:
            self.projects[project_id]["files"].append({
                "path": file_path,
                "type": file_type,  # CAD, gcode, documentation
                "added": datetime.now().isoformat()
            })


class WorkshopModule:
    """
    Main workshop automation module
    """
    
    def __init__(self):
        self.printers: Dict[str, Printer3D] = {}
        self.cnc_machines: Dict[str, CNCMachine] = {}
        self.robotic_arms: Dict[str, RoboticArm] = {}
        self.inventory = InventoryManager()
        self.projects = ProjectManager()
    
    def add_printer(
        self,
        printer_id: str,
        name: str,
        octoprint_url: str,
        api_key: str
    ):
        """Add 3D printer"""
        printer = Printer3D(printer_id, name, octoprint_url, api_key)
        self.printers[printer_id] = printer
        logger.info(f"3D Printer added: {name}")
    
    def add_cnc(
        self,
        machine_id: str,
        name: str,
        serial_port: str
    ):
        """Add CNC machine"""
        cnc = CNCMachine(machine_id, name, serial_port)
        self.cnc_machines[machine_id] = cnc
        logger.info(f"CNC machine added: {name}")
    
    def add_robot(
        self,
        arm_id: str,
        name: str,
        dof: int = 6
    ):
        """Add robotic arm"""
        arm = RoboticArm(arm_id, name, dof)
        self.robotic_arms[arm_id] = arm
        logger.info(f"Robotic arm added: {name}")
    
    async def get_workshop_status(self) -> Dict:
        """Get status of all workshop equipment"""
        printer_status = []
        for printer_id, printer in self.printers.items():
            status = await printer.get_status()
            printer_status.append(status)
        
        return {
            "printers": printer_status,
            "cnc_machines": [
                {
                    "id": m.machine_id,
                    "name": m.name,
                    "status": m.status.value
                }
                for m in self.cnc_machines.values()
            ],
            "robotic_arms": [
                {
                    "id": a.arm_id,
                    "name": a.name,
                    "status": a.status.value
                }
                for a in self.robotic_arms.values()
            ],
            "low_stock_items": self.inventory.get_low_stock_items()
        }


if __name__ == "__main__":
    # Test workshop module
    async def test_workshop():
        workshop = WorkshopModule()
        
        # Add equipment
        workshop.add_printer(
            "printer_001",
            "Prusa i3 MK3",
            "http://octopi.local",
            "your_api_key"
        )
        
        workshop.add_robot("robot_001", "Dum-E", dof=6)
        
        # Add inventory items
        workshop.inventory.add_item(
            "part_001",
            "M3 Screws",
            "hardware",
            50,
            "Drawer A1",
            reorder_point=10
        )
        
        # Get status
        status = await workshop.get_workshop_status()
        print(json.dumps(status, indent=2))
    
    asyncio.run(test_workshop())
