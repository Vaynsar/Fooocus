"""
VAYNSAR Conversation Manager
Orchestrates conversation flow between components
"""

import asyncio
import logging
from typing import Dict, Any, Optional
from datetime import datetime

from core.nlp_engine import NLPEngine
from core.tts_engine import VoiceSynthesis
from core.action_executor import ActionExecutor

logger = logging.getLogger(__name__)

class ConversationManager:
    """Manages conversation flow and coordinates between components"""
    
    def __init__(self, nlp_engine: NLPEngine, voice_synthesis: VoiceSynthesis, action_executor: ActionExecutor):
        self.nlp_engine = nlp_engine
        self.voice_synthesis = voice_synthesis
        self.action_executor = action_executor
        
        # Conversation state
        self.is_processing = False
        self.last_interaction = None
        
    async def process_input(self, text: str, input_type: str = "text", user_id: str = "suryansh", session_id: str = "default") -> Dict[str, Any]:
        """Process user input and generate appropriate response"""
        try:
            if self.is_processing:
                return {
                    "response": "I'm currently processing another request. Please wait a moment.",
                    "intent": "busy",
                    "audio_response": False
                }
            
            self.is_processing = True
            start_time = datetime.now()
            
            logger.info(f"💬 Processing {input_type} input: '{text}'")
            
            # Process through NLP engine
            nlp_result = await self.nlp_engine.process_input(text, user_id, session_id)
            
            intent = nlp_result.get("intent", "general_query")
            response_text = nlp_result.get("response", "I'm not sure how to respond to that.")
            
            # Execute actions if needed
            action_result = None
            if self._requires_action(intent):
                action_result = await self.action_executor.execute_command(
                    intent, 
                    nlp_result.get("entities", {}),
                    nlp_result.get("parameters", {})
                )
                
                # Update response based on action result
                if action_result and action_result.get("success"):
                    response_text = self._enhance_response_with_action(response_text, action_result)
                elif action_result and not action_result.get("success"):
                    response_text = f"I encountered an issue: {action_result.get('error', 'Unknown error')}"
            
            # Determine emotion for TTS
            emotion = self._determine_emotion(intent, action_result)
            
            # Generate audio response for voice inputs
            audio_generated = False
            if input_type == "voice":
                audio_generated = await self.voice_synthesis.speak(response_text, emotion)
            
            processing_time = (datetime.now() - start_time).total_seconds()
            self.last_interaction = datetime.now()
            
            result = {
                "response": response_text,
                "intent": intent,
                "confidence": nlp_result.get("confidence", 0.0),
                "entities": nlp_result.get("entities", {}),
                "action_result": action_result,
                "emotion": emotion,
                "audio_response": audio_generated,
                "processing_time": processing_time,
                "timestamp": self.last_interaction.isoformat()
            }
            
            logger.info(f"✅ Processed in {processing_time:.2f}s - Intent: {intent}")
            return result
            
        except Exception as e:
            logger.error(f"❌ Error processing input: {e}")
            return {
                "response": "I apologize, but I encountered an error processing your request.",
                "intent": "error",
                "error": str(e),
                "audio_response": False
            }
        finally:
            self.is_processing = False
    
    def _requires_action(self, intent: str) -> bool:
        """Check if intent requires action execution"""
        action_intents = {
            "control_lights", "control_temperature", "control_music",
            "check_security", "lockdown", "add_task", "check_schedule",
            "search_information", "weather", "news", "health_status",
            "system_status"
        }
        return intent in action_intents
    
    def _enhance_response_with_action(self, response: str, action_result: Dict[str, Any]) -> str:
        """Enhance response with action execution results"""
        if not action_result or not action_result.get("success"):
            return response
        
        result_data = action_result.get("result", {})
        
        # Add specific enhancements based on action type
        if "status" in result_data:
            response += f" Current status: {result_data['status']}"
        
        if "value" in result_data:
            response += f" The value is {result_data['value']}"
        
        if "message" in result_data:
            response += f" {result_data['message']}"
        
        return response
    
    def _determine_emotion(self, intent: str, action_result: Optional[Dict[str, Any]]) -> str:
        """Determine appropriate emotion for response"""
        # Error conditions
        if action_result and not action_result.get("success"):
            return "concerned"
        
        # Intent-based emotions
        emotion_map = {
            "lockdown": "urgent",
            "check_security": "serious",
            "system_status": "calm",
            "greeting": "playful",
            "thanks": "playful",
            "goodbye": "calm",
            "control_lights": "calm",
            "control_temperature": "calm",
            "control_music": "playful",
            "weather": "calm",
            "news": "serious",
            "add_task": "calm",
            "search_information": "calm"
        }
        
        return emotion_map.get(intent, "calm")
    
    async def handle_emergency(self, emergency_type: str, details: Dict[str, Any] = None) -> Dict[str, Any]:
        """Handle emergency situations"""
        try:
            logger.warning(f"🚨 Emergency detected: {emergency_type}")
            
            # Set urgent emotion
            await self.voice_synthesis.set_emotion("urgent")
            
            # Execute emergency protocols
            emergency_result = await self.action_executor.execute_emergency_protocol(emergency_type, details)
            
            # Generate emergency response
            emergency_responses = {
                "security_breach": "Security breach detected. Initiating lockdown protocols.",
                "fire": "Fire alarm activated. Contacting emergency services and securing the premises.",
                "medical": "Medical emergency detected. Calling for immediate assistance.",
                "system_failure": "Critical system failure detected. Switching to backup systems.",
                "intruder": "Unauthorized access detected. Activating security measures."
            }
            
            response_text = emergency_responses.get(emergency_type, f"Emergency situation detected: {emergency_type}")
            
            # Speak emergency response
            await self.voice_synthesis.speak(response_text, "urgent")
            
            return {
                "response": response_text,
                "intent": "emergency",
                "emergency_type": emergency_type,
                "action_result": emergency_result,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"❌ Error handling emergency: {e}")
            return {
                "response": "Critical error in emergency handling system.",
                "intent": "emergency_error",
                "error": str(e)
            }
    
    async def get_status(self) -> Dict[str, Any]:
        """Get conversation manager status"""
        return {
            "is_processing": self.is_processing,
            "last_interaction": self.last_interaction.isoformat() if self.last_interaction else None,
            "components": {
                "nlp_engine": self.nlp_engine is not None,
                "voice_synthesis": self.voice_synthesis is not None,
                "action_executor": self.action_executor is not None
            }
        }