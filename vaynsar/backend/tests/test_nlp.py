"""
Tests for NLP Engine
"""

import pytest
import asyncio
from core.nlp_engine import NLPEngine, IntentType, EmotionType


class TestNLPEngine:
    """Test NLP engine functionality"""
    
    @pytest.fixture
    def nlp_engine(self):
        """Create NLP engine instance"""
        return NLPEngine()
    
    @pytest.mark.asyncio
    async def test_intent_classification_command(self, nlp_engine):
        """Test command intent classification"""
        intent = await nlp_engine.classify_intent("Turn on the lights")
        assert intent == IntentType.COMMAND
    
    @pytest.mark.asyncio
    async def test_intent_classification_query(self, nlp_engine):
        """Test query intent classification"""
        intent = await nlp_engine.classify_intent("What's the weather?")
        assert intent == IntentType.QUERY
    
    @pytest.mark.asyncio
    async def test_entity_extraction(self, nlp_engine):
        """Test entity extraction"""
        entities = await nlp_engine.extract_entities("Turn on the living room lights")
        
        assert "devices" in entities
        assert "locations" in entities
        assert "light" in entities["devices"]
        assert "living room" in entities["locations"]
    
    def test_emotion_determination_urgent(self, nlp_engine):
        """Test urgent emotion detection"""
        emotion = nlp_engine.determine_emotion("Emergency! Help!", IntentType.COMMAND)
        assert emotion == EmotionType.URGENT
    
    def test_emotion_determination_calm(self, nlp_engine):
        """Test calm emotion detection"""
        emotion = nlp_engine.determine_emotion("What's the status?", IntentType.QUERY)
        assert emotion == EmotionType.CALM
    
    def test_conversation_history(self, nlp_engine):
        """Test conversation history management"""
        initial_length = len(nlp_engine.conversation_history)
        
        # Add message
        nlp_engine.conversation_history.append({
            "role": "user",
            "content": "Test message"
        })
        
        assert len(nlp_engine.conversation_history) == initial_length + 1
        
        # Clear history
        nlp_engine.clear_history()
        assert len(nlp_engine.conversation_history) == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
