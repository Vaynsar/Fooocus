"""
Health Monitoring Module for VAYNSAR
Track fitness, nutrition, and wellness
"""

import asyncio
import logging
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class HealthMetric:
    """Health measurement"""
    metric_type: str
    value: float
    unit: str
    timestamp: datetime
    notes: str = ""
    
    def to_dict(self):
        return {
            "type": self.metric_type,
            "value": self.value,
            "unit": self.unit,
            "timestamp": self.timestamp.isoformat(),
            "notes": self.notes
        }


class FitnessTracker:
    """
    Track fitness activities and metrics
    """
    
    def __init__(self):
        self.activities: List[Dict] = []
        self.goals: Dict[str, float] = {
            "daily_steps": 10000,
            "weekly_exercise_minutes": 150,
            "daily_calories_burn": 500
        }
        self.connected_devices: Dict[str, str] = {}
    
    def log_activity(
        self,
        activity_type: str,
        duration_minutes: int,
        calories_burned: int,
        distance: float = 0.0,
        notes: str = ""
    ):
        """
        Log fitness activity
        
        Args:
            activity_type: Type of activity (running, cycling, etc.)
            duration_minutes: Duration in minutes
            calories_burned: Estimated calories burned
            distance: Distance covered (if applicable)
            notes: Additional notes
        """
        activity = {
            "type": activity_type,
            "duration": duration_minutes,
            "calories": calories_burned,
            "distance": distance,
            "timestamp": datetime.now().isoformat(),
            "notes": notes
        }
        
        self.activities.append(activity)
        logger.info(f"Activity logged: {activity_type} for {duration_minutes} minutes")
    
    def get_daily_summary(self, date: Optional[datetime] = None) -> Dict:
        """
        Get fitness summary for specific day
        
        Args:
            date: Date to summarize (default: today)
            
        Returns:
            Daily summary
        """
        if date is None:
            date = datetime.now()
        
        # Filter activities for this day
        day_activities = [
            a for a in self.activities
            if datetime.fromisoformat(a["timestamp"]).date() == date.date()
        ]
        
        total_duration = sum(a["duration"] for a in day_activities)
        total_calories = sum(a["calories"] for a in day_activities)
        total_distance = sum(a["distance"] for a in day_activities)
        
        return {
            "date": date.date().isoformat(),
            "activities_count": len(day_activities),
            "total_duration_minutes": total_duration,
            "total_calories_burned": total_calories,
            "total_distance": total_distance,
            "activities": day_activities
        }
    
    async def sync_with_device(self, device_type: str, api_key: str):
        """
        Sync with fitness tracker device
        
        Args:
            device_type: Device type (fitbit, garmin, apple_health)
            api_key: API key for device
        """
        logger.info(f"Syncing with {device_type}...")
        
        # In production, integrate with device APIs
        # Fitbit: https://dev.fitbit.com/
        # Garmin: https://developer.garmin.com/
        # Apple Health: HealthKit
        
        self.connected_devices[device_type] = api_key
        logger.info(f"Connected to {device_type}")
    
    def check_goals(self) -> Dict[str, Dict]:
        """
        Check progress towards fitness goals
        
        Returns:
            Goals progress
        """
        today_summary = self.get_daily_summary()
        
        progress = {}
        
        # Check daily steps (would need device sync)
        progress["daily_steps"] = {
            "goal": self.goals["daily_steps"],
            "current": 0,  # Would come from device
            "percentage": 0
        }
        
        # Check calories
        progress["daily_calories_burn"] = {
            "goal": self.goals["daily_calories_burn"],
            "current": today_summary["total_calories_burned"],
            "percentage": (today_summary["total_calories_burned"] / self.goals["daily_calories_burn"]) * 100
        }
        
        return progress


class NutritionTracker:
    """
    Track nutrition and diet
    """
    
    def __init__(self):
        self.meals: List[Dict] = []
        self.daily_goals = {
            "calories": 2000,
            "protein_g": 150,
            "carbs_g": 250,
            "fat_g": 65
        }
    
    def log_meal(
        self,
        meal_name: str,
        foods: List[Dict],
        meal_type: str = "meal"
    ):
        """
        Log meal
        
        Args:
            meal_name: Name of meal
            foods: List of foods with nutritional info
            meal_type: breakfast, lunch, dinner, snack
        """
        total_calories = sum(f.get("calories", 0) for f in foods)
        total_protein = sum(f.get("protein", 0) for f in foods)
        total_carbs = sum(f.get("carbs", 0) for f in foods)
        total_fat = sum(f.get("fat", 0) for f in foods)
        
        meal = {
            "name": meal_name,
            "type": meal_type,
            "foods": foods,
            "calories": total_calories,
            "protein_g": total_protein,
            "carbs_g": total_carbs,
            "fat_g": total_fat,
            "timestamp": datetime.now().isoformat()
        }
        
        self.meals.append(meal)
        logger.info(f"Meal logged: {meal_name} ({total_calories} cal)")
    
    def get_daily_nutrition(self, date: Optional[datetime] = None) -> Dict:
        """Get nutrition summary for day"""
        if date is None:
            date = datetime.now()
        
        day_meals = [
            m for m in self.meals
            if datetime.fromisoformat(m["timestamp"]).date() == date.date()
        ]
        
        total_calories = sum(m["calories"] for m in day_meals)
        total_protein = sum(m["protein_g"] for m in day_meals)
        total_carbs = sum(m["carbs_g"] for m in day_meals)
        total_fat = sum(m["fat_g"] for m in day_meals)
        
        return {
            "date": date.date().isoformat(),
            "meals_count": len(day_meals),
            "total_calories": total_calories,
            "protein_g": total_protein,
            "carbs_g": total_carbs,
            "fat_g": total_fat,
            "goals_met": {
                "calories": total_calories >= self.daily_goals["calories"] * 0.9 and total_calories <= self.daily_goals["calories"] * 1.1,
                "protein": total_protein >= self.daily_goals["protein_g"],
                "carbs": total_carbs <= self.daily_goals["carbs_g"] * 1.2,
                "fat": total_fat <= self.daily_goals["fat_g"] * 1.2
            }
        }
    
    async def search_food(self, query: str) -> List[Dict]:
        """
        Search food database for nutritional info
        
        Args:
            query: Food name
            
        Returns:
            List of matching foods
        """
        # In production, integrate with:
        # - USDA FoodData Central API
        # - MyFitnessPal API
        # - Nutritionix API
        
        logger.info(f"Searching food database: {query}")
        return []
    
    def generate_meal_plan(self, days: int = 7) -> List[Dict]:
        """Generate meal plan based on goals"""
        meal_plan = []
        
        # Simple meal planning logic
        # In production, use more sophisticated algorithm
        
        for day in range(days):
            date = datetime.now() + timedelta(days=day)
            
            day_plan = {
                "date": date.date().isoformat(),
                "meals": [
                    {
                        "type": "breakfast",
                        "suggestion": "Oatmeal with fruits and nuts",
                        "calories": 400
                    },
                    {
                        "type": "lunch",
                        "suggestion": "Grilled chicken salad",
                        "calories": 600
                    },
                    {
                        "type": "dinner",
                        "suggestion": "Salmon with vegetables",
                        "calories": 700
                    },
                    {
                        "type": "snack",
                        "suggestion": "Greek yogurt",
                        "calories": 150
                    }
                ]
            }
            
            meal_plan.append(day_plan)
        
        return meal_plan


class MedicationTracker:
    """
    Track medications and reminders
    """
    
    def __init__(self):
        self.medications: Dict[str, Dict] = {}
        self.doses_taken: List[Dict] = []
    
    def add_medication(
        self,
        med_id: str,
        name: str,
        dosage: str,
        frequency: str,
        times: List[str],
        instructions: str = ""
    ):
        """
        Add medication to tracker
        
        Args:
            med_id: Medication ID
            name: Medication name
            dosage: Dosage amount
            frequency: Daily, weekly, etc.
            times: Times to take (e.g., ["08:00", "20:00"])
            instructions: Special instructions
        """
        self.medications[med_id] = {
            "name": name,
            "dosage": dosage,
            "frequency": frequency,
            "times": times,
            "instructions": instructions,
            "active": True
        }
        
        logger.info(f"Medication added: {name}")
    
    def record_dose(self, med_id: str):
        """Record that medication was taken"""
        if med_id not in self.medications:
            logger.error(f"Medication not found: {med_id}")
            return
        
        dose = {
            "medication_id": med_id,
            "medication_name": self.medications[med_id]["name"],
            "timestamp": datetime.now().isoformat()
        }
        
        self.doses_taken.append(dose)
        logger.info(f"Dose recorded: {self.medications[med_id]['name']}")
    
    def get_upcoming_doses(self, hours_ahead: int = 24) -> List[Dict]:
        """Get upcoming medication doses"""
        upcoming = []
        
        now = datetime.now()
        end_time = now + timedelta(hours=hours_ahead)
        
        for med_id, med in self.medications.items():
            if not med["active"]:
                continue
            
            for time_str in med["times"]:
                # Parse time
                hour, minute = map(int, time_str.split(":"))
                dose_time = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
                
                # If time already passed today, check tomorrow
                if dose_time < now:
                    dose_time += timedelta(days=1)
                
                if dose_time <= end_time:
                    upcoming.append({
                        "medication": med["name"],
                        "dosage": med["dosage"],
                        "time": dose_time.isoformat(),
                        "instructions": med["instructions"]
                    })
        
        # Sort by time
        upcoming.sort(key=lambda x: x["time"])
        
        return upcoming


class WellnessMonitor:
    """
    Monitor overall wellness metrics
    """
    
    def __init__(self):
        self.metrics: List[HealthMetric] = []
    
    def record_metric(
        self,
        metric_type: str,
        value: float,
        unit: str,
        notes: str = ""
    ):
        """Record health metric"""
        metric = HealthMetric(
            metric_type=metric_type,
            value=value,
            unit=unit,
            timestamp=datetime.now(),
            notes=notes
        )
        
        self.metrics.append(metric)
        logger.info(f"Metric recorded: {metric_type} = {value} {unit}")
    
    def get_metrics(
        self,
        metric_type: str,
        days: int = 30
    ) -> List[HealthMetric]:
        """Get metrics of specific type"""
        cutoff = datetime.now() - timedelta(days=days)
        
        return [
            m for m in self.metrics
            if m.metric_type == metric_type and m.timestamp >= cutoff
        ]
    
    def analyze_trends(self, metric_type: str) -> Dict:
        """Analyze trends in metric"""
        metrics = self.get_metrics(metric_type, days=30)
        
        if not metrics:
            return {"trend": "no_data"}
        
        values = [m.value for m in metrics]
        avg = sum(values) / len(values)
        min_val = min(values)
        max_val = max(values)
        
        # Simple trend detection
        recent = values[-7:]  # Last week
        older = values[:-7] if len(values) > 7 else []
        
        if older:
            recent_avg = sum(recent) / len(recent)
            older_avg = sum(older) / len(older)
            
            if recent_avg > older_avg * 1.1:
                trend = "increasing"
            elif recent_avg < older_avg * 0.9:
                trend = "decreasing"
            else:
                trend = "stable"
        else:
            trend = "insufficient_data"
        
        return {
            "metric_type": metric_type,
            "data_points": len(metrics),
            "average": avg,
            "min": min_val,
            "max": max_val,
            "trend": trend
        }


class HealthModule:
    """
    Main health monitoring module
    """
    
    def __init__(self):
        self.fitness = FitnessTracker()
        self.nutrition = NutritionTracker()
        self.medication = MedicationTracker()
        self.wellness = WellnessMonitor()
    
    async def get_health_summary(self) -> Dict:
        """Get comprehensive health summary"""
        fitness_summary = self.fitness.get_daily_summary()
        nutrition_summary = self.nutrition.get_daily_nutrition()
        upcoming_meds = self.medication.get_upcoming_doses(hours_ahead=4)
        
        return {
            "date": datetime.now().date().isoformat(),
            "fitness": fitness_summary,
            "nutrition": nutrition_summary,
            "upcoming_medications": upcoming_meds,
            "wellness_alerts": []
        }
    
    async def generate_recommendations(self) -> List[str]:
        """Generate health recommendations"""
        recommendations = []
        
        # Check fitness goals
        goals = self.fitness.check_goals()
        if goals["daily_calories_burn"]["percentage"] < 50:
            recommendations.append("You're below your daily calorie burn goal. Consider a workout.")
        
        # Check nutrition
        nutrition = self.nutrition.get_daily_nutrition()
        if nutrition["protein_g"] < self.nutrition.daily_goals["protein_g"] * 0.8:
            recommendations.append("Your protein intake is low today. Consider a protein-rich meal.")
        
        return recommendations


if __name__ == "__main__":
    # Test health module
    async def test_health():
        health = HealthModule()
        
        # Log activity
        health.fitness.log_activity("running", 30, 300, distance=5.0)
        
        # Log meal
        health.nutrition.log_meal("Breakfast", [
            {"name": "Oatmeal", "calories": 200, "protein": 8, "carbs": 40, "fat": 3},
            {"name": "Banana", "calories": 100, "protein": 1, "carbs": 25, "fat": 0}
        ], meal_type="breakfast")
        
        # Add medication
        health.medication.add_medication(
            "med_001",
            "Vitamin D",
            "1000 IU",
            "daily",
            ["08:00"],
            "Take with food"
        )
        
        # Get summary
        summary = await health.get_health_summary()
        print(json.dumps(summary, indent=2))
    
    asyncio.run(test_health())
