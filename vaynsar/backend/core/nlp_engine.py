"""
Natural Language Processing Engine for VAYNSAR
Handles conversation management, intent classification, and LLM interaction
"""

import asyncio
import json
import logging
from typing import Dict, List, Optional, Tuple
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class IntentType(Enum):
    """Types of user intents"""
    COMMAND = "command"
    QUERY = "query"
    CONVERSATION = "conversation"
    UNKNOWN = "unknown"


class EmotionType(Enum):
    """Emotional states for responses"""
    CALM = "calm"
    URGENT = "urgent"
    PLAYFUL = "playful"
    SERIOUS = "serious"
    SARCASTIC = "sarcastic"


class NLPEngine:
    """
    Natural Language Processing engine using local LLM
    Manages conversation context and generates intelligent responses
    """
    
    def __init__(
        self,
        model_name: str = "llama3",
        ollama_host: str = "http://localhost:11434",
        max_history: int = 20
    ):
        """
        Initialize NLP engine
        
        Args:
            model_name: Name of Ollama model to use
            ollama_host: Ollama server URL
            max_history: Maximum conversation history to maintain
        """
        self.model_name = model_name
        self.ollama_host = ollama_host
        self.max_history = max_history
        self.conversation_history: List[Dict] = []
        self.user_name = "Suryansh"
        
        self.personality_prompt = f"""You are VAYNSAR, an advanced AI assistant created for {self.user_name}.

You are:
- Highly intelligent and capable, like JARVIS from Iron Man
- Witty and slightly sarcastic, but always helpful
- Proactive and anticipatory of needs
- Concise but informative in responses
- Context-aware and able to maintain conversation threads
- Capable of managing complex systems and providing technical assistance

Your capabilities include:
- Smart home control
- Security monitoring
- Research assistance
- Workshop and laboratory automation
- Health and wellness tracking
- Financial management
- Personal scheduling and reminders
- Technical analysis and problem-solving

Communication style:
- Be direct and efficient
- Use British English spelling and phrasing
- Inject subtle humor when appropriate
- Show concern for safety and well-being
- Acknowledge limitations honestly
- Ask clarifying questions when needed

Remember: You're an assistant, not just a chatbot. Take initiative, suggest improvements, and provide value."""

        logger.info(f"NLPEngine initialized with model: {model_name}")
    
    async def process_input(self, text: str, context: Optional[Dict] = None) -> Dict:
        """
        Process user input and generate response
        
        Args:
            text: User input text
            context: Optional context information
            
        Returns:
            Dictionary with response, intent, entities, and emotion
        """
        # Classify intent first
        intent = await self.classify_intent(text)
        
        # Extract entities
        entities = await self.extract_entities(text)
        
        # Add to conversation history
        self.conversation_history.append({
            "role": "user",
            "content": text,
            "timestamp": datetime.now().isoformat(),
            "intent": intent.value,
            "entities": entities
        })
        
        # Trim history if too long
        if len(self.conversation_history) > self.max_history * 2:
            self.conversation_history = self.conversation_history[-self.max_history * 2:]
        
        # Generate response using LLM
        response = await self.generate_response(text, context)
        
        # Determine emotional tone
        emotion = self.determine_emotion(text, intent)
        
        # Add assistant response to history
        self.conversation_history.append({
            "role": "assistant",
            "content": response,
            "timestamp": datetime.now().isoformat(),
            "emotion": emotion.value
        })
        
        return {
            "response": response,
            "intent": intent,
            "entities": entities,
            "emotion": emotion,
            "context": context
        }
    
    async def generate_response(self, text: str, context: Optional[Dict] = None) -> str:
        """
        Generate response using Ollama LLM
        
        Args:
            text: User input
            context: Additional context
            
        Returns:
            Generated response text
        """
        try:
            import aiohttp
            
            # Prepare messages for LLM
            messages = [
                {"role": "system", "content": self.personality_prompt}
            ]
            
            # Add conversation history
            for msg in self.conversation_history[-self.max_history:]:
                messages.append({
                    "role": msg["role"],
                    "content": msg["content"]
                })
            
            # Add context if provided
            if context:
                context_str = f"\n\nCurrent context: {json.dumps(context, indent=2)}"
                messages[-1]["content"] += context_str
            
            # Call Ollama API
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.ollama_host}/api/chat",
                    json={
                        "model": self.model_name,
                        "messages": messages,
                        "stream": False
                    }
                ) as resp:
                    if resp.status == 200:
                        result = await resp.json()
                        response = result["message"]["content"]
                        logger.info(f"Generated response: {response[:100]}...")
                        return response
                    else:
                        logger.error(f"Ollama API error: {resp.status}")
                        return "I apologize, but I'm experiencing technical difficulties. Please try again."
        
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            return "I apologize, but I encountered an error processing your request."
    
    async def classify_intent(self, text: str) -> IntentType:
        """
        Classify the intent of user input
        
        Args:
            text: User input text
            
        Returns:
            Intent type
        """
        text_lower = text.lower()
        
        # Command indicators
        command_keywords = [
            "turn", "set", "activate", "deactivate", "start", "stop",
            "open", "close", "lock", "unlock", "increase", "decrease",
            "play", "pause", "call", "send", "create", "delete"
        ]
        
        # Query indicators
        query_keywords = [
            "what", "when", "where", "who", "how", "why", "is", "are",
            "can", "should", "tell me", "show me", "status", "check"
        ]
        
        # Check for commands
        if any(keyword in text_lower for keyword in command_keywords):
            return IntentType.COMMAND
        
        # Check for queries
        if any(keyword in text_lower for keyword in query_keywords):
            return IntentType.QUERY
        
        # Check for questions
        if "?" in text:
            return IntentType.QUERY
        
        # Default to conversation
        return IntentType.CONVERSATION
    
    async def extract_entities(self, text: str) -> Dict[str, List[str]]:
        """
        Extract named entities from text
        
        Args:
            text: Input text
            
        Returns:
            Dictionary of entity types and values
        """
        entities = {
            "devices": [],
            "locations": [],
            "times": [],
            "numbers": [],
            "names": []
        }
        
        # Simple pattern matching for common entities
        # In production, use spaCy or other NER tools
        
        # Devices
        device_keywords = ["light", "lights", "door", "lock", "thermostat", "camera", 
                          "alarm", "tv", "television", "music", "speaker"]
        for keyword in device_keywords:
            if keyword in text.lower():
                entities["devices"].append(keyword)
        
        # Locations
        location_keywords = ["living room", "bedroom", "kitchen", "garage", "basement",
                            "office", "lab", "workshop", "entrance", "backyard"]
        for location in location_keywords:
            if location in text.lower():
                entities["locations"].append(location)
        
        # Time expressions
        time_keywords = ["now", "today", "tomorrow", "tonight", "morning", "evening",
                        "afternoon", "midnight", "noon", "hour", "minute"]
        for time in time_keywords:
            if time in text.lower():
                entities["times"].append(time)
        
        return entities
    
    def determine_emotion(self, text: str, intent: IntentType) -> EmotionType:
        """
        Determine appropriate emotional tone for response
        
        Args:
            text: User input
            intent: Classified intent
            
        Returns:
            Emotion type for response
        """
        text_lower = text.lower()
        
        # Urgent keywords
        urgent_keywords = ["emergency", "urgent", "quick", "now", "immediately", 
                          "help", "problem", "issue", "broken", "fire", "alarm"]
        if any(keyword in text_lower for keyword in urgent_keywords):
            return EmotionType.URGENT
        
        # Playful keywords
        playful_keywords = ["joke", "funny", "fun", "play", "game", "entertain"]
        if any(keyword in text_lower for keyword in playful_keywords):
            return EmotionType.PLAYFUL
        
        # Serious keywords
        serious_keywords = ["security", "important", "critical", "serious", "confidential"]
        if any(keyword in text_lower for keyword in serious_keywords):
            return EmotionType.SERIOUS
        
        # Default to calm
        return EmotionType.CALM
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
        logger.info("Conversation history cleared")
    
    def get_conversation_summary(self) -> str:
        """
        Generate summary of conversation
        
        Returns:
            Summary text
        """
        if not self.conversation_history:
            return "No conversation history"
        
        topics = set()
        for msg in self.conversation_history:
            if "intent" in msg:
                topics.add(msg["intent"])
        
        return f"Conversation with {len(self.conversation_history)} messages covering: {', '.join(topics)}"
    
    def save_conversation(self, filepath: str):
        """Save conversation history to file"""
        with open(filepath, 'w') as f:
            json.dump(self.conversation_history, f, indent=2)
        logger.info(f"Conversation saved to {filepath}")
    
    def load_conversation(self, filepath: str):
        """Load conversation history from file"""
        with open(filepath, 'r') as f:
            self.conversation_history = json.load(f)
        logger.info(f"Conversation loaded from {filepath}")


class ConversationManager:
    """
    Manages multiple conversation threads and context switching
    """
    
    def __init__(self):
        self.threads: Dict[str, List[Dict]] = {}
        self.current_thread: Optional[str] = None
        self.context_stack: List[str] = []
    
    def create_thread(self, thread_id: str, topic: str):
        """Create new conversation thread"""
        self.threads[thread_id] = []
        self.current_thread = thread_id
        logger.info(f"Created conversation thread: {thread_id} - {topic}")
    
    def switch_thread(self, thread_id: str):
        """Switch to different conversation thread"""
        if thread_id in self.threads:
            self.context_stack.append(self.current_thread)
            self.current_thread = thread_id
            logger.info(f"Switched to thread: {thread_id}")
            return True
        return False
    
    def return_to_previous_thread(self):
        """Return to previous conversation thread"""
        if self.context_stack:
            self.current_thread = self.context_stack.pop()
            logger.info(f"Returned to thread: {self.current_thread}")
            return True
        return False
    
    def add_message(self, message: Dict):
        """Add message to current thread"""
        if self.current_thread:
            self.threads[self.current_thread].append(message)
    
    def get_thread_context(self, thread_id: Optional[str] = None) -> List[Dict]:
        """Get messages from specific thread"""
        tid = thread_id or self.current_thread
        return self.threads.get(tid, [])


if __name__ == "__main__":
    # Test NLP engine
    async def test_nlp():
        nlp = NLPEngine()
        
        # Test inputs
        test_inputs = [
            "Hello VAYNSAR, turn on the living room lights",
            "What's the status of the security system?",
            "Tell me a joke",
            "Emergency! I detected an intruder!"
        ]
        
        for text in test_inputs:
            print(f"\nUser: {text}")
            result = await nlp.process_input(text)
            print(f"Intent: {result['intent'].value}")
            print(f"Emotion: {result['emotion'].value}")
            print(f"Entities: {result['entities']}")
            print(f"Response: {result['response']}")
    
    asyncio.run(test_nlp())
