"""
Conversation Management System
Handles context-aware dialogue, memory, and conversation flow
"""

import asyncio
import logging
import json
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
import hashlib

logger = logging.getLogger(__name__)

@dataclass
class Message:
    """Represents a single message in the conversation"""
    role: str  # 'user', 'assistant', 'system'
    content: str
    timestamp: datetime
    message_id: str
    context: Optional[Dict[str, Any]] = None
    metadata: Optional[Dict[str, Any]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        data = asdict(self)
        data['timestamp'] = self.timestamp.isoformat()
        return data

@dataclass
class ConversationContext:
    """Represents the current conversation context"""
    topic: Optional[str] = None
    entities: Dict[str, List[str]] = None
    user_preferences: Dict[str, Any] = None
    current_task: Optional[str] = None
    mood: str = "neutral"
    urgency_level: int = 1  # 1-5 scale
    
    def __post_init__(self):
        if self.entities is None:
            self.entities = {}
        if self.user_preferences is None:
            self.user_preferences = {}

class ConversationManager:
    """Manages conversation context, memory, and flow"""
    
    def __init__(self, max_history: int = 100):
        self.max_history = max_history
        self.conversation_history: List[Message] = []
        self.current_context = ConversationContext()
        self.user_profile = self._load_user_profile()
        self.conversation_topics = []
        self.active_tasks = []
        
        # Conversation patterns and templates
        self.response_templates = self._load_response_templates()
        self.context_keywords = self._load_context_keywords()
        
    def _load_user_profile(self) -> Dict[str, Any]:
        """Load user profile and preferences"""
        return {
            "name": "Suryansh",
            "preferred_name": "Suryansh",
            "communication_style": "professional_friendly",
            "interests": ["technology", "AI", "engineering", "research"],
            "timezone": "UTC",
            "language": "en",
            "voice_preference": "calm",
            "response_length": "medium"
        }
    
    def _load_response_templates(self) -> Dict[str, List[str]]:
        """Load response templates for different contexts"""
        return {
            "greeting": [
                "Good to see you, {name}. How can I assist you today?",
                "Hello {name}, what would you like to work on?",
                "Greetings, {name}. Ready for another productive session?"
            ],
            "acknowledgment": [
                "Understood, {name}.",
                "I see, {name}.",
                "Got it, {name}.",
                "Noted, {name}."
            ],
            "confirmation": [
                "Absolutely, {name}.",
                "Certainly, {name}.",
                "Of course, {name}.",
                "I'll take care of that, {name}."
            ],
            "clarification": [
                "Could you clarify what you mean by {term}, {name}?",
                "I want to make sure I understand correctly, {name}. Are you referring to {context}?",
                "Just to be clear, {name}, you're asking about {topic}?"
            ],
            "apology": [
                "I apologize for the confusion, {name}.",
                "Sorry about that, {name}. Let me try again.",
                "My apologies, {name}. I misunderstood."
            ],
            "completion": [
                "Task completed, {name}.",
                "Done, {name}.",
                "All set, {name}.",
                "Mission accomplished, {name}."
            ]
        }
    
    def _load_context_keywords(self) -> Dict[str, List[str]]:
        """Load keywords for context detection"""
        return {
            "work": ["work", "project", "task", "meeting", "deadline", "presentation"],
            "personal": ["personal", "family", "friends", "hobby", "relax", "weekend"],
            "technical": ["code", "programming", "debug", "algorithm", "system", "database"],
            "research": ["research", "paper", "study", "analysis", "experiment", "data"],
            "health": ["health", "exercise", "fitness", "diet", "sleep", "wellness"],
            "finance": ["money", "budget", "investment", "stock", "expense", "financial"],
            "security": ["security", "threat", "alert", "monitor", "camera", "safety"],
            "home": ["home", "house", "room", "light", "temperature", "appliance"]
        }
    
    def add_user_message(self, content: str, context: Optional[Dict[str, Any]] = None) -> str:
        """Add a user message to the conversation"""
        message_id = self._generate_message_id(content)
        message = Message(
            role="user",
            content=content,
            timestamp=datetime.now(),
            message_id=message_id,
            context=context
        )
        
        self.conversation_history.append(message)
        self._update_context_from_message(message)
        self._cleanup_history()
        
        logger.info(f"Added user message: {content[:50]}...")
        return message_id
    
    def add_assistant_message(self, content: str, context: Optional[Dict[str, Any]] = None) -> str:
        """Add an assistant message to the conversation"""
        message_id = self._generate_message_id(content)
        message = Message(
            role="assistant",
            content=content,
            timestamp=datetime.now(),
            message_id=message_id,
            context=context
        )
        
        self.conversation_history.append(message)
        self._cleanup_history()
        
        logger.info(f"Added assistant message: {content[:50]}...")
        return message_id
    
    def add_system_message(self, content: str, context: Optional[Dict[str, Any]] = None) -> str:
        """Add a system message to the conversation"""
        message_id = self._generate_message_id(content)
        message = Message(
            role="system",
            content=content,
            timestamp=datetime.now(),
            message_id=message_id,
            context=context
        )
        
        self.conversation_history.append(message)
        self._cleanup_history()
        
        logger.info(f"Added system message: {content[:50]}...")
        return message_id
    
    def _generate_message_id(self, content: str) -> str:
        """Generate a unique message ID"""
        timestamp = datetime.now().isoformat()
        content_hash = hashlib.md5(content.encode()).hexdigest()[:8]
        return f"{timestamp}_{content_hash}"
    
    def _update_context_from_message(self, message: Message):
        """Update conversation context based on the message"""
        content_lower = message.content.lower()
        
        # Detect topic
        for topic, keywords in self.context_keywords.items():
            if any(keyword in content_lower for keyword in keywords):
                self.current_context.topic = topic
                break
        
        # Detect urgency
        urgent_keywords = ["urgent", "emergency", "asap", "immediately", "critical"]
        if any(keyword in content_lower for keyword in urgent_keywords):
            self.current_context.urgency_level = 5
        elif "important" in content_lower or "priority" in content_lower:
            self.current_context.urgency_level = 4
        else:
            self.current_context.urgency_level = 1
        
        # Detect mood
        positive_keywords = ["great", "awesome", "excellent", "wonderful", "amazing"]
        negative_keywords = ["bad", "terrible", "awful", "disappointed", "frustrated"]
        
        if any(keyword in content_lower for keyword in positive_keywords):
            self.current_context.mood = "positive"
        elif any(keyword in content_lower for keyword in negative_keywords):
            self.current_context.mood = "negative"
        else:
            self.current_context.mood = "neutral"
    
    def _cleanup_history(self):
        """Remove old messages to maintain max_history limit"""
        if len(self.conversation_history) > self.max_history:
            # Keep system messages and recent messages
            system_messages = [msg for msg in self.conversation_history if msg.role == "system"]
            recent_messages = self.conversation_history[-self.max_history + len(system_messages):]
            self.conversation_history = system_messages + recent_messages
    
    def get_conversation_history(self, limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """Get conversation history as list of dictionaries"""
        history = self.conversation_history
        if limit:
            history = history[-limit:]
        return [msg.to_dict() for msg in history]
    
    def get_recent_context(self, window_minutes: int = 30) -> List[Message]:
        """Get recent messages within specified time window"""
        cutoff_time = datetime.now() - timedelta(minutes=window_minutes)
        return [msg for msg in self.conversation_history if msg.timestamp >= cutoff_time]
    
    def get_context_summary(self) -> Dict[str, Any]:
        """Get a summary of the current conversation context"""
        recent_messages = self.get_recent_context(10)  # Last 10 minutes
        
        return {
            "current_topic": self.current_context.topic,
            "mood": self.current_context.mood,
            "urgency_level": self.current_context.urgency_level,
            "recent_message_count": len(recent_messages),
            "active_tasks": self.active_tasks,
            "conversation_topics": self.conversation_topics[-5:],  # Last 5 topics
            "user_preferences": self.user_profile
        }
    
    def start_task(self, task_name: str, description: str = "") -> str:
        """Start tracking a new task"""
        task_id = f"task_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        task = {
            "id": task_id,
            "name": task_name,
            "description": description,
            "start_time": datetime.now(),
            "status": "active"
        }
        self.active_tasks.append(task)
        logger.info(f"Started task: {task_name}")
        return task_id
    
    def complete_task(self, task_id: str, result: str = "") -> bool:
        """Mark a task as completed"""
        for task in self.active_tasks:
            if task["id"] == task_id:
                task["status"] = "completed"
                task["end_time"] = datetime.now()
                task["result"] = result
                logger.info(f"Completed task: {task['name']}")
                return True
        return False
    
    def get_active_tasks(self) -> List[Dict[str, Any]]:
        """Get list of active tasks"""
        return [task for task in self.active_tasks if task["status"] == "active"]
    
    def clear_conversation(self, keep_system: bool = True):
        """Clear conversation history"""
        if keep_system:
            self.conversation_history = [msg for msg in self.conversation_history if msg.role == "system"]
        else:
            self.conversation_history = []
        
        self.current_context = ConversationContext()
        self.active_tasks = []
        logger.info("Conversation history cleared")
    
    def export_conversation(self, filepath: str) -> bool:
        """Export conversation to JSON file"""
        try:
            data = {
                "conversation_history": self.get_conversation_history(),
                "context": asdict(self.current_context),
                "user_profile": self.user_profile,
                "active_tasks": self.active_tasks,
                "export_timestamp": datetime.now().isoformat()
            }
            
            with open(filepath, 'w') as f:
                json.dump(data, f, indent=2, default=str)
            
            logger.info(f"Conversation exported to {filepath}")
            return True
        
        except Exception as e:
            logger.error(f"Error exporting conversation: {e}")
            return False
    
    def import_conversation(self, filepath: str) -> bool:
        """Import conversation from JSON file"""
        try:
            with open(filepath, 'r') as f:
                data = json.load(f)
            
            # Restore conversation history
            self.conversation_history = []
            for msg_data in data.get("conversation_history", []):
                message = Message(
                    role=msg_data["role"],
                    content=msg_data["content"],
                    timestamp=datetime.fromisoformat(msg_data["timestamp"]),
                    message_id=msg_data["message_id"],
                    context=msg_data.get("context"),
                    metadata=msg_data.get("metadata")
                )
                self.conversation_history.append(message)
            
            # Restore context
            context_data = data.get("context", {})
            self.current_context = ConversationContext(**context_data)
            
            # Restore other data
            self.user_profile = data.get("user_profile", self._load_user_profile())
            self.active_tasks = data.get("active_tasks", [])
            
            logger.info(f"Conversation imported from {filepath}")
            return True
        
        except Exception as e:
            logger.error(f"Error importing conversation: {e}")
            return False
    
    def get_response_template(self, template_type: str) -> str:
        """Get a response template for the given type"""
        templates = self.response_templates.get(template_type, [])
        if not templates:
            return f"I understand, {self.user_profile['preferred_name']}."
        
        import random
        template = random.choice(templates)
        return template.format(name=self.user_profile['preferred_name'])
    
    def update_user_preference(self, key: str, value: Any):
        """Update user preference"""
        self.user_profile[key] = value
        logger.info(f"Updated user preference: {key} = {value}")
    
    def get_user_preference(self, key: str, default: Any = None) -> Any:
        """Get user preference value"""
        return self.user_profile.get(key, default)