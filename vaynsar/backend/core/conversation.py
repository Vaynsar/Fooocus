"""
Conversation Management for VAYNSAR
Handles dialogue flow, context management, and multi-turn interactions
"""

import asyncio
import json
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
from enum import Enum

logger = logging.getLogger(__name__)


class ConversationState(Enum):
    """States of conversation"""
    IDLE = "idle"
    LISTENING = "listening"
    PROCESSING = "processing"
    RESPONDING = "responding"
    WAITING_CONFIRMATION = "waiting_confirmation"
    EXECUTING_COMMAND = "executing_command"


@dataclass
class ConversationContext:
    """Context information for conversation"""
    user_name: str
    location: Optional[str] = None
    current_activity: Optional[str] = None
    recent_topics: List[str] = None
    pending_tasks: List[str] = None
    user_preferences: Dict[str, Any] = None
    environmental_data: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.recent_topics is None:
            self.recent_topics = []
        if self.pending_tasks is None:
            self.pending_tasks = []
        if self.user_preferences is None:
            self.user_preferences = {}
        if self.environmental_data is None:
            self.environmental_data = {}


@dataclass
class ConversationTurn:
    """Single turn in conversation"""
    timestamp: str
    role: str  # 'user' or 'assistant'
    content: str
    intent: Optional[str] = None
    entities: Optional[Dict] = None
    emotion: Optional[str] = None
    confidence: float = 1.0
    
    def to_dict(self):
        return asdict(self)


class TopicTracker:
    """
    Track conversation topics and manage topic transitions
    """
    
    def __init__(self, max_topics: int = 10):
        self.max_topics = max_topics
        self.topics: List[Dict] = []
        self.current_topic: Optional[str] = None
    
    def add_topic(self, topic: str, keywords: List[str]):
        """Add new topic to tracking"""
        self.topics.append({
            "topic": topic,
            "keywords": keywords,
            "start_time": datetime.now().isoformat(),
            "turn_count": 1
        })
        
        if len(self.topics) > self.max_topics:
            self.topics.pop(0)
        
        self.current_topic = topic
        logger.debug(f"Topic added: {topic}")
    
    def update_topic(self, topic: str):
        """Update existing topic"""
        for t in self.topics:
            if t["topic"] == topic:
                t["turn_count"] += 1
                self.current_topic = topic
                return
        
        # Topic not found, add it
        self.add_topic(topic, [])
    
    def detect_topic_shift(self, text: str, entities: Dict) -> bool:
        """
        Detect if conversation topic has shifted
        
        Args:
            text: Current user input
            entities: Extracted entities
            
        Returns:
            True if topic shift detected
        """
        if not self.current_topic:
            return False
        
        # Simple topic shift detection
        # In production, use more sophisticated methods
        current_keywords = []
        for t in self.topics:
            if t["topic"] == self.current_topic:
                current_keywords = t["keywords"]
                break
        
        text_lower = text.lower()
        keyword_match = any(kw in text_lower for kw in current_keywords)
        
        return not keyword_match
    
    def get_recent_topics(self, count: int = 5) -> List[str]:
        """Get recent conversation topics"""
        return [t["topic"] for t in self.topics[-count:]]


class ContextManager:
    """
    Manage conversation context and user preferences
    """
    
    def __init__(self):
        self.context = ConversationContext(user_name="Suryansh")
        self.short_term_memory: List[Dict] = []  # Recent interactions
        self.long_term_memory: Dict[str, Any] = {}  # Persistent knowledge
        self.max_short_term = 50
    
    def update_context(self, **kwargs):
        """Update context with new information"""
        for key, value in kwargs.items():
            if hasattr(self.context, key):
                setattr(self.context, key, value)
                logger.debug(f"Context updated: {key} = {value}")
    
    def add_to_short_term(self, info: Dict):
        """Add information to short-term memory"""
        info["timestamp"] = datetime.now().isoformat()
        self.short_term_memory.append(info)
        
        if len(self.short_term_memory) > self.max_short_term:
            self.short_term_memory.pop(0)
    
    def add_to_long_term(self, key: str, value: Any):
        """Store information in long-term memory"""
        self.long_term_memory[key] = {
            "value": value,
            "timestamp": datetime.now().isoformat()
        }
        logger.info(f"Long-term memory updated: {key}")
    
    def retrieve_relevant_context(self, query: str) -> Dict:
        """
        Retrieve context relevant to current query
        
        Args:
            query: Current user query
            
        Returns:
            Relevant context information
        """
        relevant = {
            "user": self.context.user_name,
            "location": self.context.location,
            "recent_activity": self.context.current_activity,
            "recent_topics": self.context.recent_topics[-3:],
        }
        
        # Search short-term memory
        query_lower = query.lower()
        for memory in reversed(self.short_term_memory[-10:]):
            if "content" in memory and query_lower in memory["content"].lower():
                relevant["recent_mention"] = memory["content"]
                break
        
        return relevant
    
    def clear_short_term(self):
        """Clear short-term memory"""
        self.short_term_memory = []
        logger.info("Short-term memory cleared")
    
    def save_to_file(self, filepath: str):
        """Save context to file"""
        data = {
            "context": asdict(self.context),
            "long_term_memory": self.long_term_memory
        }
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
        logger.info(f"Context saved to {filepath}")
    
    def load_from_file(self, filepath: str):
        """Load context from file"""
        try:
            with open(filepath, 'r') as f:
                data = json.load(f)
            
            self.context = ConversationContext(**data["context"])
            self.long_term_memory = data.get("long_term_memory", {})
            logger.info(f"Context loaded from {filepath}")
        except Exception as e:
            logger.error(f"Error loading context: {e}")


class DialogueManager:
    """
    Main dialogue management system
    Coordinates conversation flow and state management
    """
    
    def __init__(self):
        self.state = ConversationState.IDLE
        self.context_manager = ContextManager()
        self.topic_tracker = TopicTracker()
        self.conversation_history: List[ConversationTurn] = []
        self.pending_confirmation: Optional[Dict] = None
        self.max_history = 100
    
    def add_turn(self, turn: ConversationTurn):
        """Add conversation turn to history"""
        self.conversation_history.append(turn)
        
        if len(self.conversation_history) > self.max_history:
            self.conversation_history.pop(0)
        
        # Update context
        self.context_manager.add_to_short_term({
            "role": turn.role,
            "content": turn.content,
            "intent": turn.intent
        })
    
    def set_state(self, state: ConversationState):
        """Set conversation state"""
        logger.debug(f"State transition: {self.state.value} -> {state.value}")
        self.state = state
    
    async def handle_user_input(
        self,
        text: str,
        intent: str,
        entities: Dict,
        nlp_engine
    ) -> Dict:
        """
        Handle user input and manage dialogue flow
        
        Args:
            text: User input text
            intent: Classified intent
            entities: Extracted entities
            nlp_engine: NLP engine instance
            
        Returns:
            Response dictionary
        """
        self.set_state(ConversationState.PROCESSING)
        
        # Create conversation turn
        turn = ConversationTurn(
            timestamp=datetime.now().isoformat(),
            role="user",
            content=text,
            intent=intent,
            entities=entities
        )
        self.add_turn(turn)
        
        # Check for topic shift
        if self.topic_tracker.detect_topic_shift(text, entities):
            logger.info("Topic shift detected")
            # Could ask for confirmation to switch topics
        
        # Check if waiting for confirmation
        if self.state == ConversationState.WAITING_CONFIRMATION:
            response = await self._handle_confirmation(text)
            return response
        
        # Get relevant context
        context = self.context_manager.retrieve_relevant_context(text)
        
        # Generate response
        response = await nlp_engine.process_input(text, context)
        
        # Create assistant turn
        assistant_turn = ConversationTurn(
            timestamp=datetime.now().isoformat(),
            role="assistant",
            content=response["response"],
            emotion=response.get("emotion", {}).value if hasattr(response.get("emotion", {}), "value") else None
        )
        self.add_turn(assistant_turn)
        
        # Check if need confirmation
        if intent == "command" and self._requires_confirmation(text):
            self.pending_confirmation = {
                "command": text,
                "intent": intent,
                "entities": entities
            }
            self.set_state(ConversationState.WAITING_CONFIRMATION)
            response["needs_confirmation"] = True
        
        self.set_state(ConversationState.RESPONDING)
        
        return response
    
    def _requires_confirmation(self, text: str) -> bool:
        """
        Check if command requires user confirmation
        
        Args:
            text: Command text
            
        Returns:
            True if confirmation needed
        """
        critical_keywords = [
            "delete", "remove", "unlock", "disable", "shutdown",
            "transfer", "send money", "purchase"
        ]
        
        return any(keyword in text.lower() for keyword in critical_keywords)
    
    async def _handle_confirmation(self, text: str) -> Dict:
        """
        Handle confirmation response
        
        Args:
            text: User response (yes/no)
            
        Returns:
            Response dictionary
        """
        text_lower = text.lower()
        
        if any(word in text_lower for word in ["yes", "confirm", "proceed", "do it"]):
            # User confirmed
            response = {
                "response": "Confirmed. Executing command.",
                "confirmed": True,
                "command": self.pending_confirmation
            }
            self.pending_confirmation = None
            self.set_state(ConversationState.EXECUTING_COMMAND)
            
        elif any(word in text_lower for word in ["no", "cancel", "stop", "nevermind"]):
            # User cancelled
            response = {
                "response": "Command cancelled.",
                "confirmed": False
            }
            self.pending_confirmation = None
            self.set_state(ConversationState.IDLE)
            
        else:
            # Unclear response
            response = {
                "response": "I need a clear confirmation. Please say 'yes' to proceed or 'no' to cancel.",
                "needs_clarification": True
            }
        
        return response
    
    def generate_clarifying_question(self, intent: str, entities: Dict) -> str:
        """
        Generate clarifying question for ambiguous requests
        
        Args:
            intent: User intent
            entities: Extracted entities
            
        Returns:
            Clarifying question
        """
        if not entities.get("devices") and intent == "command":
            return "Which device would you like me to control?"
        
        if not entities.get("locations") and entities.get("devices"):
            return f"In which room would you like me to control the {entities['devices'][0]}?"
        
        if not entities.get("times") and intent == "command":
            return "When would you like me to do that?"
        
        return "Could you please provide more details?"
    
    def get_conversation_summary(self, last_n: int = 10) -> str:
        """
        Get summary of recent conversation
        
        Args:
            last_n: Number of recent turns to include
            
        Returns:
            Conversation summary
        """
        recent = self.conversation_history[-last_n:]
        
        summary = []
        for turn in recent:
            prefix = "User" if turn.role == "user" else "VAYNSAR"
            summary.append(f"{prefix}: {turn.content}")
        
        return "\n".join(summary)
    
    def reset_conversation(self):
        """Reset conversation state"""
        self.conversation_history = []
        self.context_manager.clear_short_term()
        self.topic_tracker = TopicTracker()
        self.pending_confirmation = None
        self.set_state(ConversationState.IDLE)
        logger.info("Conversation reset")


if __name__ == "__main__":
    # Test dialogue manager
    async def test_dialogue():
        from nlp_engine import NLPEngine
        
        dialogue = DialogueManager()
        nlp = NLPEngine()
        
        # Simulate conversation
        inputs = [
            ("Turn on the lights", "command", {"devices": ["lights"]}),
            ("Which lights?", "query", {}),
            ("Living room", "command", {"locations": ["living room"]}),
        ]
        
        for text, intent, entities in inputs:
            print(f"\nUser: {text}")
            response = await dialogue.handle_user_input(text, intent, entities, nlp)
            print(f"VAYNSAR: {response['response']}")
        
        print(f"\n--- Conversation Summary ---")
        print(dialogue.get_conversation_summary())
    
    asyncio.run(test_dialogue())
