"""
VAYNSAR Health Module
Handles health monitoring, fitness tracking, and wellness management
"""

import asyncio
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import json

logger = logging.getLogger(__name__)

class HealthModule:
    """Health monitoring and wellness management system"""
    
    def __init__(self, db_manager):
        self.db_manager = db_manager
        self.is_initialized = False
        self.health_devices = {}
        self.daily_goals = {
            "steps": 10000,
            "calories_burned": 2000,
            "sleep_hours": 8,
            "water_intake": 2000  # ml
        }
    
    async def initialize(self):
        """Initialize health module"""
        try:
            logger.info("🏥 Initializing Health Module...")
            
            # Load health devices and settings
            if self.db_manager:
                settings = await self.db_manager.get_system_settings()
                self.daily_goals.update(settings.get("health_goals", {}))
            
            # Setup mock health devices
            await self._setup_mock_health_devices()
            
            self.is_initialized = True
            logger.info("✅ Health Module ready!")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize Health Module: {e}")
            self.is_initialized = True
    
    async def _setup_mock_health_devices(self):
        """Setup mock health monitoring devices"""
        mock_devices = {
            "fitness_tracker": {
                "name": "Fitness Tracker",
                "type": "wearable",
                "connected": True,
                "metrics": ["steps", "heart_rate", "calories", "sleep"]
            },
            "smart_scale": {
                "name": "Smart Scale",
                "type": "scale",
                "connected": True,
                "metrics": ["weight", "body_fat", "muscle_mass"]
            },
            "blood_pressure_monitor": {
                "name": "BP Monitor",
                "type": "medical",
                "connected": False,
                "metrics": ["systolic", "diastolic", "pulse"]
            }
        }
        
        self.health_devices = mock_devices
        logger.info(f"✅ Setup {len(mock_devices)} health monitoring devices")
    
    async def handle_command(self, intent: str, entities: Dict[str, Any], parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Handle health-related commands"""
        try:
            if intent == "health_status":
                return await self._get_health_status()
            elif intent == "log_health_metric":
                return await self._log_health_metric(entities, parameters)
            elif intent == "get_health_summary":
                return await self._get_health_summary(entities, parameters)
            else:
                return {
                    "success": False,
                    "error": f"Unknown health command: {intent}"
                }
                
        except Exception as e:
            logger.error(f"❌ Error handling health command: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _get_health_status(self) -> Dict[str, Any]:
        """Get current health status and recent metrics"""
        try:
            # Get recent health metrics
            recent_metrics = {}
            if self.db_manager:
                for metric_type in ["steps", "heart_rate", "weight", "sleep"]:
                    metrics = await self.db_manager.get_health_metrics(metric_type=metric_type, days=1)
                    if metrics:
                        recent_metrics[metric_type] = metrics[0]  # Most recent
            
            # Generate mock data if no real data available
            if not recent_metrics:
                recent_metrics = await self._generate_mock_health_data()
            
            # Calculate progress towards daily goals
            progress = {}
            for goal_type, goal_value in self.daily_goals.items():
                current_value = recent_metrics.get(goal_type, {}).get("value", 0)
                progress[goal_type] = {
                    "current": current_value,
                    "goal": goal_value,
                    "percentage": min(100, (current_value / goal_value) * 100) if goal_value > 0 else 0
                }
            
            # Generate status message
            status_parts = []
            for metric, prog in progress.items():
                if prog["percentage"] >= 100:
                    status_parts.append(f"{metric}: ✅ Goal achieved")
                elif prog["percentage"] >= 75:
                    status_parts.append(f"{metric}: 🟡 {prog['percentage']:.0f}% of goal")
                else:
                    status_parts.append(f"{metric}: 🔴 {prog['percentage']:.0f}% of goal")
            
            status_message = "Health Status: " + "; ".join(status_parts[:3])  # Limit to 3 items
            
            return {
                "success": True,
                "result": {
                    "recent_metrics": recent_metrics,
                    "daily_progress": progress,
                    "connected_devices": len([d for d in self.health_devices.values() if d.get("connected", False)]),
                    "total_devices": len(self.health_devices),
                    "message": status_message
                }
            }
            
        except Exception as e:
            logger.error(f"❌ Error getting health status: {e}")
            return {"success": False, "error": str(e)}
    
    async def _generate_mock_health_data(self) -> Dict[str, Any]:
        """Generate mock health data for demonstration"""
        import random
        
        return {
            "steps": {
                "value": random.randint(5000, 12000),
                "unit": "steps",
                "timestamp": datetime.now().isoformat()
            },
            "heart_rate": {
                "value": random.randint(60, 100),
                "unit": "bpm",
                "timestamp": datetime.now().isoformat()
            },
            "weight": {
                "value": round(random.uniform(65, 85), 1),
                "unit": "kg",
                "timestamp": datetime.now().isoformat()
            },
            "sleep": {
                "value": round(random.uniform(6, 9), 1),
                "unit": "hours",
                "timestamp": datetime.now().isoformat()
            }
        }
    
    async def _log_health_metric(self, entities: Dict[str, Any], parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Log a health metric"""
        try:
            metric_type = parameters.get("type") or entities.get("metric_type")
            value = parameters.get("value") or entities.get("value")
            unit = parameters.get("unit", "")
            
            if not metric_type or value is None:
                return {
                    "success": False,
                    "error": "Metric type and value are required"
                }
            
            # Convert value to float
            try:
                value = float(value)
            except (ValueError, TypeError):
                return {
                    "success": False,
                    "error": "Invalid metric value"
                }
            
            # Store in database
            if self.db_manager:
                metric_id = await self.db_manager.add_health_metric({
                    "metric_type": metric_type,
                    "value": value,
                    "unit": unit,
                    "source": "manual_entry"
                })
                
                return {
                    "success": True,
                    "result": {
                        "metric_id": metric_id,
                        "metric_type": metric_type,
                        "value": value,
                        "unit": unit,
                        "message": f"Logged {metric_type}: {value} {unit}"
                    }
                }
            else:
                return {
                    "success": False,
                    "error": "Database not available"
                }
                
        except Exception as e:
            logger.error(f"❌ Error logging health metric: {e}")
            return {"success": False, "error": str(e)}
    
    async def _get_health_summary(self, entities: Dict[str, Any], parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Get health summary for a specified period"""
        try:
            days = parameters.get("days", 7)
            
            if self.db_manager:
                # Get metrics for the specified period
                summary = {}
                for metric_type in ["steps", "heart_rate", "weight", "sleep", "calories"]:
                    metrics = await self.db_manager.get_health_metrics(metric_type=metric_type, days=days)
                    
                    if metrics:
                        values = [m["value"] for m in metrics if m["value"] is not None]
                        if values:
                            summary[metric_type] = {
                                "average": sum(values) / len(values),
                                "min": min(values),
                                "max": max(values),
                                "count": len(values),
                                "unit": metrics[0].get("unit", "")
                            }
                
                # Generate insights
                insights = self._generate_health_insights(summary, days)
                
                return {
                    "success": True,
                    "result": {
                        "period_days": days,
                        "summary": summary,
                        "insights": insights,
                        "message": f"Health summary for the last {days} days"
                    }
                }
            else:
                return {
                    "success": False,
                    "error": "Database not available"
                }
                
        except Exception as e:
            logger.error(f"❌ Error getting health summary: {e}")
            return {"success": False, "error": str(e)}
    
    def _generate_health_insights(self, summary: Dict[str, Any], days: int) -> List[str]:
        """Generate health insights from summary data"""
        insights = []
        
        # Steps insights
        if "steps" in summary:
            avg_steps = summary["steps"]["average"]
            if avg_steps >= self.daily_goals["steps"]:
                insights.append(f"Great job! You're averaging {avg_steps:.0f} steps per day, exceeding your goal.")
            elif avg_steps >= self.daily_goals["steps"] * 0.8:
                insights.append(f"You're close to your step goal with {avg_steps:.0f} average steps per day.")
            else:
                insights.append(f"Consider increasing activity - averaging {avg_steps:.0f} steps per day.")
        
        # Heart rate insights
        if "heart_rate" in summary:
            avg_hr = summary["heart_rate"]["average"]
            if 60 <= avg_hr <= 100:
                insights.append("Your resting heart rate is in the normal range.")
            elif avg_hr < 60:
                insights.append("Your resting heart rate is quite low - excellent fitness level!")
            else:
                insights.append("Your heart rate seems elevated - consider consulting a healthcare provider.")
        
        # Weight insights
        if "weight" in summary:
            weight_change = summary["weight"]["max"] - summary["weight"]["min"]
            if weight_change <= 1:
                insights.append("Your weight has been stable over this period.")
            else:
                insights.append(f"Weight variation of {weight_change:.1f}kg observed over {days} days.")
        
        # Sleep insights
        if "sleep" in summary:
            avg_sleep = summary["sleep"]["average"]
            if avg_sleep >= 7:
                insights.append(f"Good sleep pattern with {avg_sleep:.1f} hours average per night.")
            else:
                insights.append(f"Consider improving sleep - averaging {avg_sleep:.1f} hours per night.")
        
        return insights
    
    async def get_emergency_medical_info(self) -> Dict[str, Any]:
        """Get emergency medical information"""
        try:
            # Mock medical information (in production, this would be securely stored)
            medical_info = {
                "blood_type": "O+",
                "allergies": ["None known"],
                "medications": ["None"],
                "medical_conditions": ["None known"],
                "emergency_contacts": [
                    {"name": "Emergency Contact", "phone": "+1-555-0123", "relationship": "Family"}
                ],
                "preferred_hospital": "City General Hospital",
                "insurance_info": "Health Insurance Policy #12345"
            }
            
            return {
                "success": True,
                "medical_info": medical_info
            }
            
        except Exception as e:
            logger.error(f"❌ Error getting emergency medical info: {e}")
            return {"success": False, "error": str(e)}
    
    async def sync_fitness_devices(self) -> Dict[str, Any]:
        """Sync data from fitness devices"""
        try:
            synced_devices = []
            total_metrics = 0
            
            for device_id, device in self.health_devices.items():
                if not device.get("connected", False):
                    continue
                
                # Mock device sync
                metrics_synced = len(device.get("metrics", []))
                total_metrics += metrics_synced
                
                synced_devices.append({
                    "device": device["name"],
                    "metrics_synced": metrics_synced
                })
                
                # Generate mock data for each metric
                for metric in device.get("metrics", []):
                    if self.db_manager:
                        mock_value = self._generate_mock_metric_value(metric)
                        await self.db_manager.add_health_metric({
                            "metric_type": metric,
                            "value": mock_value["value"],
                            "unit": mock_value["unit"],
                            "source": device["name"]
                        })
            
            return {
                "success": True,
                "result": {
                    "synced_devices": synced_devices,
                    "total_metrics": total_metrics,
                    "message": f"Synced {total_metrics} metrics from {len(synced_devices)} devices"
                }
            }
            
        except Exception as e:
            logger.error(f"❌ Error syncing fitness devices: {e}")
            return {"success": False, "error": str(e)}
    
    def _generate_mock_metric_value(self, metric_type: str) -> Dict[str, Any]:
        """Generate mock metric value for testing"""
        import random
        
        mock_values = {
            "steps": {"value": random.randint(1000, 3000), "unit": "steps"},
            "heart_rate": {"value": random.randint(60, 100), "unit": "bpm"},
            "calories": {"value": random.randint(200, 500), "unit": "kcal"},
            "sleep": {"value": round(random.uniform(6, 9), 1), "unit": "hours"},
            "weight": {"value": round(random.uniform(65, 85), 1), "unit": "kg"},
            "body_fat": {"value": round(random.uniform(10, 25), 1), "unit": "%"},
            "muscle_mass": {"value": round(random.uniform(30, 50), 1), "unit": "kg"},
            "systolic": {"value": random.randint(110, 140), "unit": "mmHg"},
            "diastolic": {"value": random.randint(70, 90), "unit": "mmHg"},
            "pulse": {"value": random.randint(60, 100), "unit": "bpm"}
        }
        
        return mock_values.get(metric_type, {"value": 0, "unit": ""})
    
    async def get_status(self) -> Dict[str, Any]:
        """Get module status"""
        connected_devices = len([d for d in self.health_devices.values() if d.get("connected", False)])
        
        return {
            "initialized": self.is_initialized,
            "connected_devices": connected_devices,
            "total_devices": len(self.health_devices),
            "daily_goals": self.daily_goals
        }
    
    async def cleanup(self):
        """Cleanup resources"""
        try:
            logger.info("✅ Health Module cleanup completed")
        except Exception as e:
            logger.error(f"❌ Error during Health cleanup: {e}")