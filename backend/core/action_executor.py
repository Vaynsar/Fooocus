"""
Action Executor
Handles execution of commands and integration with various systems
"""

import asyncio
import logging
from typing import Dict, List, Optional, Any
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
    """Executes actions based on user commands and intents"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
        self.modules = {}
        self.action_history = []
        self.system_status = {}
        
        # Initialize modules
        self._initialize_modules()
    
    def _initialize_modules(self):
        """Initialize all available modules"""
        try:
            self.modules = {
                "smart_home": SmartHomeModule(),
                "security": SecurityModule(),
                "research": ResearchModule(),
                "health": HealthModule(),
                "finance": FinanceModule(),
                "workshop": WorkshopModule()
            }
            logger.info("✅ All modules initialized successfully")
        except Exception as e:
            logger.error(f"❌ Failed to initialize modules: {e}")
            self.modules = {}
    
    async def execute_command(self, intent: str, entities: Dict[str, List[str]], params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a command based on intent and entities"""
        try:
            # Log the command
            command_log = {
                "timestamp": datetime.now().isoformat(),
                "intent": intent,
                "entities": entities,
                "params": params,
                "status": "executing"
            }
            self.action_history.append(command_log)
            
            # Route to appropriate module
            result = await self._route_command(intent, entities, params)
            
            # Update command log
            command_log["status"] = "completed" if result.get("success", False) else "failed"
            command_log["result"] = result
            
            logger.info(f"Command executed: {intent} - {result.get('message', 'No message')}")
            return result
        
        except Exception as e:
            logger.error(f"Error executing command: {e}")
            return {
                "success": False,
                "message": f"Failed to execute command: {str(e)}",
                "error": str(e)
            }
    
    async def _route_command(self, intent: str, entities: Dict[str, List[str]], params: Dict[str, Any]) -> Dict[str, Any]:
        """Route command to appropriate module"""
        
        # Smart Home Commands
        if intent in ["smart_home", "command"] and any(
            device in str(entities.get("device", [])) for device in ["light", "thermostat", "door", "camera"]
        ):
            return await self.modules["smart_home"].handle_command(intent, entities, params)
        
        # Security Commands
        elif intent == "security" or "security" in str(entities.get("device", [])):
            return await self.modules["security"].handle_command(intent, entities, params)
        
        # Research Commands
        elif intent == "research" or any(
            keyword in str(entities) for keyword in ["research", "paper", "study", "analyze"]
        ):
            return await self.modules["research"].handle_command(intent, entities, params)
        
        # Health Commands
        elif intent == "health" or any(
            keyword in str(entities) for keyword in ["health", "fitness", "exercise", "medication"]
        ):
            return await self.modules["health"].handle_command(intent, entities, params)
        
        # Finance Commands
        elif intent == "finance" or any(
            keyword in str(entities) for keyword in ["finance", "stock", "budget", "investment"]
        ):
            return await self.modules["finance"].handle_command(intent, entities, params)
        
        # Workshop Commands
        elif intent == "workshop" or any(
            keyword in str(entities) for keyword in ["3d print", "cnc", "design", "print"]
        ):
            return await self.modules["workshop"].handle_command(intent, entities, params)
        
        # System Commands
        elif intent in ["system", "status", "info"]:
            return await self._handle_system_command(intent, entities, params)
        
        # Default response
        else:
            return {
                "success": False,
                "message": f"I'm not sure how to handle '{intent}'. Could you be more specific?",
                "suggestions": self._get_command_suggestions(intent)
            }
    
    async def _handle_system_command(self, intent: str, entities: Dict[str, List[str]], params: Dict[str, Any]) -> Dict[str, Any]:
        """Handle system-level commands"""
        if intent == "status":
            return await self.get_system_status()
        elif intent == "info":
            return await self.get_system_info()
        else:
            return {
                "success": False,
                "message": "Unknown system command"
            }
    
    async def get_system_status(self) -> Dict[str, Any]:
        """Get overall system status"""
        try:
            status = {
                "timestamp": datetime.now().isoformat(),
                "overall_status": "healthy",
                "modules": {},
                "database": "connected",
                "uptime": self._get_uptime(),
                "active_commands": len([cmd for cmd in self.action_history if cmd.get("status") == "executing"])
            }
            
            # Check each module status
            for module_name, module in self.modules.items():
                try:
                    module_status = await module.get_status()
                    status["modules"][module_name] = module_status
                except Exception as e:
                    status["modules"][module_name] = {
                        "status": "error",
                        "error": str(e)
                    }
            
            # Check database status
            try:
                await self.db_manager.test_connection()
                status["database"] = "connected"
            except Exception as e:
                status["database"] = "disconnected"
                status["overall_status"] = "degraded"
            
            self.system_status = status
            return status
        
        except Exception as e:
            logger.error(f"Error getting system status: {e}")
            return {
                "timestamp": datetime.now().isoformat(),
                "overall_status": "error",
                "error": str(e)
            }
    
    async def get_system_info(self) -> Dict[str, Any]:
        """Get system information"""
        return {
            "name": "VAYNSAR",
            "version": "1.0.0",
            "description": "Advanced AI Assistant for Suryansh",
            "capabilities": [
                "Voice Recognition",
                "Natural Language Processing",
                "Smart Home Control",
                "Security Monitoring",
                "Research Assistance",
                "Health Tracking",
                "Financial Management",
                "Workshop Automation"
            ],
            "modules": list(self.modules.keys()),
            "uptime": self._get_uptime(),
            "total_commands": len(self.action_history)
        }
    
    def _get_uptime(self) -> str:
        """Get system uptime"""
        # This would typically track actual uptime
        return "24h 15m 30s"  # Placeholder
    
    def _get_command_suggestions(self, intent: str) -> List[str]:
        """Get command suggestions based on intent"""
        suggestions = {
            "smart_home": [
                "Turn on the lights",
                "Set temperature to 72 degrees",
                "Show me the security cameras",
                "Lock the front door"
            ],
            "research": [
                "Research AI papers from last month",
                "Find studies about machine learning",
                "Analyze this research paper",
                "Search for information about quantum computing"
            ],
            "health": [
                "Track my workout",
                "Set medication reminder",
                "Check my sleep data",
                "Log my meals"
            ],
            "finance": [
                "Check my portfolio",
                "Show stock prices",
                "Track my expenses",
                "Set budget alert"
            ],
            "workshop": [
                "Start 3D print job",
                "Check printer status",
                "Design a new part",
                "Monitor CNC progress"
            ]
        }
        
        return suggestions.get(intent, [
            "Try asking about smart home control",
            "Ask me to research something",
            "Request health tracking",
            "Check financial information",
            "Control workshop equipment"
        ])
    
    async def get_module_status(self, module_name: str) -> Dict[str, Any]:
        """Get status of a specific module"""
        if module_name not in self.modules:
            return {
                "status": "not_found",
                "message": f"Module '{module_name}' not found"
            }
        
        try:
            return await self.modules[module_name].get_status()
        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }
    
    async def execute_module_action(self, module_name: str, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a specific action on a module"""
        if module_name not in self.modules:
            return {
                "success": False,
                "message": f"Module '{module_name}' not found"
            }
        
        try:
            return await self.modules[module_name].execute_action(action, params)
        except Exception as e:
            return {
                "success": False,
                "message": f"Error executing action: {str(e)}"
            }
    
    def get_action_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get recent action history"""
        return self.action_history[-limit:]
    
    def clear_action_history(self):
        """Clear action history"""
        self.action_history = []
        logger.info("Action history cleared")
    
    async def emergency_override(self) -> Dict[str, Any]:
        """Execute emergency override procedures"""
        try:
            logger.warning("🚨 EMERGENCY OVERRIDE ACTIVATED")
            
            # Lock down security systems
            security_result = await self.modules["security"].emergency_lockdown()
            
            # Alert emergency contacts
            alert_result = await self.modules["security"].send_emergency_alert()
            
            # Record evidence
            evidence_result = await self.modules["security"].record_evidence()
            
            return {
                "success": True,
                "message": "Emergency override activated",
                "actions": {
                    "security_lockdown": security_result,
                    "emergency_alert": alert_result,
                    "evidence_recording": evidence_result
                }
            }
        
        except Exception as e:
            logger.error(f"Emergency override failed: {e}")
            return {
                "success": False,
                "message": f"Emergency override failed: {str(e)}"
            }
    
    async def shutdown(self):
        """Gracefully shutdown the system"""
        try:
            logger.info("🛑 Shutting down VAYNSAR...")
            
            # Save current state
            await self._save_system_state()
            
            # Shutdown modules
            for module_name, module in self.modules.items():
                try:
                    await module.shutdown()
                    logger.info(f"✅ {module_name} module shutdown complete")
                except Exception as e:
                    logger.error(f"❌ Error shutting down {module_name}: {e}")
            
            logger.info("✅ VAYNSAR shutdown complete")
        
        except Exception as e:
            logger.error(f"❌ Error during shutdown: {e}")
    
    async def _save_system_state(self):
        """Save current system state"""
        try:
            state = {
                "timestamp": datetime.now().isoformat(),
                "system_status": self.system_status,
                "action_history": self.action_history[-100:],  # Last 100 actions
                "modules": {name: await module.get_status() for name, module in self.modules.items()}
            }
            
            # Save to database
            await self.db_manager.save_system_state(state)
            
        except Exception as e:
            logger.error(f"Error saving system state: {e}")