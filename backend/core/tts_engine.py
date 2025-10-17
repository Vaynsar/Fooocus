"""
Text-to-Speech Engine using Piper TTS
Handles voice synthesis with emotion and tone modulation
"""

import asyncio
import logging
import io
import base64
import tempfile
import os
from typing import Optional, Dict, Any
import piper
import numpy as np
import soundfile as sf
from pathlib import Path

logger = logging.getLogger(__name__)

class VoiceSynthesis:
    """Text-to-Speech engine with emotion-based tone modulation"""
    
    def __init__(self, voice_model: str = "en_GB-alan-medium"):
        self.voice_model = voice_model
        self.model = None
        self.voice_config = self._get_voice_config()
        self.emotion_settings = self._get_emotion_settings()
        self.current_emotion = "calm"
        
    def _get_voice_config(self) -> Dict[str, Any]:
        """Get voice configuration settings"""
        return {
            "speaker_id": 0,
            "length_scale": 1.0,
            "noise_scale": 0.667,
            "noise_w": 0.8,
            "sentence_silence": 0.2,
            "sentence_silence_scale": 1.0
        }
    
    def _get_emotion_settings(self) -> Dict[str, Dict[str, Any]]:
        """Get emotion-based voice settings"""
        return {
            "calm": {
                "length_scale": 1.0,
                "noise_scale": 0.667,
                "noise_w": 0.8,
                "speed": 1.0,
                "pitch": 1.0
            },
            "urgent": {
                "length_scale": 0.8,
                "noise_scale": 0.8,
                "noise_w": 0.9,
                "speed": 1.2,
                "pitch": 1.1
            },
            "playful": {
                "length_scale": 1.1,
                "noise_scale": 0.5,
                "noise_w": 0.7,
                "speed": 1.1,
                "pitch": 1.05
            },
            "serious": {
                "length_scale": 0.9,
                "noise_scale": 0.6,
                "noise_w": 0.8,
                "speed": 0.9,
                "pitch": 0.95
            },
            "excited": {
                "length_scale": 0.85,
                "noise_scale": 0.7,
                "noise_w": 0.85,
                "speed": 1.15,
                "pitch": 1.08
            },
            "sad": {
                "length_scale": 1.2,
                "noise_scale": 0.4,
                "noise_w": 0.6,
                "speed": 0.8,
                "pitch": 0.9
            }
        }
    
    async def initialize(self):
        """Initialize the TTS model"""
        try:
            logger.info(f"Loading Piper TTS model: {self.voice_model}")
            
            # Download model if not exists
            model_path = self._get_model_path()
            if not model_path.exists():
                await self._download_model()
            
            # Load the model
            self.model = piper.PiperVoice.load(
                str(model_path),
                config_path=str(model_path.with_suffix(".json"))
            )
            
            logger.info("✅ Piper TTS model loaded successfully")
        
        except Exception as e:
            logger.error(f"❌ Failed to load Piper TTS model: {e}")
            # Fallback to basic TTS
            self.model = None
            logger.warning("Using fallback TTS (no audio generation)")
    
    def _get_model_path(self) -> Path:
        """Get the path to the voice model"""
        models_dir = Path("models/piper")
        models_dir.mkdir(parents=True, exist_ok=True)
        return models_dir / f"{self.voice_model}.onnx"
    
    async def _download_model(self):
        """Download the voice model"""
        # This would typically download from piper-tts repository
        # For now, we'll create a placeholder
        logger.info("Model download not implemented yet. Please download manually.")
    
    def set_emotion(self, emotion: str):
        """Set the current emotion for voice synthesis"""
        if emotion in self.emotion_settings:
            self.current_emotion = emotion
            logger.info(f"Voice emotion set to: {emotion}")
        else:
            logger.warning(f"Unknown emotion: {emotion}. Using 'calm' instead.")
            self.current_emotion = "calm"
    
    def detect_emotion_from_text(self, text: str) -> str:
        """Detect emotion from text content"""
        text_lower = text.lower()
        
        # Urgent keywords
        urgent_keywords = ["urgent", "emergency", "alert", "danger", "help", "quickly", "immediately"]
        if any(keyword in text_lower for keyword in urgent_keywords):
            return "urgent"
        
        # Excited keywords
        excited_keywords = ["great", "awesome", "amazing", "fantastic", "excellent", "wonderful"]
        if any(keyword in text_lower for keyword in excited_keywords):
            return "excited"
        
        # Playful keywords
        playful_keywords = ["joke", "funny", "laugh", "haha", "hehe", "lol"]
        if any(keyword in text_lower for keyword in playful_keywords):
            return "playful"
        
        # Sad keywords
        sad_keywords = ["sad", "sorry", "unfortunately", "disappointed", "upset"]
        if any(keyword in text_lower for keyword in sad_keywords):
            return "sad"
        
        # Serious keywords
        serious_keywords = ["important", "critical", "serious", "warning", "caution"]
        if any(keyword in text_lower for keyword in serious_keywords):
            return "serious"
        
        return "calm"
    
    async def speak(self, text: str, emotion: Optional[str] = None) -> str:
        """Generate speech from text"""
        try:
            if not self.model:
                logger.warning("TTS model not loaded. Cannot generate speech.")
                return ""
            
            # Detect emotion if not specified
            if emotion is None:
                emotion = self.detect_emotion_from_text(text)
            
            # Set emotion
            self.set_emotion(emotion)
            
            # Get emotion settings
            settings = self.emotion_settings[self.current_emotion]
            
            # Update voice config with emotion settings
            config = self.voice_config.copy()
            config.update({
                "length_scale": settings["length_scale"],
                "noise_scale": settings["noise_scale"],
                "noise_w": settings["noise_w"]
            })
            
            # Generate audio
            audio_data = self.model.synthesize(text, **config)
            
            # Convert to base64 for transmission
            audio_base64 = self._audio_to_base64(audio_data)
            
            logger.info(f"Generated speech for text: '{text[:50]}...' with emotion: {emotion}")
            return audio_base64
        
        except Exception as e:
            logger.error(f"Error generating speech: {e}")
            return ""
    
    def _audio_to_base64(self, audio_data: np.ndarray) -> str:
        """Convert audio data to base64 string"""
        try:
            # Convert to 16-bit PCM
            audio_int16 = (audio_data * 32767).astype(np.int16)
            
            # Create temporary file
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_file:
                sf.write(temp_file.name, audio_int16, 22050)  # Piper uses 22kHz
                
                # Read file and encode
                with open(temp_file.name, "rb") as f:
                    audio_bytes = f.read()
                
                # Clean up
                os.unlink(temp_file.name)
            
            return base64.b64encode(audio_bytes).decode('utf-8')
        
        except Exception as e:
            logger.error(f"Error converting audio to base64: {e}")
            return ""
    
    def _base64_to_audio(self, audio_base64: str) -> np.ndarray:
        """Convert base64 string to audio data"""
        try:
            audio_bytes = base64.b64decode(audio_base64)
            
            # Create temporary file
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_file:
                temp_file.write(audio_bytes)
                temp_file.flush()
                
                # Read audio data
                audio_data, sample_rate = sf.read(temp_file.name)
                
                # Clean up
                os.unlink(temp_file.name)
            
            return audio_data, sample_rate
        
        except Exception as e:
            logger.error(f"Error converting base64 to audio: {e}")
            return np.array([]), 22050
    
    async def speak_with_effects(self, text: str, effects: Dict[str, Any] = None) -> str:
        """Generate speech with custom effects"""
        if effects is None:
            effects = {}
        
        # Apply custom effects to voice config
        config = self.voice_config.copy()
        config.update(effects)
        
        try:
            if not self.model:
                return ""
            
            audio_data = self.model.synthesize(text, **config)
            return self._audio_to_base64(audio_data)
        
        except Exception as e:
            logger.error(f"Error generating speech with effects: {e}")
            return ""
    
    def get_available_emotions(self) -> list:
        """Get list of available emotions"""
        return list(self.emotion_settings.keys())
    
    def get_voice_info(self) -> Dict[str, Any]:
        """Get voice information"""
        return {
            "model": self.voice_model,
            "current_emotion": self.current_emotion,
            "available_emotions": self.get_available_emotions(),
            "config": self.voice_config,
            "emotion_settings": self.emotion_settings
        }
    
    def test_voice(self, text: str = "Hello, I am VAYNSAR, your AI assistant.") -> str:
        """Test voice generation"""
        return asyncio.run(self.speak(text, "calm"))
    
    def cleanup(self):
        """Cleanup resources"""
        if self.model:
            # Piper models don't need explicit cleanup
            pass
        logger.info("TTS engine cleaned up")