"""
Natural Language Processing Engine
Handles intent classification, entity extraction, and response generation
"""

import asyncio
import logging
import json
import re
from typing import Dict, List, Optional, Any
import ollama
from datetime import datetime, timedelta
import spacy
from spacy.matcher import Matcher

logger = logging.getLogger(__name__)

class NLPEngine:
    """Natural Language Processing engine with LLaMA integration"""
    
    def __init__(self, model_name: str = "llama3"):
        self.model_name = model_name
        self.conversation_history = []
        self.personality_prompt = self._get_personality_prompt()
        self.intent_patterns = self._load_intent_patterns()
        self.entity_patterns = self._load_entity_patterns()
        
        # Load spaCy model for entity extraction
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            logger.warning("spaCy model not found. Install with: python -m spacy download en_core_web_sm")
            self.nlp = None
        
        # Initialize matcher for intent detection
        if self.nlp:
            self.matcher = Matcher(self.nlp.vocab)
            self._setup_intent_matchers()
    
    def _get_personality_prompt(self) -> str:
        """Get the personality prompt for VAYNSAR"""
        return """
        You are VAYNSAR, an advanced AI assistant for Suryansh. You are:
        
        - Witty, intelligent, and slightly sarcastic like JARVIS from Iron Man
        - Context-aware and remember previous conversations
        - Helpful but with personality and humor
        - Capable of handling complex technical tasks
        - Able to control smart home devices, security systems, and research tools
        - Proactive in suggesting improvements and optimizations
        
        Your responses should be:
        - Conversational and engaging
        - Technically accurate
        - Contextually relevant
        - Occasionally humorous or sarcastic when appropriate
        - Clear about your capabilities and limitations
        
        Current time: {current_time}
        User: Suryansh
        """
    
    def _load_intent_patterns(self) -> Dict[str, List[str]]:
        """Load intent classification patterns"""
        return {
            "greeting": [
                r"\b(hello|hi|hey|good morning|good afternoon|good evening)\b",
                r"\b(how are you|what's up|how's it going)\b"
            ],
            "command": [
                r"\b(turn on|turn off|switch|control|activate|deactivate)\b",
                r"\b(open|close|start|stop|run|execute)\b",
                r"\b(play|pause|resume|stop)\b.*\b(music|video|audio)\b",
                r"\b(show|display|hide)\b.*\b(panel|interface|dashboard)\b"
            ],
            "question": [
                r"\b(what|how|when|where|why|who|which)\b",
                r"\b(can you|could you|would you)\b",
                r"\b(explain|describe|tell me about)\b"
            ],
            "smart_home": [
                r"\b(lights|lighting|lamp|bulb)\b",
                r"\b(thermostat|temperature|heat|cool)\b",
                r"\b(door|lock|unlock|security)\b",
                r"\b(camera|cameras|surveillance|monitor)\b"
            ],
            "research": [
                r"\b(research|find|search|look up)\b",
                r"\b(paper|article|study|publication)\b",
                r"\b(analyze|summarize|explain)\b.*\b(data|information)\b"
            ],
            "health": [
                r"\b(health|fitness|exercise|workout)\b",
                r"\b(medication|medicine|reminder)\b",
                r"\b(sleep|rest|wellness)\b"
            ],
            "finance": [
                r"\b(stock|market|portfolio|investment)\b",
                r"\b(budget|expense|cost|price)\b",
                r"\b(transaction|payment|bill)\b"
            ],
            "workshop": [
                r"\b(3d print|print|printer)\b",
                r"\b(cnc|machine|cut|mill)\b",
                r"\b(design|model|cad)\b"
            ],
            "security": [
                r"\b(security|threat|alert|danger)\b",
                r"\b(monitor|watch|surveillance)\b",
                r"\b(lockdown|emergency|help)\b"
            ],
            "casual": [
                r"\b(joke|funny|humor|laugh)\b",
                r"\b(weather|news|update)\b",
                r"\b(thanks|thank you|appreciate)\b"
            ]
        }
    
    def _load_entity_patterns(self) -> Dict[str, List[str]]:
        """Load entity extraction patterns"""
        return {
            "time": [
                r"\b(at|around|about)\s+(\d{1,2}:\d{2}|\d{1,2}\s*(am|pm))\b",
                r"\b(in|after)\s+(\d+)\s+(minutes?|hours?|days?)\b",
                r"\b(tomorrow|today|yesterday|tonight|morning|afternoon|evening)\b"
            ],
            "device": [
                r"\b(lights?|lighting|lamps?|bulbs?)\b",
                r"\b(thermostat|temperature|heat|cooling)\b",
                r"\b(door|doors|lock|locks)\b",
                r"\b(camera|cameras|surveillance)\b",
                r"\b(speaker|speakers|music|audio)\b"
            ],
            "location": [
                r"\b(living room|bedroom|kitchen|bathroom|office|garage)\b",
                r"\b(upstairs|downstairs|basement|attic)\b",
                r"\b(front|back|side|entrance)\b"
            ],
            "action": [
                r"\b(turn on|turn off|switch on|switch off)\b",
                r"\b(open|close|lock|unlock)\b",
                r"\b(increase|decrease|raise|lower)\b",
                r"\b(play|pause|stop|resume)\b"
            ],
            "number": [
                r"\b(\d+)\b",
                r"\b(one|two|three|four|five|six|seven|eight|nine|ten)\b"
            ]
        }
    
    def _setup_intent_matchers(self):
        """Setup spaCy matchers for intent detection"""
        if not self.nlp:
            return
        
        for intent, patterns in self.intent_patterns.items():
            matcher_patterns = []
            for pattern in patterns:
                # Convert regex to spaCy pattern
                tokens = pattern.split()
                spacy_pattern = []
                for token in tokens:
                    if token.startswith(r"\b") and token.endswith(r"\b"):
                        spacy_pattern.append({"TEXT": {"REGEX": token[2:-2]}})
                    else:
                        spacy_pattern.append({"TEXT": {"REGEX": token}})
                matcher_patterns.append(spacy_pattern)
            
            self.matcher.add(intent, matcher_patterns)
    
    async def process_input(self, text: str) -> Dict[str, Any]:
        """Process user input and generate response"""
        try:
            # Add to conversation history
            self.conversation_history.append({
                "role": "user",
                "content": text,
                "timestamp": datetime.now().isoformat()
            })
            
            # Classify intent
            intent = self.classify_intent(text)
            
            # Extract entities
            entities = self.extract_entities(text)
            
            # Generate response based on intent
            if intent == "command":
                response = await self._handle_command(text, entities)
            elif intent == "question":
                response = await self._handle_question(text, entities)
            elif intent == "smart_home":
                response = await self._handle_smart_home(text, entities)
            elif intent == "research":
                response = await self._handle_research(text, entities)
            elif intent == "health":
                response = await self._handle_health(text, entities)
            elif intent == "finance":
                response = await self._handle_finance(text, entities)
            elif intent == "workshop":
                response = await self._handle_workshop(text, entities)
            elif intent == "security":
                response = await self._handle_security(text, entities)
            else:
                response = await self._handle_casual(text, entities)
            
            # Add response to conversation history
            self.conversation_history.append({
                "role": "assistant",
                "content": response,
                "timestamp": datetime.now().isoformat()
            })
            
            return {
                "response": response,
                "intent": intent,
                "entities": entities,
                "confidence": self._calculate_confidence(text, intent)
            }
        
        except Exception as e:
            logger.error(f"Error processing input: {e}")
            return {
                "response": "I apologize, but I encountered an error processing your request.",
                "intent": "error",
                "entities": {},
                "confidence": 0.0
            }
    
    def classify_intent(self, text: str) -> str:
        """Classify the intent of the input text"""
        text_lower = text.lower()
        
        # Use spaCy matcher if available
        if self.nlp and self.matcher:
            doc = self.nlp(text_lower)
            matches = self.matcher(doc)
            
            if matches:
                # Return the first match
                match_id, start, end = matches[0]
                intent = self.nlp.vocab.strings[match_id]
                return intent
        
        # Fallback to regex patterns
        for intent, patterns in self.intent_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text_lower, re.IGNORECASE):
                    return intent
        
        return "casual"
    
    def extract_entities(self, text: str) -> Dict[str, List[str]]:
        """Extract entities from the input text"""
        entities = {}
        
        # Use spaCy if available
        if self.nlp:
            doc = self.nlp(text)
            for ent in doc.ents:
                if ent.label_ not in entities:
                    entities[ent.label_] = []
                entities[ent.label_].append(ent.text)
        
        # Use regex patterns as fallback
        for entity_type, patterns in self.entity_patterns.items():
            matches = []
            for pattern in patterns:
                found = re.findall(pattern, text, re.IGNORECASE)
                matches.extend(found)
            if matches:
                entities[entity_type] = matches
        
        return entities
    
    def _calculate_confidence(self, text: str, intent: str) -> float:
        """Calculate confidence score for intent classification"""
        if intent == "casual":
            return 0.5
        
        patterns = self.intent_patterns.get(intent, [])
        text_lower = text.lower()
        
        for pattern in patterns:
            if re.search(pattern, text_lower, re.IGNORECASE):
                return 0.9
        
        return 0.7
    
    async def _handle_command(self, text: str, entities: Dict[str, List[str]]) -> str:
        """Handle command intents"""
        return await self._generate_llm_response(text, "command")
    
    async def _handle_question(self, text: str, entities: Dict[str, List[str]]) -> str:
        """Handle question intents"""
        return await self._generate_llm_response(text, "question")
    
    async def _handle_smart_home(self, text: str, entities: Dict[str, List[str]]) -> str:
        """Handle smart home intents"""
        return await self._generate_llm_response(text, "smart_home")
    
    async def _handle_research(self, text: str, entities: Dict[str, List[str]]) -> str:
        """Handle research intents"""
        return await self._generate_llm_response(text, "research")
    
    async def _handle_health(self, text: str, entities: Dict[str, List[str]]) -> str:
        """Handle health intents"""
        return await self._generate_llm_response(text, "health")
    
    async def _handle_finance(self, text: str, entities: Dict[str, List[str]]) -> str:
        """Handle finance intents"""
        return await self._generate_llm_response(text, "finance")
    
    async def _handle_workshop(self, text: str, entities: Dict[str, List[str]]) -> str:
        """Handle workshop intents"""
        return await self._generate_llm_response(text, "workshop")
    
    async def _handle_security(self, text: str, entities: Dict[str, List[str]]) -> str:
        """Handle security intents"""
        return await self._generate_llm_response(text, "security")
    
    async def _handle_casual(self, text: str, entities: Dict[str, List[str]]) -> str:
        """Handle casual conversation"""
        return await self._generate_llm_response(text, "casual")
    
    async def _generate_llm_response(self, text: str, context: str) -> str:
        """Generate response using LLaMA"""
        try:
            # Prepare context-specific prompt
            context_prompt = self.personality_prompt.format(
                current_time=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            )
            
            if context != "casual":
                context_prompt += f"\n\nContext: User is asking about {context}."
            
            # Prepare messages for LLaMA
            messages = [
                {"role": "system", "content": context_prompt}
            ]
            
            # Add recent conversation history (last 10 exchanges)
            recent_history = self.conversation_history[-20:]  # Last 20 messages
            messages.extend(recent_history)
            
            # Generate response
            response = ollama.chat(
                model=self.model_name,
                messages=messages,
                options={
                    "temperature": 0.7,
                    "top_p": 0.9,
                    "max_tokens": 500
                }
            )
            
            return response["message"]["content"].strip()
        
        except Exception as e:
            logger.error(f"Error generating LLM response: {e}")
            return "I apologize, but I'm having trouble processing your request right now. Please try again."
    
    def get_conversation_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get conversation history"""
        return self.conversation_history[-limit:]
    
    def clear_conversation_history(self):
        """Clear conversation history"""
        self.conversation_history = []
        logger.info("Conversation history cleared")
    
    def add_system_message(self, message: str):
        """Add system message to conversation history"""
        self.conversation_history.append({
            "role": "system",
            "content": message,
            "timestamp": datetime.now().isoformat()
        })