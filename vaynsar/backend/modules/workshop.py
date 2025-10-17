"""
VAYNSAR Workshop Module
Handles laboratory equipment, 3D printing, CNC, and robotic systems
"""

import asyncio
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
import json

logger = logging.getLogger(__name__)

class WorkshopModule:
    """Workshop automation and equipment control system"""
    
    def __init__(self, db_manager):
        self.db_manager = db_manager
        self.is_initialized = False
        self.equipment = {}
        self.robots = {}
        self.active_projects = {}
    
    async def initialize(self):
        """Initialize workshop module"""
        try:
            logger.info("🔧 Initializing Workshop Module...")
            
            # Setup mock equipment
            await self._setup_mock_equipment()
            
            # Setup mock robots (Dum-E, U, Butterfingers)
            await self._setup_mock_robots()
            
            self.is_initialized = True
            logger.info("✅ Workshop Module ready!")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize Workshop Module: {e}")
            self.is_initialized = True
    
    async def _setup_mock_equipment(self):
        """Setup mock workshop equipment"""
        mock_equipment = {
            "3d_printer_1": {
                "name": "Prusa i3 MK3S+",
                "type": "3d_printer",
                "status": "idle",
                "location": "workshop_bench_1",
                "capabilities": ["PLA", "PETG", "ABS"],
                "current_job": None,
                "maintenance_due": False
            },
            "cnc_mill": {
                "name": "Haas VF-2",
                "type": "cnc_mill",
                "status": "offline",
                "location": "workshop_floor",
                "capabilities": ["aluminum", "steel", "plastic"],
                "current_job": None,
                "maintenance_due": True
            },
            "laser_cutter": {
                "name": "Epilog Fusion Pro",
                "type": "laser_cutter",
                "status": "idle",
                "location": "workshop_bench_2",
                "capabilities": ["wood", "acrylic", "cardboard"],
                "current_job": None,
                "maintenance_due": False
            },
            "soldering_station": {
                "name": "Weller WX2021",
                "type": "soldering_station",
                "status": "ready",
                "location": "electronics_bench",
                "capabilities": ["SMD", "through_hole"],
                "current_job": None,
                "maintenance_due": False
            },
            "oscilloscope": {
                "name": "Keysight DSOX3024T",
                "type": "test_equipment",
                "status": "ready",
                "location": "electronics_bench",
                "capabilities": ["4_channel", "200MHz", "digital_analysis"],
                "current_job": None,
                "maintenance_due": False
            }
        }
        
        self.equipment = mock_equipment
        logger.info(f"✅ Setup {len(mock_equipment)} workshop equipment items")
    
    async def _setup_mock_robots(self):
        """Setup mock robotic assistants"""
        mock_robots = {
            "dum_e": {
                "name": "Dum-E",
                "type": "robotic_arm",
                "status": "idle",
                "location": "workshop_center",
                "capabilities": ["pick_place", "tool_change", "assembly"],
                "current_task": None,
                "battery_level": 85,
                "personality": "clumsy_but_helpful"
            },
            "u": {
                "name": "U",
                "type": "robotic_arm", 
                "status": "charging",
                "location": "charging_station",
                "capabilities": ["precision_work", "welding", "painting"],
                "current_task": None,
                "battery_level": 45,
                "personality": "precise_perfectionist"
            },
            "butterfingers": {
                "name": "Butterfingers",
                "type": "mobile_robot",
                "status": "idle",
                "location": "storage_area",
                "capabilities": ["material_transport", "inventory", "cleanup"],
                "current_task": None,
                "battery_level": 92,
                "personality": "accident_prone"
            }
        }
        
        self.robots = mock_robots
        logger.info(f"✅ Setup {len(mock_robots)} robotic assistants")
    
    async def handle_command(self, intent: str, entities: Dict[str, Any], parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Handle workshop-related commands"""
        try:
            if intent == "workshop_status":
                return await self._get_workshop_status()
            elif intent == "control_equipment":
                return await self._control_equipment(entities, parameters)
            elif intent == "start_3d_print":
                return await self._start_3d_print(entities, parameters)
            elif intent == "robot_command":
                return await self._robot_command(entities, parameters)
            elif intent == "check_inventory":
                return await self._check_inventory()
            else:
                return {
                    "success": False,
                    "error": f"Unknown workshop command: {intent}"
                }
                
        except Exception as e:
            logger.error(f"❌ Error handling workshop command: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _get_workshop_status(self) -> Dict[str, Any]:
        """Get overall workshop status"""
        try:
            # Equipment status summary
            equipment_status = {}
            for eq_id, equipment in self.equipment.items():
                status = equipment["status"]
                equipment_status[status] = equipment_status.get(status, 0) + 1
            
            # Robot status summary
            robot_status = {}
            for robot_id, robot in self.robots.items():
                status = robot["status"]
                robot_status[status] = robot_status.get(status, 0) + 1
            
            # Active projects
            active_projects_count = len(self.active_projects)
            
            # Maintenance alerts
            maintenance_needed = [
                eq["name"] for eq in self.equipment.values() 
                if eq.get("maintenance_due", False)
            ]
            
            # Safety status
            safety_status = "all_clear"  # Mock safety status
            
            status_message = f"Workshop Status: {len(self.equipment)} equipment items, {len(self.robots)} robots. "
            
            if maintenance_needed:
                status_message += f"Maintenance needed: {', '.join(maintenance_needed)}. "
            else:
                status_message += "All equipment operational. "
            
            if active_projects_count > 0:
                status_message += f"{active_projects_count} active projects."
            else:
                status_message += "No active projects."
            
            return {
                "success": True,
                "result": {
                    "equipment_status": equipment_status,
                    "robot_status": robot_status,
                    "active_projects": active_projects_count,
                    "maintenance_needed": maintenance_needed,
                    "safety_status": safety_status,
                    "total_equipment": len(self.equipment),
                    "total_robots": len(self.robots),
                    "message": status_message
                }
            }
            
        except Exception as e:
            logger.error(f"❌ Error getting workshop status: {e}")
            return {"success": False, "error": str(e)}
    
    async def _control_equipment(self, entities: Dict[str, Any], parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Control workshop equipment"""
        try:
            equipment_name = parameters.get("equipment") or entities.get("equipment")
            command = parameters.get("command") or entities.get("command", "status")
            
            if not equipment_name:
                return {
                    "success": False,
                    "error": "Equipment name is required"
                }
            
            # Find equipment by name
            equipment = None
            equipment_id = None
            for eq_id, eq in self.equipment.items():
                if equipment_name.lower() in eq["name"].lower() or equipment_name.lower() == eq["type"]:
                    equipment = eq
                    equipment_id = eq_id
                    break
            
            if not equipment:
                return {
                    "success": False,
                    "error": f"Equipment '{equipment_name}' not found"
                }
            
            # Execute command
            if command == "start":
                if equipment["status"] == "idle":
                    equipment["status"] = "running"
                    result_message = f"{equipment['name']} started successfully"
                else:
                    result_message = f"{equipment['name']} is already {equipment['status']}"
            
            elif command == "stop":
                if equipment["status"] == "running":
                    equipment["status"] = "idle"
                    result_message = f"{equipment['name']} stopped successfully"
                else:
                    result_message = f"{equipment['name']} is not running"
            
            elif command == "status":
                result_message = f"{equipment['name']} status: {equipment['status']}"
            
            else:
                return {
                    "success": False,
                    "error": f"Unknown command: {command}"
                }
            
            return {
                "success": True,
                "result": {
                    "equipment": equipment["name"],
                    "command": command,
                    "new_status": equipment["status"],
                    "message": result_message
                }
            }
            
        except Exception as e:
            logger.error(f"❌ Error controlling equipment: {e}")
            return {"success": False, "error": str(e)}
    
    async def _start_3d_print(self, entities: Dict[str, Any], parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Start a 3D printing job"""
        try:
            file_name = parameters.get("file") or entities.get("file", "test_print.gcode")
            material = parameters.get("material") or entities.get("material", "PLA")
            
            # Find available 3D printer
            printer = None
            for eq_id, eq in self.equipment.items():
                if eq["type"] == "3d_printer" and eq["status"] == "idle":
                    printer = eq
                    break
            
            if not printer:
                return {
                    "success": False,
                    "error": "No 3D printers available"
                }
            
            # Check material compatibility
            if material not in printer["capabilities"]:
                return {
                    "success": False,
                    "error": f"Printer does not support {material}. Supported: {', '.join(printer['capabilities'])}"
                }
            
            # Start print job
            printer["status"] = "printing"
            printer["current_job"] = {
                "file": file_name,
                "material": material,
                "start_time": datetime.now().isoformat(),
                "estimated_duration": "2h 30m"  # Mock duration
            }
            
            # Add to active projects
            project_id = f"print_{len(self.active_projects) + 1}"
            self.active_projects[project_id] = {
                "type": "3d_print",
                "equipment": printer["name"],
                "file": file_name,
                "material": material,
                "status": "printing",
                "progress": 0
            }
            
            return {
                "success": True,
                "result": {
                    "printer": printer["name"],
                    "file": file_name,
                    "material": material,
                    "project_id": project_id,
                    "estimated_duration": "2h 30m",
                    "message": f"Started 3D print: {file_name} on {printer['name']} using {material}"
                }
            }
            
        except Exception as e:
            logger.error(f"❌ Error starting 3D print: {e}")
            return {"success": False, "error": str(e)}
    
    async def _robot_command(self, entities: Dict[str, Any], parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Send command to robotic assistant"""
        try:
            robot_name = parameters.get("robot") or entities.get("robot", "dum_e")
            task = parameters.get("task") or entities.get("task", "status")
            
            # Find robot
            robot = None
            for robot_id, r in self.robots.items():
                if robot_name.lower() in r["name"].lower() or robot_name.lower() == robot_id:
                    robot = r
                    break
            
            if not robot:
                return {
                    "success": False,
                    "error": f"Robot '{robot_name}' not found"
                }
            
            # Execute task based on robot personality
            if task == "status":
                message = f"{robot['name']} status: {robot['status']}, battery: {robot['battery_level']}%"
                
                # Add personality-based response
                if robot["personality"] == "clumsy_but_helpful":
                    message += ". Ready to help, sir! *accidentally knocks over a tool*"
                elif robot["personality"] == "precise_perfectionist":
                    message += ". All systems optimal and calibrated to 0.01mm precision."
                elif robot["personality"] == "accident_prone":
                    message += ". Standing by... *bumps into workbench*"
            
            elif task in ["pick_up", "move", "assemble"]:
                if robot["status"] == "idle" and robot["battery_level"] > 20:
                    robot["status"] = "working"
                    robot["current_task"] = task
                    
                    # Personality responses
                    if robot["personality"] == "clumsy_but_helpful":
                        message = f"{robot['name']}: On it, sir! *enthusiastically starts task*"
                    elif robot["personality"] == "precise_perfectionist":
                        message = f"{robot['name']}: Executing {task} with optimal efficiency."
                    elif robot["personality"] == "accident_prone":
                        message = f"{robot['name']}: Attempting {task}... *nervous mechanical sounds*"
                else:
                    message = f"{robot['name']} cannot perform task - status: {robot['status']}, battery: {robot['battery_level']}%"
            
            elif task == "return_home":
                robot["status"] = "idle"
                robot["current_task"] = None
                message = f"{robot['name']} returning to home position"
            
            else:
                return {
                    "success": False,
                    "error": f"Unknown task: {task}"
                }
            
            return {
                "success": True,
                "result": {
                    "robot": robot["name"],
                    "task": task,
                    "status": robot["status"],
                    "battery_level": robot["battery_level"],
                    "message": message
                }
            }
            
        except Exception as e:
            logger.error(f"❌ Error with robot command: {e}")
            return {"success": False, "error": str(e)}
    
    async def _check_inventory(self) -> Dict[str, Any]:
        """Check workshop inventory"""
        try:
            # Mock inventory data
            inventory = {
                "materials": {
                    "PLA_filament": {"quantity": 5, "unit": "kg", "low_stock": False},
                    "PETG_filament": {"quantity": 2, "unit": "kg", "low_stock": True},
                    "aluminum_stock": {"quantity": 10, "unit": "pieces", "low_stock": False},
                    "steel_rod": {"quantity": 3, "unit": "pieces", "low_stock": True},
                    "acrylic_sheet": {"quantity": 8, "unit": "sheets", "low_stock": False}
                },
                "tools": {
                    "end_mills": {"quantity": 15, "unit": "pieces", "low_stock": False},
                    "drill_bits": {"quantity": 25, "unit": "pieces", "low_stock": False},
                    "soldering_tips": {"quantity": 3, "unit": "pieces", "low_stock": True}
                },
                "consumables": {
                    "solder_wire": {"quantity": 2, "unit": "rolls", "low_stock": True},
                    "flux": {"quantity": 1, "unit": "bottle", "low_stock": True},
                    "cutting_oil": {"quantity": 4, "unit": "liters", "low_stock": False}
                }
            }
            
            # Count low stock items
            low_stock_items = []
            for category, items in inventory.items():
                for item, data in items.items():
                    if data["low_stock"]:
                        low_stock_items.append(f"{item} ({data['quantity']} {data['unit']})")
            
            status_message = f"Inventory Status: {len(low_stock_items)} items need restocking. "
            
            if low_stock_items:
                status_message += f"Low stock: {', '.join(low_stock_items[:3])}"
                if len(low_stock_items) > 3:
                    status_message += f" and {len(low_stock_items) - 3} more items."
            else:
                status_message += "All items adequately stocked."
            
            return {
                "success": True,
                "result": {
                    "inventory": inventory,
                    "low_stock_items": low_stock_items,
                    "total_categories": len(inventory),
                    "message": status_message
                }
            }
            
        except Exception as e:
            logger.error(f"❌ Error checking inventory: {e}")
            return {"success": False, "error": str(e)}
    
    async def get_project_status(self, project_id: str = None) -> Dict[str, Any]:
        """Get status of workshop projects"""
        try:
            if project_id:
                if project_id in self.active_projects:
                    return {
                        "success": True,
                        "project": self.active_projects[project_id]
                    }
                else:
                    return {
                        "success": False,
                        "error": f"Project {project_id} not found"
                    }
            else:
                return {
                    "success": True,
                    "active_projects": self.active_projects,
                    "total_projects": len(self.active_projects)
                }
                
        except Exception as e:
            logger.error(f"❌ Error getting project status: {e}")
            return {"success": False, "error": str(e)}
    
    async def get_status(self) -> Dict[str, Any]:
        """Get module status"""
        equipment_online = len([eq for eq in self.equipment.values() if eq["status"] != "offline"])
        robots_active = len([r for r in self.robots.values() if r["status"] in ["idle", "working"]])
        
        return {
            "initialized": self.is_initialized,
            "equipment_online": equipment_online,
            "total_equipment": len(self.equipment),
            "robots_active": robots_active,
            "total_robots": len(self.robots),
            "active_projects": len(self.active_projects)
        }
    
    async def cleanup(self):
        """Cleanup resources"""
        try:
            # Stop all equipment safely
            for equipment in self.equipment.values():
                if equipment["status"] == "running":
                    equipment["status"] = "idle"
            
            # Send robots home
            for robot in self.robots.values():
                robot["status"] = "idle"
                robot["current_task"] = None
            
            logger.info("✅ Workshop Module cleanup completed")
        except Exception as e:
            logger.error(f"❌ Error during Workshop cleanup: {e}")