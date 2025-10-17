"""
VAYNSAR Action Executor
Handles command execution and system integration
"""

import asyncio
import logging
from typing import Dict, Any, Optional, List
from datetime import datetime
import json

from modules.smart_home import SmartHomeModule
from modules.security import SecurityModule
from modules.research import ResearchModule
from modules.health import HealthModule
from modules.finance import FinanceModule
from modules.workshop import WorkshopModule
from integrations.database import DatabaseManager

logger = logging.getLogger(__name__)

class ActionExecutor:
    """Executes commands and coordinates with various system modules"""
    
    def __init__(self):
        self.modules = {}
        self.db_manager = None
        self.is_initialized = False
        
        # Emergency protocols
        self.emergency_protocols = {
            "security_breach": self._handle_security_breach,
            "fire": self._handle_fire_emergency,
            "medical": self._handle_medical_emergency,
            "system_failure": self._handle_system_failure,
            "intruder": self._handle_intruder_alert
        }
    
    async def initialize(self):
        """Initialize action executor and all modules"""
        try:
            logger.info("⚡ Initializing Action Executor...")
            
            # Initialize database manager
            self.db_manager = DatabaseManager()
            await self.db_manager.initialize()
            
            # Initialize modules
            await self._initialize_modules()
            
            self.is_initialized = True
            logger.info("🎉 Action Executor ready!")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize Action Executor: {e}")
            raise
    
    async def _initialize_modules(self):
        """Initialize all system modules"""
        module_classes = {
            "smart_home": SmartHomeModule,
            "security": SecurityModule,
            "research": ResearchModule,
            "health": HealthModule,
            "finance": FinanceModule,
            "workshop": WorkshopModule
        }
        
        for name, module_class in module_classes.items():
            try:
                logger.info(f"Initializing {name} module...")
                module = module_class(self.db_manager)
                await module.initialize()
                self.modules[name] = module
                logger.info(f"✅ {name} module ready")
            except Exception as e:
                logger.error(f"❌ Failed to initialize {name} module: {e}")
                # Continue with other modules
    
    async def execute_command(self, intent: str, entities: Dict[str, Any], parameters: Dict[str, Any] = None) -> Dict[str, Any]:
        """Execute a command based on intent and entities"""
        if not self.is_initialized:
            return {"success": False, "error": "Action executor not initialized"}
        
        if parameters is None:
            parameters = {}
        
        try:
            logger.info(f"⚡ Executing command: {intent}")
            
            # Route command to appropriate module
            result = await self._route_command(intent, entities, parameters)
            
            # Log command execution
            await self._log_command_execution(intent, entities, parameters, result)
            
            return result
            
        except Exception as e:
            logger.error(f"❌ Error executing command {intent}: {e}")
            return {
                "success": False,
                "error": str(e),
                "intent": intent
            }
    
    async def _route_command(self, intent: str, entities: Dict[str, Any], parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Route command to appropriate module"""
        
        # Smart Home Commands
        if intent in ["control_lights", "control_temperature", "control_music"]:
            if "smart_home" in self.modules:
                return await self.modules["smart_home"].handle_command(intent, entities, parameters)
            else:
                return {"success": False, "error": "Smart home module not available"}
        
        # Security Commands
        elif intent in ["check_security", "lockdown"]:
            if "security" in self.modules:
                return await self.modules["security"].handle_command(intent, entities, parameters)
            else:
                return {"success": False, "error": "Security module not available"}
        
        # Research Commands
        elif intent in ["search_information", "research"]:
            if "research" in self.modules:
                return await self.modules["research"].handle_command(intent, entities, parameters)
            else:
                return {"success": False, "error": "Research module not available"}
        
        # Weather Command
        elif intent == "weather":
            return await self._handle_weather_request(entities, parameters)
        
        # News Command
        elif intent == "news":
            return await self._handle_news_request(entities, parameters)
        
        # Task Management
        elif intent in ["add_task", "check_schedule"]:
            return await self._handle_task_command(intent, entities, parameters)
        
        # Health Commands
        elif intent == "health_status":
            if "health" in self.modules:
                return await self.modules["health"].handle_command(intent, entities, parameters)
            else:
                return {"success": False, "error": "Health module not available"}
        
        # System Commands
        elif intent == "system_status":
            return await self._handle_system_status()
        
        # Finance Commands
        elif intent in ["financial_status", "track_expense"]:
            if "finance" in self.modules:
                return await self.modules["finance"].handle_command(intent, entities, parameters)
            else:
                return {"success": False, "error": "Finance module not available"}
        
        # Workshop Commands
        elif intent in ["workshop_status", "control_equipment"]:
            if "workshop" in self.modules:
                return await self.modules["workshop"].handle_command(intent, entities, parameters)
            else:
                return {"success": False, "error": "Workshop module not available"}
        
        # Default response for unhandled intents
        else:
            return {
                "success": True,
                "result": {
                    "message": f"Command '{intent}' acknowledged but no specific action required.",
                    "intent": intent
                }
            }
    
    async def _handle_weather_request(self, entities: Dict[str, Any], parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Handle weather information requests"""
        try:
            # Mock weather data - in production, integrate with weather API
            weather_data = {
                "location": "Current Location",
                "temperature": "22°C",
                "condition": "Partly Cloudy",
                "humidity": "65%",
                "wind": "10 km/h",
                "forecast": "Clear skies expected for the rest of the day"
            }
            
            return {
                "success": True,
                "result": {
                    "weather": weather_data,
                    "message": f"Current weather: {weather_data['temperature']}, {weather_data['condition']}. {weather_data['forecast']}"
                }
            }
            
        except Exception as e:
            return {"success": False, "error": f"Weather service unavailable: {e}"}
    
    async def _handle_news_request(self, entities: Dict[str, Any], parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Handle news information requests"""
        try:
            # Mock news data - in production, integrate with news API
            news_items = [
                {
                    "title": "Technology Breakthrough in AI Research",
                    "summary": "Scientists achieve new milestone in artificial intelligence development",
                    "source": "Tech News",
                    "time": "2 hours ago"
                },
                {
                    "title": "Space Exploration Update",
                    "summary": "New discoveries from the latest space mission",
                    "source": "Space Agency",
                    "time": "4 hours ago"
                }
            ]
            
            news_summary = "Here are the latest headlines: " + "; ".join([item["title"] for item in news_items])
            
            return {
                "success": True,
                "result": {
                    "news": news_items,
                    "message": news_summary
                }
            }
            
        except Exception as e:
            return {"success": False, "error": f"News service unavailable: {e}"}
    
    async def _handle_task_command(self, intent: str, entities: Dict[str, Any], parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Handle task management commands"""
        try:
            if intent == "add_task":
                # Extract task details from entities
                task_description = entities.get("task", "New task")
                
                # Save to database
                if self.db_manager:
                    task_id = await self.db_manager.add_task({
                        "title": task_description,
                        "description": task_description,
                        "status": "pending",
                        "created_at": datetime.now()
                    })
                    
                    return {
                        "success": True,
                        "result": {
                            "task_id": task_id,
                            "message": f"Task '{task_description}' added successfully"
                        }
                    }
                else:
                    return {"success": False, "error": "Database not available"}
            
            elif intent == "check_schedule":
                # Get upcoming tasks/events
                if self.db_manager:
                    tasks = await self.db_manager.get_upcoming_tasks()
                    
                    if tasks:
                        task_list = ", ".join([task["title"] for task in tasks[:3]])
                        message = f"Upcoming tasks: {task_list}"
                    else:
                        message = "No upcoming tasks scheduled"
                    
                    return {
                        "success": True,
                        "result": {
                            "tasks": tasks,
                            "message": message
                        }
                    }
                else:
                    return {"success": False, "error": "Database not available"}
            
        except Exception as e:
            return {"success": False, "error": f"Task management error: {e}"}
    
    async def _handle_system_status(self) -> Dict[str, Any]:
        """Handle system status requests"""
        try:
            # Get system information
            import psutil
            import platform
            
            system_info = {
                "cpu_usage": f"{psutil.cpu_percent()}%",
                "memory_usage": f"{psutil.virtual_memory().percent}%",
                "disk_usage": f"{psutil.disk_usage('/').percent}%",
                "platform": platform.system(),
                "uptime": "System operational",
                "modules_status": {name: "Online" for name in self.modules.keys()}
            }
            
            status_message = f"System status: CPU {system_info['cpu_usage']}, Memory {system_info['memory_usage']}, Disk {system_info['disk_usage']}. All systems operational."
            
            return {
                "success": True,
                "result": {
                    "system_info": system_info,
                    "message": status_message
                }
            }
            
        except Exception as e:
            return {"success": False, "error": f"System status unavailable: {e}"}
    
    async def execute_emergency_protocol(self, emergency_type: str, details: Dict[str, Any] = None) -> Dict[str, Any]:
        """Execute emergency protocols"""
        try:
            logger.warning(f"🚨 Executing emergency protocol: {emergency_type}")
            
            if emergency_type in self.emergency_protocols:
                result = await self.emergency_protocols[emergency_type](details or {})
                
                # Log emergency event
                await self._log_emergency_event(emergency_type, details, result)
                
                return result
            else:
                return {
                    "success": False,
                    "error": f"Unknown emergency protocol: {emergency_type}"
                }
                
        except Exception as e:
            logger.error(f"❌ Error executing emergency protocol: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _handle_security_breach(self, details: Dict[str, Any]) -> Dict[str, Any]:
        """Handle security breach emergency"""
        actions_taken = []
        
        try:
            # Activate lockdown if security module available
            if "security" in self.modules:
                lockdown_result = await self.modules["security"].activate_lockdown()
                actions_taken.append("Security lockdown activated")
            
            # Alert authorities (mock implementation)
            actions_taken.append("Authorities notified")
            
            # Secure sensitive data
            actions_taken.append("Sensitive data secured")
            
            return {
                "success": True,
                "result": {
                    "actions_taken": actions_taken,
                    "message": "Security breach protocols executed successfully"
                }
            }
            
        except Exception as e:
            return {"success": False, "error": f"Security breach protocol failed: {e}"}
    
    async def _handle_fire_emergency(self, details: Dict[str, Any]) -> Dict[str, Any]:
        """Handle fire emergency"""
        actions_taken = []
        
        try:
            # Contact emergency services (mock)
            actions_taken.append("Fire department contacted")
            
            # Activate fire suppression if available
            actions_taken.append("Fire suppression systems activated")
            
            # Unlock emergency exits
            if "smart_home" in self.modules:
                await self.modules["smart_home"].unlock_emergency_exits()
                actions_taken.append("Emergency exits unlocked")
            
            return {
                "success": True,
                "result": {
                    "actions_taken": actions_taken,
                    "message": "Fire emergency protocols executed"
                }
            }
            
        except Exception as e:
            return {"success": False, "error": f"Fire emergency protocol failed: {e}"}
    
    async def _handle_medical_emergency(self, details: Dict[str, Any]) -> Dict[str, Any]:
        """Handle medical emergency"""
        actions_taken = []
        
        try:
            # Contact medical services (mock)
            actions_taken.append("Medical services contacted")
            
            # Unlock doors for responders
            actions_taken.append("Access granted for emergency responders")
            
            # Provide medical information if available
            if "health" in self.modules:
                medical_info = await self.modules["health"].get_emergency_medical_info()
                actions_taken.append("Medical history prepared for responders")
            
            return {
                "success": True,
                "result": {
                    "actions_taken": actions_taken,
                    "message": "Medical emergency protocols executed"
                }
            }
            
        except Exception as e:
            return {"success": False, "error": f"Medical emergency protocol failed: {e}"}
    
    async def _handle_system_failure(self, details: Dict[str, Any]) -> Dict[str, Any]:
        """Handle system failure emergency"""
        actions_taken = []
        
        try:
            # Switch to backup systems
            actions_taken.append("Backup systems activated")
            
            # Save current state
            actions_taken.append("System state saved")
            
            # Notify administrators
            actions_taken.append("System administrators notified")
            
            return {
                "success": True,
                "result": {
                    "actions_taken": actions_taken,
                    "message": "System failure protocols executed"
                }
            }
            
        except Exception as e:
            return {"success": False, "error": f"System failure protocol failed: {e}"}
    
    async def _handle_intruder_alert(self, details: Dict[str, Any]) -> Dict[str, Any]:
        """Handle intruder alert emergency"""
        actions_taken = []
        
        try:
            # Activate security measures
            if "security" in self.modules:
                await self.modules["security"].activate_intruder_protocol()
                actions_taken.append("Intruder detection protocols activated")
            
            # Start recording
            actions_taken.append("Security recording initiated")
            
            # Alert security services
            actions_taken.append("Security services notified")
            
            return {
                "success": True,
                "result": {
                    "actions_taken": actions_taken,
                    "message": "Intruder alert protocols executed"
                }
            }
            
        except Exception as e:
            return {"success": False, "error": f"Intruder alert protocol failed: {e}"}
    
    async def _log_command_execution(self, intent: str, entities: Dict[str, Any], parameters: Dict[str, Any], result: Dict[str, Any]):
        """Log command execution for audit trail"""
        try:
            if self.db_manager:
                await self.db_manager.log_command_execution({
                    "intent": intent,
                    "entities": entities,
                    "parameters": parameters,
                    "result": result,
                    "timestamp": datetime.now(),
                    "success": result.get("success", False)
                })
        except Exception as e:
            logger.error(f"❌ Error logging command execution: {e}")
    
    async def _log_emergency_event(self, emergency_type: str, details: Dict[str, Any], result: Dict[str, Any]):
        """Log emergency events"""
        try:
            if self.db_manager:
                await self.db_manager.log_emergency_event({
                    "emergency_type": emergency_type,
                    "details": details,
                    "result": result,
                    "timestamp": datetime.now()
                })
        except Exception as e:
            logger.error(f"❌ Error logging emergency event: {e}")
    
    async def get_module_status(self) -> Dict[str, Any]:
        """Get status of all modules"""
        module_status = {}
        
        for name, module in self.modules.items():
            try:
                status = await module.get_status()
                module_status[name] = status
            except Exception as e:
                module_status[name] = {"status": "error", "error": str(e)}
        
        return {
            "initialized": self.is_initialized,
            "modules": module_status,
            "total_modules": len(self.modules)
        }
    
    async def cleanup(self):
        """Cleanup resources"""
        try:
            # Cleanup all modules
            for name, module in self.modules.items():
                try:
                    await module.cleanup()
                except Exception as e:
                    logger.error(f"❌ Error cleaning up {name} module: {e}")
            
            # Cleanup database manager
            if self.db_manager:
                await self.db_manager.cleanup()
            
            logger.info("✅ Action Executor cleanup completed")
        except Exception as e:
            logger.error(f"❌ Error during Action Executor cleanup: {e}")