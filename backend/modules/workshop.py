"""
Workshop Module
Handles 3D printing, CNC control, and workshop automation
"""

import asyncio
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
import json

logger = logging.getLogger(__name__)

class WorkshopModule:
    """Workshop automation and equipment control module"""
    
    def __init__(self):
        self.printers = {}
        self.cnc_machines = {}
        self.print_queue = []
        self.active_jobs = []
        self.inventory = {}
        self.designs = {}
        
    async def initialize(self):
        """Initialize workshop module"""
        try:
            # Load workshop configuration
            await self._load_workshop_config()
            
            # Initialize equipment
            await self._initialize_equipment()
            
            logger.info("✅ Workshop module initialized")
        
        except Exception as e:
            logger.error(f"❌ Failed to initialize Workshop module: {e}")
    
    async def _load_workshop_config(self):
        """Load workshop configuration"""
        # This would load from configuration files
        self.printers = {
            "printer_1": {
                "name": "Ender 3 Pro",
                "status": "idle",
                "material": "PLA",
                "temperature": {"hotend": 200, "bed": 60},
                "progress": 0
            },
            "printer_2": {
                "name": "Prusa i3 MK3S",
                "status": "idle",
                "material": "PETG",
                "temperature": {"hotend": 240, "bed": 80},
                "progress": 0
            }
        }
        
        self.cnc_machines = {
            "cnc_1": {
                "name": "Shapeoko 3",
                "status": "idle",
                "tool": "1/8\" end mill",
                "workpiece": "MDF",
                "progress": 0
            }
        }
        
        self.inventory = {
            "PLA": {"quantity": 5, "color": "white", "weight": 1.0},
            "PETG": {"quantity": 3, "color": "black", "weight": 1.0},
            "ABS": {"quantity": 2, "color": "blue", "weight": 1.0},
            "MDF": {"quantity": 10, "size": "12x12x0.5", "thickness": 0.5}
        }
    
    async def _initialize_equipment(self):
        """Initialize workshop equipment"""
        # This would connect to actual equipment
        # For now, we'll just mark as initialized
        logger.info("Workshop equipment initialized")
    
    async def handle_command(self, intent: str, entities: Dict[str, List[str]], params: Dict[str, Any]) -> Dict[str, Any]:
        """Handle workshop commands"""
        try:
            if intent == "workshop" or "workshop" in str(entities):
                action = entities.get("action", ["status"])[0].lower()
                
                if action in ["status", "check"]:
                    return await self.get_workshop_status()
                elif action in ["print", "3d print"]:
                    return await self.handle_print_command(params)
                elif action in ["cnc", "cut", "mill"]:
                    return await self.handle_cnc_command(params)
                elif action in ["inventory", "materials"]:
                    return await self.get_inventory()
                elif action in ["design", "model"]:
                    return await self.handle_design_command(params)
                elif action in ["queue", "jobs"]:
                    return await self.get_job_queue()
                else:
                    return {
                        "success": False,
                        "message": f"Unknown workshop action: {action}"
                    }
            
            return {
                "success": False,
                "message": "Not a workshop command"
            }
        
        except Exception as e:
            logger.error(f"Error handling workshop command: {e}")
            return {
                "success": False,
                "message": f"Error handling workshop command: {str(e)}"
            }
    
    async def get_workshop_status(self) -> Dict[str, Any]:
        """Get overall workshop status"""
        return {
            "success": True,
            "printers": self.printers,
            "cnc_machines": self.cnc_machines,
            "active_jobs": len(self.active_jobs),
            "queue_length": len(self.print_queue),
            "inventory_summary": {
                "materials": len([m for m in self.inventory.values() if m.get("quantity", 0) > 0]),
                "low_stock": self._check_low_stock()
            }
        }
    
    async def handle_print_command(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Handle 3D printing commands"""
        action = params.get("action", "start")
        
        if action == "start":
            return await self.start_print_job(params)
        elif action == "stop":
            printer_id = params.get("printer_id", "printer_1")
            return await self.stop_print_job(printer_id)
        elif action == "pause":
            printer_id = params.get("printer_id", "printer_1")
            return await self.pause_print_job(printer_id)
        elif action == "resume":
            printer_id = params.get("printer_id", "printer_1")
            return await self.resume_print_job(printer_id)
        elif action == "status":
            printer_id = params.get("printer_id", "printer_1")
            return await self.get_printer_status(printer_id)
        else:
            return {
                "success": False,
                "message": f"Unknown print action: {action}"
            }
    
    async def start_print_job(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Start a 3D print job"""
        try:
            printer_id = params.get("printer_id", "printer_1")
            file_path = params.get("file_path", "")
            material = params.get("material", "PLA")
            
            if printer_id not in self.printers:
                return {
                    "success": False,
                    "message": f"Printer {printer_id} not found"
                }
            
            if self.printers[printer_id]["status"] != "idle":
                return {
                    "success": False,
                    "message": f"Printer {printer_id} is busy"
                }
            
            # Check material availability
            if material not in self.inventory or self.inventory[material]["quantity"] <= 0:
                return {
                    "success": False,
                    "message": f"Material {material} not available"
                }
            
            # Create print job
            job = {
                "id": f"print_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                "printer_id": printer_id,
                "file_path": file_path,
                "material": material,
                "status": "starting",
                "start_time": datetime.now().isoformat(),
                "estimated_duration": params.get("duration", 120),  # minutes
                "progress": 0
            }
            
            self.active_jobs.append(job)
            self.printers[printer_id]["status"] = "printing"
            self.printers[printer_id]["progress"] = 0
            
            # Start print simulation
            asyncio.create_task(self._simulate_print_job(job))
            
            return {
                "success": True,
                "message": f"Print job started on {printer_id}",
                "job_id": job["id"]
            }
        
        except Exception as e:
            logger.error(f"Error starting print job: {e}")
            return {
                "success": False,
                "message": f"Error starting print job: {str(e)}"
            }
    
    async def _simulate_print_job(self, job: Dict[str, Any]):
        """Simulate print job progress"""
        try:
            duration = job["estimated_duration"]
            printer_id = job["printer_id"]
            
            for progress in range(0, 101, 5):
                if job["status"] == "cancelled":
                    break
                
                job["progress"] = progress
                self.printers[printer_id]["progress"] = progress
                
                if progress == 100:
                    job["status"] = "completed"
                    job["end_time"] = datetime.now().isoformat()
                    self.printers[printer_id]["status"] = "idle"
                    self.printers[printer_id]["progress"] = 0
                    logger.info(f"Print job {job['id']} completed")
                elif job["status"] == "paused":
                    await asyncio.sleep(1)
                    continue
                
                await asyncio.sleep(duration * 0.6 / 20)  # Simulate time passing
        
        except Exception as e:
            logger.error(f"Error simulating print job: {e}")
            job["status"] = "error"
            self.printers[job["printer_id"]]["status"] = "error"
    
    async def stop_print_job(self, printer_id: str) -> Dict[str, Any]:
        """Stop a print job"""
        try:
            if printer_id not in self.printers:
                return {
                    "success": False,
                    "message": f"Printer {printer_id} not found"
                }
            
            # Find active job
            active_job = None
            for job in self.active_jobs:
                if job["printer_id"] == printer_id and job["status"] in ["printing", "paused"]:
                    active_job = job
                    break
            
            if not active_job:
                return {
                    "success": False,
                    "message": f"No active job on printer {printer_id}"
                }
            
            active_job["status"] = "cancelled"
            active_job["end_time"] = datetime.now().isoformat()
            self.printers[printer_id]["status"] = "idle"
            self.printers[printer_id]["progress"] = 0
            
            return {
                "success": True,
                "message": f"Print job stopped on {printer_id}"
            }
        
        except Exception as e:
            logger.error(f"Error stopping print job: {e}")
            return {
                "success": False,
                "message": f"Error stopping print job: {str(e)}"
            }
    
    async def pause_print_job(self, printer_id: str) -> Dict[str, Any]:
        """Pause a print job"""
        try:
            if printer_id not in self.printers:
                return {
                    "success": False,
                    "message": f"Printer {printer_id} not found"
                }
            
            # Find active job
            active_job = None
            for job in self.active_jobs:
                if job["printer_id"] == printer_id and job["status"] == "printing":
                    active_job = job
                    break
            
            if not active_job:
                return {
                    "success": False,
                    "message": f"No active job on printer {printer_id}"
                }
            
            active_job["status"] = "paused"
            self.printers[printer_id]["status"] = "paused"
            
            return {
                "success": True,
                "message": f"Print job paused on {printer_id}"
            }
        
        except Exception as e:
            logger.error(f"Error pausing print job: {e}")
            return {
                "success": False,
                "message": f"Error pausing print job: {str(e)}"
            }
    
    async def resume_print_job(self, printer_id: str) -> Dict[str, Any]:
        """Resume a print job"""
        try:
            if printer_id not in self.printers:
                return {
                    "success": False,
                    "message": f"Printer {printer_id} not found"
                }
            
            # Find paused job
            paused_job = None
            for job in self.active_jobs:
                if job["printer_id"] == printer_id and job["status"] == "paused":
                    paused_job = job
                    break
            
            if not paused_job:
                return {
                    "success": False,
                    "message": f"No paused job on printer {printer_id}"
                }
            
            paused_job["status"] = "printing"
            self.printers[printer_id]["status"] = "printing"
            
            return {
                "success": True,
                "message": f"Print job resumed on {printer_id}"
            }
        
        except Exception as e:
            logger.error(f"Error resuming print job: {e}")
            return {
                "success": False,
                "message": f"Error resuming print job: {str(e)}"
            }
    
    async def get_printer_status(self, printer_id: str) -> Dict[str, Any]:
        """Get printer status"""
        if printer_id not in self.printers:
            return {
                "success": False,
                "message": f"Printer {printer_id} not found"
            }
        
        printer = self.printers[printer_id]
        
        # Find active job
        active_job = None
        for job in self.active_jobs:
            if job["printer_id"] == printer_id and job["status"] in ["printing", "paused"]:
                active_job = job
                break
        
        return {
            "success": True,
            "printer": printer,
            "active_job": active_job
        }
    
    async def handle_cnc_command(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Handle CNC machine commands"""
        action = params.get("action", "status")
        
        if action == "start":
            return await self.start_cnc_job(params)
        elif action == "stop":
            machine_id = params.get("machine_id", "cnc_1")
            return await self.stop_cnc_job(machine_id)
        elif action == "status":
            machine_id = params.get("machine_id", "cnc_1")
            return await self.get_cnc_status(machine_id)
        else:
            return {
                "success": False,
                "message": f"Unknown CNC action: {action}"
            }
    
    async def start_cnc_job(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Start a CNC job"""
        try:
            machine_id = params.get("machine_id", "cnc_1")
            file_path = params.get("file_path", "")
            material = params.get("material", "MDF")
            
            if machine_id not in self.cnc_machines:
                return {
                    "success": False,
                    "message": f"CNC machine {machine_id} not found"
                }
            
            if self.cnc_machines[machine_id]["status"] != "idle":
                return {
                    "success": False,
                    "message": f"CNC machine {machine_id} is busy"
                }
            
            # Create CNC job
            job = {
                "id": f"cnc_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                "machine_id": machine_id,
                "file_path": file_path,
                "material": material,
                "status": "running",
                "start_time": datetime.now().isoformat(),
                "estimated_duration": params.get("duration", 60),  # minutes
                "progress": 0
            }
            
            self.active_jobs.append(job)
            self.cnc_machines[machine_id]["status"] = "running"
            self.cnc_machines[machine_id]["progress"] = 0
            
            # Start CNC simulation
            asyncio.create_task(self._simulate_cnc_job(job))
            
            return {
                "success": True,
                "message": f"CNC job started on {machine_id}",
                "job_id": job["id"]
            }
        
        except Exception as e:
            logger.error(f"Error starting CNC job: {e}")
            return {
                "success": False,
                "message": f"Error starting CNC job: {str(e)}"
            }
    
    async def _simulate_cnc_job(self, job: Dict[str, Any]):
        """Simulate CNC job progress"""
        try:
            duration = job["estimated_duration"]
            machine_id = job["machine_id"]
            
            for progress in range(0, 101, 10):
                if job["status"] == "cancelled":
                    break
                
                job["progress"] = progress
                self.cnc_machines[machine_id]["progress"] = progress
                
                if progress == 100:
                    job["status"] = "completed"
                    job["end_time"] = datetime.now().isoformat()
                    self.cnc_machines[machine_id]["status"] = "idle"
                    self.cnc_machines[machine_id]["progress"] = 0
                    logger.info(f"CNC job {job['id']} completed")
                
                await asyncio.sleep(duration * 0.6 / 10)  # Simulate time passing
        
        except Exception as e:
            logger.error(f"Error simulating CNC job: {e}")
            job["status"] = "error"
            self.cnc_machines[job["machine_id"]]["status"] = "error"
    
    async def stop_cnc_job(self, machine_id: str) -> Dict[str, Any]:
        """Stop a CNC job"""
        try:
            if machine_id not in self.cnc_machines:
                return {
                    "success": False,
                    "message": f"CNC machine {machine_id} not found"
                }
            
            # Find active job
            active_job = None
            for job in self.active_jobs:
                if job["machine_id"] == machine_id and job["status"] == "running":
                    active_job = job
                    break
            
            if not active_job:
                return {
                    "success": False,
                    "message": f"No active job on CNC machine {machine_id}"
                }
            
            active_job["status"] = "cancelled"
            active_job["end_time"] = datetime.now().isoformat()
            self.cnc_machines[machine_id]["status"] = "idle"
            self.cnc_machines[machine_id]["progress"] = 0
            
            return {
                "success": True,
                "message": f"CNC job stopped on {machine_id}"
            }
        
        except Exception as e:
            logger.error(f"Error stopping CNC job: {e}")
            return {
                "success": False,
                "message": f"Error stopping CNC job: {str(e)}"
            }
    
    async def get_cnc_status(self, machine_id: str) -> Dict[str, Any]:
        """Get CNC machine status"""
        if machine_id not in self.cnc_machines:
            return {
                "success": False,
                "message": f"CNC machine {machine_id} not found"
            }
        
        machine = self.cnc_machines[machine_id]
        
        # Find active job
        active_job = None
        for job in self.active_jobs:
            if job["machine_id"] == machine_id and job["status"] == "running":
                active_job = job
                break
        
        return {
            "success": True,
            "machine": machine,
            "active_job": active_job
        }
    
    async def get_inventory(self) -> Dict[str, Any]:
        """Get workshop inventory"""
        return {
            "success": True,
            "inventory": self.inventory,
            "low_stock": self._check_low_stock()
        }
    
    def _check_low_stock(self) -> List[str]:
        """Check for low stock items"""
        low_stock = []
        for material, info in self.inventory.items():
            if info.get("quantity", 0) < 2:  # Less than 2 units
                low_stock.append(material)
        return low_stock
    
    async def handle_design_command(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Handle design/model commands"""
        action = params.get("action", "list")
        
        if action == "list":
            return {
                "success": True,
                "designs": list(self.designs.keys())
            }
        elif action == "create":
            design_name = params.get("name", f"design_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
            self.designs[design_name] = {
                "name": design_name,
                "type": params.get("type", "3d_model"),
                "created": datetime.now().isoformat(),
                "status": "draft"
            }
            return {
                "success": True,
                "message": f"Design {design_name} created"
            }
        else:
            return {
                "success": False,
                "message": f"Unknown design action: {action}"
            }
    
    async def get_job_queue(self) -> Dict[str, Any]:
        """Get job queue status"""
        return {
            "success": True,
            "active_jobs": [job for job in self.active_jobs if job["status"] in ["printing", "running", "paused"]],
            "completed_jobs": [job for job in self.active_jobs if job["status"] == "completed"],
            "failed_jobs": [job for job in self.active_jobs if job["status"] == "error"]
        }
    
    async def get_status(self) -> Dict[str, Any]:
        """Get workshop module status"""
        return {
            "printers_count": len(self.printers),
            "cnc_machines_count": len(self.cnc_machines),
            "active_jobs": len([job for job in self.active_jobs if job["status"] in ["printing", "running", "paused"]]),
            "inventory_items": len(self.inventory),
            "designs_count": len(self.designs)
        }
    
    async def execute_action(self, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a specific workshop action"""
        return await self.handle_command("workshop", {"action": [action]}, params)
    
    async def shutdown(self):
        """Shutdown workshop module"""
        # Stop all active jobs
        for job in self.active_jobs:
            if job["status"] in ["printing", "running", "paused"]:
                job["status"] = "cancelled"
        
        logger.info("Workshop module shutdown complete")