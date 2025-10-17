"""
Health Module
Handles health monitoring, fitness tracking, and wellness management
"""

import asyncio
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import json

logger = logging.getLogger(__name__)

class HealthModule:
    """Health monitoring and wellness management module"""
    
    def __init__(self):
        self.health_data = {}
        self.medications = []
        self.workouts = []
        self.reminders = []
        self.goals = {}
        
    async def initialize(self):
        """Initialize health module"""
        try:
            # Load health data
            await self._load_health_data()
            
            logger.info("✅ Health module initialized")
        
        except Exception as e:
            logger.error(f"❌ Failed to initialize Health module: {e}")
    
    async def _load_health_data(self):
        """Load health data from storage"""
        # This would load from database or files
        self.health_data = {
            "weight": 70.0,
            "height": 175.0,
            "age": 25,
            "blood_pressure": {"systolic": 120, "diastolic": 80},
            "heart_rate": 72,
            "sleep_hours": 8.0
        }
        
        self.medications = [
            {"name": "Vitamin D", "dosage": "1000 IU", "frequency": "daily", "time": "morning"},
            {"name": "Omega-3", "dosage": "1000mg", "frequency": "daily", "time": "evening"}
        ]
        
        self.goals = {
            "weight_loss": {"target": 65.0, "current": 70.0, "deadline": "2024-06-01"},
            "exercise": {"target": 150, "current": 120, "unit": "minutes/week"},
            "sleep": {"target": 8, "current": 7.5, "unit": "hours/night"}
        }
    
    async def handle_command(self, intent: str, entities: Dict[str, List[str]], params: Dict[str, Any]) -> Dict[str, Any]:
        """Handle health commands"""
        try:
            if intent == "health" or "health" in str(entities):
                action = entities.get("action", ["status"])[0].lower()
                
                if action in ["status", "check"]:
                    return await self.get_health_status()
                elif action in ["log", "record"]:
                    data_type = params.get("type", "workout")
                    return await self.log_health_data(data_type, params)
                elif action in ["reminder", "remind"]:
                    return await self.set_reminder(params)
                elif action in ["medication", "medicine"]:
                    return await self.handle_medication_command(params)
                elif action in ["workout", "exercise"]:
                    return await self.handle_workout_command(params)
                elif action in ["goal", "goals"]:
                    return await self.handle_goals_command(params)
                else:
                    return {
                        "success": False,
                        "message": f"Unknown health action: {action}"
                    }
            
            return {
                "success": False,
                "message": "Not a health command"
            }
        
        except Exception as e:
            logger.error(f"Error handling health command: {e}")
            return {
                "success": False,
                "message": f"Error handling health command: {str(e)}"
            }
    
    async def get_health_status(self) -> Dict[str, Any]:
        """Get overall health status"""
        return {
            "success": True,
            "health_data": self.health_data,
            "medications": self.medications,
            "recent_workouts": self.workouts[-5:],  # Last 5 workouts
            "upcoming_reminders": self.reminders[:5],  # Next 5 reminders
            "goals_progress": self.goals,
            "bmi": self._calculate_bmi(),
            "health_score": self._calculate_health_score()
        }
    
    def _calculate_bmi(self) -> float:
        """Calculate BMI"""
        height_m = self.health_data.get("height", 175) / 100
        weight = self.health_data.get("weight", 70)
        return round(weight / (height_m ** 2), 1)
    
    def _calculate_health_score(self) -> int:
        """Calculate overall health score (0-100)"""
        score = 50  # Base score
        
        # Weight factor
        bmi = self._calculate_bmi()
        if 18.5 <= bmi <= 24.9:
            score += 20
        elif 25 <= bmi <= 29.9:
            score += 10
        
        # Sleep factor
        sleep_hours = self.health_data.get("sleep_hours", 8)
        if 7 <= sleep_hours <= 9:
            score += 20
        elif 6 <= sleep_hours <= 10:
            score += 10
        
        # Exercise factor
        weekly_exercise = self.goals.get("exercise", {}).get("current", 0)
        if weekly_exercise >= 150:
            score += 20
        elif weekly_exercise >= 75:
            score += 10
        
        return min(score, 100)
    
    async def log_health_data(self, data_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Log health data"""
        try:
            if data_type == "workout":
                workout = {
                    "id": f"workout_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                    "type": params.get("type", "cardio"),
                    "duration": params.get("duration", 30),
                    "calories": params.get("calories", 0),
                    "timestamp": datetime.now().isoformat(),
                    "notes": params.get("notes", "")
                }
                self.workouts.append(workout)
                
                return {
                    "success": True,
                    "message": f"Workout logged: {workout['type']} for {workout['duration']} minutes"
                }
            
            elif data_type == "weight":
                weight = params.get("weight")
                if weight:
                    self.health_data["weight"] = weight
                    return {
                        "success": True,
                        "message": f"Weight updated: {weight} kg"
                    }
            
            elif data_type == "sleep":
                hours = params.get("hours")
                if hours:
                    self.health_data["sleep_hours"] = hours
                    return {
                        "success": True,
                        "message": f"Sleep logged: {hours} hours"
                    }
            
            else:
                return {
                    "success": False,
                    "message": f"Unknown data type: {data_type}"
                }
        
        except Exception as e:
            logger.error(f"Error logging health data: {e}")
            return {
                "success": False,
                "message": f"Error logging health data: {str(e)}"
            }
    
    async def set_reminder(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Set health reminder"""
        try:
            reminder = {
                "id": f"reminder_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                "type": params.get("type", "medication"),
                "message": params.get("message", "Health reminder"),
                "time": params.get("time", "09:00"),
                "frequency": params.get("frequency", "daily"),
                "active": True,
                "created": datetime.now().isoformat()
            }
            
            self.reminders.append(reminder)
            
            return {
                "success": True,
                "message": f"Reminder set: {reminder['message']} at {reminder['time']}"
            }
        
        except Exception as e:
            logger.error(f"Error setting reminder: {e}")
            return {
                "success": False,
                "message": f"Error setting reminder: {str(e)}"
            }
    
    async def handle_medication_command(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Handle medication-related commands"""
        action = params.get("action", "list")
        
        if action == "list":
            return {
                "success": True,
                "medications": self.medications
            }
        
        elif action == "add":
            medication = {
                "name": params.get("name"),
                "dosage": params.get("dosage"),
                "frequency": params.get("frequency", "daily"),
                "time": params.get("time", "morning")
            }
            self.medications.append(medication)
            
            return {
                "success": True,
                "message": f"Medication added: {medication['name']}"
            }
        
        elif action == "reminder":
            # Set medication reminder
            return await self.set_reminder({
                "type": "medication",
                "message": f"Take {params.get('name', 'medication')}",
                "time": params.get("time", "09:00")
            })
        
        else:
            return {
                "success": False,
                "message": f"Unknown medication action: {action}"
            }
    
    async def handle_workout_command(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Handle workout-related commands"""
        action = params.get("action", "log")
        
        if action == "log":
            return await self.log_health_data("workout", params)
        
        elif action == "list":
            return {
                "success": True,
                "workouts": self.workouts[-10:]  # Last 10 workouts
            }
        
        elif action == "plan":
            # Generate workout plan
            plan = self._generate_workout_plan(params)
            return {
                "success": True,
                "workout_plan": plan
            }
        
        else:
            return {
                "success": False,
                "message": f"Unknown workout action: {action}"
            }
    
    def _generate_workout_plan(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate personalized workout plan"""
        duration = params.get("duration", 30)
        type_preference = params.get("type", "mixed")
        
        if type_preference == "cardio":
            exercises = [
                {"name": "Running", "duration": duration, "intensity": "moderate"},
                {"name": "Cool down", "duration": 5, "intensity": "low"}
            ]
        elif type_preference == "strength":
            exercises = [
                {"name": "Push-ups", "sets": 3, "reps": 15},
                {"name": "Squats", "sets": 3, "reps": 20},
                {"name": "Plank", "duration": 60, "sets": 3}
            ]
        else:  # mixed
            exercises = [
                {"name": "Warm-up", "duration": 5, "intensity": "low"},
                {"name": "Cardio", "duration": duration // 2, "intensity": "moderate"},
                {"name": "Strength", "duration": duration // 2, "intensity": "moderate"},
                {"name": "Cool down", "duration": 5, "intensity": "low"}
            ]
        
        return {
            "type": type_preference,
            "total_duration": duration,
            "exercises": exercises,
            "created": datetime.now().isoformat()
        }
    
    async def handle_goals_command(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Handle goals-related commands"""
        action = params.get("action", "list")
        
        if action == "list":
            return {
                "success": True,
                "goals": self.goals
            }
        
        elif action == "set":
            goal_type = params.get("type")
            target = params.get("target")
            deadline = params.get("deadline")
            
            if goal_type and target:
                self.goals[goal_type] = {
                    "target": target,
                    "current": self.goals.get(goal_type, {}).get("current", 0),
                    "deadline": deadline or "2024-12-31"
                }
                
                return {
                    "success": True,
                    "message": f"Goal set: {goal_type} = {target}"
                }
        
        elif action == "update":
            goal_type = params.get("type")
            current = params.get("current")
            
            if goal_type and current is not None:
                if goal_type in self.goals:
                    self.goals[goal_type]["current"] = current
                    return {
                        "success": True,
                        "message": f"Goal updated: {goal_type} = {current}"
                    }
        
        return {
            "success": False,
            "message": f"Unknown goals action: {action}"
        }
    
    async def get_status(self) -> Dict[str, Any]:
        """Get health module status"""
        return {
            "health_data_entries": len(self.health_data),
            "medications": len(self.medications),
            "workouts_logged": len(self.workouts),
            "active_reminders": len([r for r in self.reminders if r["active"]]),
            "goals_tracked": len(self.goals),
            "health_score": self._calculate_health_score()
        }
    
    async def execute_action(self, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a specific health action"""
        return await self.handle_command("health", {"action": [action]}, params)
    
    async def shutdown(self):
        """Shutdown health module"""
        logger.info("Health module shutdown complete")