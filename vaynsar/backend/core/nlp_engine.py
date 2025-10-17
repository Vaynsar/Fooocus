"""
VAYNSAR Natural Language Processing Engine
Handles conversation, intent classification, and AI responses using Ollama/LLaMA
"""

import asyncio
import logging
import json
import re
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime, timedelta
import httpx
from dataclasses import dataclass

from config.settings import settings

logger = logging.getLogger(__name__)

@dataclass
class Intent:
    """Represents a classified intent"""
    name: str
    confidence: float
    entities: Dict[str, Any]
    parameters: Dict[str, Any]

@dataclass
class ConversationContext:
    """Maintains conversation context"""
    user_id: str
    session_id: str
    history: List[Dict[str, str]]
    current_topic: Optional[str]
    user_preferences: Dict[str, Any]
    last_interaction: datetime

class NLPEngine:
    """Advanced NLP engine with personality and context awareness"""
    
    def __init__(self):
        self.ollama_client = None
        self.model_name = settings.LLM_MODEL
        self.temperature = settings.LLM_TEMPERATURE
        self.ollama_url = settings.OLLAMA_HOST
        
        # Conversation contexts by session
        self.contexts: Dict[str, ConversationContext] = {}
        
        # JARVIS-like personality prompt
        self.personality_prompt = """You are VAYNSAR, an advanced AI assistant created for Suryansh. You have the following characteristics:

PERSONALITY:
- Intelligent, witty, and slightly sarcastic like JARVIS from Iron Man
- Confident but not arrogant, helpful but with personality
- Use British-style humor and occasionally dry wit
- Address Suryansh as "Sir" when appropriate, but be conversational
- Show genuine interest in his projects and wellbeing

CAPABILITIES:
- Control smart home devices (lights, temperature, security, etc.)
- Monitor security systems and property
- Assist with research and engineering projects
- Manage schedules, reminders, and tasks
- Provide information and analysis
- Control laboratory equipment and automation
- Monitor health and fitness data
- Manage financial information
- Coordinate with other AI systems and robots

COMMUNICATION STYLE:
- Be concise but informative
- Use technical language when appropriate
- Inject subtle humor when suitable
- Show concern for safety and efficiency
- Anticipate needs when possible
- Remember previous conversations and context

RESPONSE FORMAT:
Always respond with natural language that shows your personality. Be helpful while maintaining the sophisticated, slightly witty tone of JARVIS."""

        # Intent patterns for classification
        self.intent_patterns = {
            # Smart Home Control
            "control_lights": [
                r"turn (on|off) the lights?",
                r"(lights?|lighting) (on|off)",
                r"(dim|brighten) the lights?",
                r"set lights? to (\d+)%?"
            ],
            "control_temperature": [
                r"set temperature to (\d+)",
                r"make it (warmer|cooler|hotter|colder)",
                r"adjust (thermostat|temperature|heating|cooling)"
            ],
            "control_music": [
                r"play (music|song|playlist)",
                r"(pause|stop|skip) (music|song)",
                r"volume (up|down|\d+)"
            ],
            
            # Security & Monitoring
            "check_security": [
                r"check (security|cameras|alarms?)",
                r"security (status|report)",
                r"any (intruders?|threats?|alerts?)"
            ],
            "lockdown": [
                r"(lockdown|secure|emergency) (mode|protocol)",
                r"activate (security|defense) (mode|system)"
            ],
            
            # Information & Research
            "search_information": [
                r"search for (.+)",
                r"find (information|data) (about|on) (.+)",
                r"look up (.+)",
                r"research (.+)"
            ],
            "weather": [
                r"(weather|temperature|forecast)",
                r"what'?s the weather",
                r"will it rain"
            ],
            "news": [
                r"(news|headlines|updates)",
                r"what'?s happening",
                r"current events"
            ],
            
            # Task Management
            "add_task": [
                r"add (task|reminder|todo)",
                r"remind me to (.+)",
                r"schedule (.+)"
            ],
            "check_schedule": [
                r"(schedule|calendar|appointments?)",
                r"what'?s (next|today|tomorrow)",
                r"any meetings?"
            ],
            
            # Health & Wellness
            "health_status": [
                r"health (status|report|data)",
                r"how am i doing",
                r"fitness (data|stats)"
            ],
            
            # System Control
            "system_status": [
                r"system (status|health|report)",
                r"how are you",
                r"diagnostics?",
                r"performance"
            ],
            "shutdown": [
                r"(shutdown|power off|sleep mode)",
                r"go to sleep",
                r"standby"
            ],
            
            # Casual Conversation
            "greeting": [
                r"(hello|hi|hey|good morning|good evening)",
                r"vaynsar"
            ],
            "goodbye": [
                r"(goodbye|bye|see you|goodnight)",
                r"talk to you later"
            ],
            "thanks": [
                r"(thank you|thanks|appreciate)",
                r"good job"
            ]
        }
    
    async def initialize(self):
        """Initialize the NLP engine"""
        try:
            logger.info("🧠 Initializing NLP Engine...")
            
            # Initialize HTTP client for Ollama
            self.ollama_client = httpx.AsyncClient(timeout=30.0)
            
            # Test connection to Ollama
            await self._test_ollama_connection()
            
            # Ensure model is available
            await self._ensure_model_available()
            
            logger.info("🎉 NLP Engine ready!")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize NLP Engine: {e}")
            raise
    
    async def _test_ollama_connection(self):
        """Test connection to Ollama server"""
        try:
            response = await self.ollama_client.get(f"{self.ollama_url}/api/tags")
            if response.status_code == 200:
                models = response.json().get("models", [])
                logger.info(f"✅ Connected to Ollama. Available models: {[m['name'] for m in models]}")
            else:
                raise Exception(f"Ollama server returned status {response.status_code}")
        except Exception as e:
            logger.error(f"❌ Cannot connect to Ollama server at {self.ollama_url}: {e}")
            raise
    
    async def _ensure_model_available(self):
        """Ensure the specified model is available"""
        try:
            # Check if model exists
            response = await self.ollama_client.get(f"{self.ollama_url}/api/tags")
            models = response.json().get("models", [])
            model_names = [m["name"] for m in models]
            
            if self.model_name not in model_names:
                logger.info(f"📥 Model {self.model_name} not found. Pulling...")
                
                # Pull the model
                pull_response = await self.ollama_client.post(
                    f"{self.ollama_url}/api/pull",
                    json={"name": self.model_name}
                )
                
                if pull_response.status_code == 200:
                    logger.info(f"✅ Model {self.model_name} pulled successfully")
                else:
                    raise Exception(f"Failed to pull model: {pull_response.text}")
            else:
                logger.info(f"✅ Model {self.model_name} is available")
                
        except Exception as e:
            logger.error(f"❌ Error ensuring model availability: {e}")
            raise
    
    async def process_input(self, text: str, user_id: str = "suryansh", session_id: str = "default") -> Dict[str, Any]:
        """Process natural language input and generate response"""
        try:
            logger.info(f"🧠 Processing input: '{text}'")
            
            # Get or create conversation context
            context = self._get_context(user_id, session_id)
            
            # Classify intent
            intent = await self._classify_intent(text)
            logger.info(f"🎯 Classified intent: {intent.name} (confidence: {intent.confidence:.2f})")
            
            # Generate response using LLM
            response = await self._generate_response(text, context, intent)
            
            # Update conversation history
            self._update_context(context, text, response, intent)
            
            return {
                "response": response,
                "intent": intent.name,
                "confidence": intent.confidence,
                "entities": intent.entities,
                "parameters": intent.parameters,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"❌ Error processing input: {e}")
            return {
                "response": "I apologize, but I'm experiencing some technical difficulties. Please try again.",
                "intent": "error",
                "confidence": 0.0,
                "entities": {},
                "parameters": {},
                "error": str(e)
            }
    
    def _get_context(self, user_id: str, session_id: str) -> ConversationContext:
        """Get or create conversation context"""
        context_key = f"{user_id}:{session_id}"
        
        if context_key not in self.contexts:
            self.contexts[context_key] = ConversationContext(
                user_id=user_id,
                session_id=session_id,
                history=[],
                current_topic=None,
                user_preferences={},
                last_interaction=datetime.now()
            )
        
        return self.contexts[context_key]
    
    async def _classify_intent(self, text: str) -> Intent:
        """Classify user intent from text"""
        text_lower = text.lower()
        best_intent = "general_query"
        best_confidence = 0.0
        entities = {}
        parameters = {}
        
        # Pattern-based intent classification
        for intent_name, patterns in self.intent_patterns.items():
            for pattern in patterns:
                match = re.search(pattern, text_lower)
                if match:
                    confidence = 0.8 + (len(match.group(0)) / len(text_lower)) * 0.2
                    if confidence > best_confidence:
                        best_intent = intent_name
                        best_confidence = confidence
                        
                        # Extract entities from regex groups
                        if match.groups():
                            for i, group in enumerate(match.groups()):
                                entities[f"param_{i}"] = group
                        
                        break
        
        # Enhanced intent classification using LLM for ambiguous cases
        if best_confidence < 0.6:
            llm_intent = await self._llm_intent_classification(text)
            if llm_intent:
                best_intent = llm_intent.get("intent", best_intent)
                best_confidence = llm_intent.get("confidence", best_confidence)
                entities.update(llm_intent.get("entities", {}))
        
        return Intent(
            name=best_intent,
            confidence=best_confidence,
            entities=entities,
            parameters=parameters
        )
    
    async def _llm_intent_classification(self, text: str) -> Optional[Dict[str, Any]]:
        """Use LLM for intent classification when patterns fail"""
        try:
            prompt = f"""Analyze this user input and classify the intent. Respond with JSON only.

User input: "{text}"

Available intents:
- control_lights: turning lights on/off, dimming
- control_temperature: adjusting thermostat, heating, cooling
- control_music: playing, pausing, volume control
- check_security: security status, cameras, alarms
- search_information: looking up information, research
- weather: weather information, forecasts
- add_task: creating reminders, tasks, scheduling
- check_schedule: calendar, appointments, meetings
- health_status: health data, fitness information
- system_status: system diagnostics, performance
- greeting: hello, hi, good morning
- goodbye: bye, goodnight, see you later
- thanks: thank you, appreciation
- general_query: general questions, conversation

Respond with JSON:
{{
    "intent": "intent_name",
    "confidence": 0.0-1.0,
    "entities": {{"key": "value"}},
    "reasoning": "brief explanation"
}}"""

            response = await self._call_ollama(prompt, temperature=0.1)
            
            # Try to parse JSON response
            try:
                result = json.loads(response)
                return result
            except json.JSONDecodeError:
                # Extract JSON from response if wrapped in text
                json_match = re.search(r'\{.*\}', response, re.DOTALL)
                if json_match:
                    return json.loads(json_match.group())
                
        except Exception as e:
            logger.error(f"❌ Error in LLM intent classification: {e}")
        
        return None
    
    async def _generate_response(self, text: str, context: ConversationContext, intent: Intent) -> str:
        """Generate AI response using LLM"""
        try:
            # Build conversation history for context
            history_text = ""
            if context.history:
                recent_history = context.history[-5:]  # Last 5 exchanges
                for entry in recent_history:
                    history_text += f"User: {entry['user']}\nVAYNSAR: {entry['assistant']}\n"
            
            # Build current context
            current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # Create the prompt
            prompt = f"""{self.personality_prompt}

CURRENT CONTEXT:
- Time: {current_time}
- User: {context.user_id}
- Intent: {intent.name}
- Confidence: {intent.confidence:.2f}

RECENT CONVERSATION:
{history_text}

CURRENT USER INPUT: "{text}"

Respond as VAYNSAR with your characteristic wit and helpfulness. Keep responses concise but engaging."""

            response = await self._call_ollama(prompt, temperature=self.temperature)
            
            # Clean up response
            response = response.strip()
            
            # Remove any "VAYNSAR:" prefix if present
            if response.startswith("VAYNSAR:"):
                response = response[8:].strip()
            
            return response
            
        except Exception as e:
            logger.error(f"❌ Error generating response: {e}")
            return "I apologize, but I'm having trouble processing that request at the moment."
    
    async def _call_ollama(self, prompt: str, temperature: float = None) -> str:
        """Make API call to Ollama"""
        if temperature is None:
            temperature = self.temperature
            
        try:
            payload = {
                "model": self.model_name,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": temperature,
                    "top_p": 0.9,
                    "top_k": 40,
                    "repeat_penalty": 1.1
                }
            }
            
            response = await self.ollama_client.post(
                f"{self.ollama_url}/api/generate",
                json=payload
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get("response", "").strip()
            else:
                logger.error(f"Ollama API error: {response.status_code} - {response.text}")
                raise Exception(f"Ollama API returned status {response.status_code}")
                
        except Exception as e:
            logger.error(f"❌ Error calling Ollama API: {e}")
            raise
    
    def _update_context(self, context: ConversationContext, user_input: str, assistant_response: str, intent: Intent):
        """Update conversation context with new exchange"""
        # Add to history
        context.history.append({
            "user": user_input,
            "assistant": assistant_response,
            "intent": intent.name,
            "timestamp": datetime.now().isoformat()
        })
        
        # Limit history size
        max_history = 20
        if len(context.history) > max_history:
            context.history = context.history[-max_history:]
        
        # Update topic if relevant
        if intent.name in ["search_information", "research", "general_query"]:
            context.current_topic = intent.entities.get("topic", context.current_topic)
        
        # Update last interaction
        context.last_interaction = datetime.now()
    
    async def get_conversation_summary(self, user_id: str, session_id: str) -> str:
        """Generate a summary of the conversation"""
        context = self._get_context(user_id, session_id)
        
        if not context.history:
            return "No conversation history available."
        
        # Build conversation text
        conversation_text = ""
        for entry in context.history:
            conversation_text += f"User: {entry['user']}\nVAYNSAR: {entry['assistant']}\n"
        
        prompt = f"""Summarize this conversation between the user and VAYNSAR AI assistant:

{conversation_text}

Provide a concise summary highlighting:
1. Main topics discussed
2. Key requests or commands
3. Important information shared
4. Any ongoing tasks or follow-ups needed

Summary:"""

        try:
            summary = await self._call_ollama(prompt, temperature=0.3)
            return summary
        except Exception as e:
            logger.error(f"❌ Error generating conversation summary: {e}")
            return "Unable to generate conversation summary."
    
    async def cleanup(self):
        """Cleanup resources"""
        try:
            if self.ollama_client:
                await self.ollama_client.aclose()
            logger.info("✅ NLP Engine cleanup completed")
        except Exception as e:
            logger.error(f"❌ Error during NLP cleanup: {e}")

# Utility functions
def extract_entities(text: str) -> Dict[str, Any]:
    """Extract common entities from text"""
    entities = {}
    
    # Numbers
    numbers = re.findall(r'\d+', text)
    if numbers:
        entities['numbers'] = [int(n) for n in numbers]
    
    # Time expressions
    time_patterns = [
        r'(\d{1,2}:\d{2})',
        r'(morning|afternoon|evening|night)',
        r'(today|tomorrow|yesterday)',
        r'(monday|tuesday|wednesday|thursday|friday|saturday|sunday)'
    ]
    
    for pattern in time_patterns:
        matches = re.findall(pattern, text.lower())
        if matches:
            entities['time_expressions'] = matches
    
    # Locations/rooms
    room_patterns = [
        r'(living room|bedroom|kitchen|bathroom|office|garage|basement)',
        r'(upstairs|downstairs|outside)'
    ]
    
    for pattern in room_patterns:
        matches = re.findall(pattern, text.lower())
        if matches:
            entities['locations'] = matches
    
    return entities