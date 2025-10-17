"""
VAYNSAR Text-to-Speech Engine
Handles voice synthesis with emotion and personality
"""

import asyncio
import logging
import os
import tempfile
import subprocess
from typing import Optional, Dict, Any
import numpy as np
import sounddevice as sd
from pathlib import Path
import json

from config.settings import settings

logger = logging.getLogger(__name__)

class VoiceSynthesis:
    """Advanced text-to-speech system with emotion and personality"""
    
    def __init__(self):
        self.engine_type = settings.TTS_ENGINE  # 'piper' or 'coqui'
        self.voice_model = settings.TTS_VOICE
        self.speech_rate = settings.TTS_SPEED
        self.sample_rate = settings.SAMPLE_RATE
        
        # Emotion settings
        self.current_emotion = "calm"
        self.emotion_settings = {
            "calm": {
                "speed": 1.0,
                "pitch": 1.0,
                "volume": 0.8
            },
            "urgent": {
                "speed": 1.2,
                "pitch": 1.1,
                "volume": 1.0
            },
            "playful": {
                "speed": 0.9,
                "pitch": 1.05,
                "volume": 0.9
            },
            "serious": {
                "speed": 0.95,
                "pitch": 0.98,
                "volume": 0.85
            },
            "excited": {
                "speed": 1.1,
                "pitch": 1.08,
                "volume": 0.95
            },
            "concerned": {
                "speed": 0.9,
                "pitch": 0.95,
                "volume": 0.8
            }
        }
        
        # Piper-specific settings
        self.piper_executable = None
        self.piper_model_path = None
        
        # Coqui-specific settings
        self.coqui_model = None
        
        # Audio output settings
        self.output_device = None
        
    async def initialize(self):
        """Initialize the TTS engine"""
        try:
            logger.info("🗣️ Initializing Text-to-Speech Engine...")
            
            if self.engine_type == "piper":
                await self._initialize_piper()
            elif self.engine_type == "coqui":
                await self._initialize_coqui()
            else:
                raise ValueError(f"Unsupported TTS engine: {self.engine_type}")
            
            # Test audio output
            await self._test_audio_output()
            
            logger.info("🎉 Text-to-Speech Engine ready!")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize TTS Engine: {e}")
            raise
    
    async def _initialize_piper(self):
        """Initialize Piper TTS engine"""
        try:
            logger.info("🎵 Initializing Piper TTS...")
            
            # Check if Piper is installed
            try:
                result = subprocess.run(["piper", "--version"], 
                                      capture_output=True, text=True, timeout=10)
                if result.returncode == 0:
                    self.piper_executable = "piper"
                    logger.info(f"✅ Found Piper: {result.stdout.strip()}")
                else:
                    raise FileNotFoundError("Piper not found in PATH")
            except (FileNotFoundError, subprocess.TimeoutExpired):
                logger.warning("⚠️ Piper not found in PATH, trying local installation...")
                
                # Try to install Piper
                await self._install_piper()
            
            # Download voice model if needed
            await self._ensure_piper_model()
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize Piper: {e}")
            raise
    
    async def _install_piper(self):
        """Install Piper TTS if not available"""
        try:
            logger.info("📥 Installing Piper TTS...")
            
            # Create models directory
            models_dir = Path(settings.MODELS_DIR) / "piper"
            models_dir.mkdir(parents=True, exist_ok=True)
            
            # Download Piper binary (Linux x64)
            import httpx
            
            piper_url = "https://github.com/rhasspy/piper/releases/latest/download/piper_linux_x86_64.tar.gz"
            
            async with httpx.AsyncClient() as client:
                logger.info("Downloading Piper binary...")
                response = await client.get(piper_url)
                response.raise_for_status()
                
                # Save and extract
                import tarfile
                import io
                
                with tarfile.open(fileobj=io.BytesIO(response.content), mode="r:gz") as tar:
                    tar.extractall(models_dir)
                
                # Find the piper executable
                piper_path = models_dir / "piper" / "piper"
                if piper_path.exists():
                    piper_path.chmod(0o755)  # Make executable
                    self.piper_executable = str(piper_path)
                    logger.info("✅ Piper installed successfully")
                else:
                    raise FileNotFoundError("Piper executable not found after extraction")
                    
        except Exception as e:
            logger.error(f"❌ Failed to install Piper: {e}")
            raise
    
    async def _ensure_piper_model(self):
        """Ensure Piper voice model is available"""
        try:
            models_dir = Path(settings.MODELS_DIR) / "piper" / "voices"
            models_dir.mkdir(parents=True, exist_ok=True)
            
            # Model file paths
            model_file = models_dir / f"{self.voice_model}.onnx"
            config_file = models_dir / f"{self.voice_model}.onnx.json"
            
            if not model_file.exists() or not config_file.exists():
                logger.info(f"📥 Downloading voice model: {self.voice_model}")
                
                # Download from Piper voices repository
                base_url = "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0"
                
                import httpx
                async with httpx.AsyncClient() as client:
                    # Download model file
                    if not model_file.exists():
                        model_url = f"{base_url}/en/en_GB/alan/medium/en_GB-alan-medium.onnx"
                        logger.info("Downloading model file...")
                        response = await client.get(model_url)
                        response.raise_for_status()
                        model_file.write_bytes(response.content)
                    
                    # Download config file
                    if not config_file.exists():
                        config_url = f"{base_url}/en/en_GB/alan/medium/en_GB-alan-medium.onnx.json"
                        logger.info("Downloading config file...")
                        response = await client.get(config_url)
                        response.raise_for_status()
                        config_file.write_bytes(response.content)
                
                logger.info("✅ Voice model downloaded")
            
            self.piper_model_path = str(model_file)
            
        except Exception as e:
            logger.error(f"❌ Failed to ensure Piper model: {e}")
            raise
    
    async def _initialize_coqui(self):
        """Initialize Coqui TTS engine"""
        try:
            logger.info("🎵 Initializing Coqui TTS...")
            
            # Import Coqui TTS
            from TTS.api import TTS
            
            # Initialize with default English model
            self.coqui_model = TTS("tts_models/en/ljspeech/tacotron2-DDC")
            
            logger.info("✅ Coqui TTS initialized")
            
        except ImportError:
            logger.error("❌ Coqui TTS not installed. Install with: pip install coqui-tts")
            raise
        except Exception as e:
            logger.error(f"❌ Failed to initialize Coqui TTS: {e}")
            raise
    
    async def _test_audio_output(self):
        """Test audio output system"""
        try:
            # Get available audio devices
            devices = sd.query_devices()
            logger.info(f"Available audio devices: {len(devices)}")
            
            # Find default output device
            default_device = sd.default.device[1]  # Output device
            if default_device is not None:
                device_info = sd.query_devices(default_device)
                logger.info(f"Using audio device: {device_info['name']}")
                self.output_device = default_device
            else:
                logger.warning("⚠️ No default audio output device found")
            
            # Test with a short beep
            test_tone = np.sin(2 * np.pi * 440 * np.linspace(0, 0.1, int(0.1 * self.sample_rate)))
            sd.play(test_tone, samplerate=self.sample_rate, device=self.output_device)
            sd.wait()
            
            logger.info("✅ Audio output test successful")
            
        except Exception as e:
            logger.error(f"❌ Audio output test failed: {e}")
            # Don't raise - TTS can still work without audio output
    
    async def speak(self, text: str, emotion: str = None, save_file: str = None) -> bool:
        """Convert text to speech and play it"""
        try:
            if emotion:
                self.set_emotion(emotion)
            
            logger.info(f"🗣️ Speaking: '{text}' (emotion: {self.current_emotion})")
            
            # Generate audio
            audio_data = await self.synthesize(text)
            
            if audio_data is None:
                logger.error("❌ Failed to synthesize speech")
                return False
            
            # Save to file if requested
            if save_file:
                await self._save_audio(audio_data, save_file)
            
            # Play audio
            await self._play_audio(audio_data)
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Error in speak: {e}")
            return False
    
    async def synthesize(self, text: str) -> Optional[np.ndarray]:
        """Synthesize text to audio data"""
        try:
            # Preprocess text
            text = self._preprocess_text(text)
            
            if self.engine_type == "piper":
                return await self._synthesize_piper(text)
            elif self.engine_type == "coqui":
                return await self._synthesize_coqui(text)
            else:
                raise ValueError(f"Unsupported TTS engine: {self.engine_type}")
                
        except Exception as e:
            logger.error(f"❌ Error synthesizing speech: {e}")
            return None
    
    async def _synthesize_piper(self, text: str) -> Optional[np.ndarray]:
        """Synthesize speech using Piper"""
        try:
            if not self.piper_executable or not self.piper_model_path:
                raise Exception("Piper not properly initialized")
            
            # Get emotion settings
            emotion_config = self.emotion_settings.get(self.current_emotion, self.emotion_settings["calm"])
            
            # Create temporary files
            with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as text_file:
                text_file.write(text)
                text_file_path = text_file.name
            
            with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as audio_file:
                audio_file_path = audio_file.name
            
            try:
                # Build Piper command
                cmd = [
                    self.piper_executable,
                    "--model", self.piper_model_path,
                    "--output_file", audio_file_path
                ]
                
                # Add emotion-based parameters if supported
                # Note: Piper doesn't directly support emotion, but we can adjust speed
                
                # Run Piper
                process = await asyncio.create_subprocess_exec(
                    *cmd,
                    stdin=asyncio.subprocess.PIPE,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE
                )
                
                stdout, stderr = await process.communicate(input=text.encode())
                
                if process.returncode != 0:
                    logger.error(f"Piper error: {stderr.decode()}")
                    return None
                
                # Load generated audio
                import soundfile as sf
                audio_data, sample_rate = sf.read(audio_file_path)
                
                # Apply emotion modifications
                audio_data = self._apply_emotion_effects(audio_data, sample_rate, emotion_config)
                
                return audio_data
                
            finally:
                # Cleanup temporary files
                os.unlink(text_file_path)
                if os.path.exists(audio_file_path):
                    os.unlink(audio_file_path)
                
        except Exception as e:
            logger.error(f"❌ Error in Piper synthesis: {e}")
            return None
    
    async def _synthesize_coqui(self, text: str) -> Optional[np.ndarray]:
        """Synthesize speech using Coqui TTS"""
        try:
            if not self.coqui_model:
                raise Exception("Coqui TTS not properly initialized")
            
            # Create temporary file
            with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_file:
                temp_path = temp_file.name
            
            try:
                # Generate speech
                self.coqui_model.tts_to_file(text=text, file_path=temp_path)
                
                # Load generated audio
                import soundfile as sf
                audio_data, sample_rate = sf.read(temp_path)
                
                # Apply emotion effects
                emotion_config = self.emotion_settings.get(self.current_emotion, self.emotion_settings["calm"])
                audio_data = self._apply_emotion_effects(audio_data, sample_rate, emotion_config)
                
                return audio_data
                
            finally:
                if os.path.exists(temp_path):
                    os.unlink(temp_path)
                
        except Exception as e:
            logger.error(f"❌ Error in Coqui synthesis: {e}")
            return None
    
    def _preprocess_text(self, text: str) -> str:
        """Preprocess text for better speech synthesis"""
        # Remove or replace problematic characters
        text = text.replace("VAYNSAR:", "").strip()
        
        # Expand abbreviations
        abbreviations = {
            "Dr.": "Doctor",
            "Mr.": "Mister",
            "Mrs.": "Missus",
            "Ms.": "Miss",
            "Prof.": "Professor",
            "etc.": "etcetera",
            "vs.": "versus",
            "e.g.": "for example",
            "i.e.": "that is",
        }
        
        for abbr, expansion in abbreviations.items():
            text = text.replace(abbr, expansion)
        
        # Handle numbers (basic implementation)
        import re
        
        # Convert simple numbers to words
        number_words = {
            "0": "zero", "1": "one", "2": "two", "3": "three", "4": "four",
            "5": "five", "6": "six", "7": "seven", "8": "eight", "9": "nine",
            "10": "ten", "11": "eleven", "12": "twelve", "13": "thirteen",
            "14": "fourteen", "15": "fifteen", "16": "sixteen", "17": "seventeen",
            "18": "eighteen", "19": "nineteen", "20": "twenty"
        }
        
        for num, word in number_words.items():
            text = re.sub(r'\b' + num + r'\b', word, text)
        
        return text
    
    def _apply_emotion_effects(self, audio_data: np.ndarray, sample_rate: int, emotion_config: Dict[str, float]) -> np.ndarray:
        """Apply emotion-based audio effects"""
        try:
            # Speed adjustment
            speed_factor = emotion_config.get("speed", 1.0)
            if speed_factor != 1.0:
                # Simple time stretching (not pitch-preserving)
                new_length = int(len(audio_data) / speed_factor)
                audio_data = np.interp(
                    np.linspace(0, len(audio_data) - 1, new_length),
                    np.arange(len(audio_data)),
                    audio_data
                )
            
            # Volume adjustment
            volume_factor = emotion_config.get("volume", 1.0)
            audio_data = audio_data * volume_factor
            
            # Pitch adjustment (basic implementation)
            pitch_factor = emotion_config.get("pitch", 1.0)
            if pitch_factor != 1.0:
                # Simple pitch shifting using resampling (affects speed too)
                # For proper pitch shifting, would need more advanced DSP
                pass
            
            # Ensure audio is within valid range
            audio_data = np.clip(audio_data, -1.0, 1.0)
            
            return audio_data
            
        except Exception as e:
            logger.error(f"❌ Error applying emotion effects: {e}")
            return audio_data
    
    async def _play_audio(self, audio_data: np.ndarray):
        """Play audio data through speakers"""
        try:
            # Ensure audio is the right format
            if audio_data.dtype != np.float32:
                audio_data = audio_data.astype(np.float32)
            
            # Play audio
            sd.play(audio_data, samplerate=self.sample_rate, device=self.output_device)
            sd.wait()  # Wait until playback is finished
            
        except Exception as e:
            logger.error(f"❌ Error playing audio: {e}")
    
    async def _save_audio(self, audio_data: np.ndarray, filename: str):
        """Save audio data to file"""
        try:
            import soundfile as sf
            sf.write(filename, audio_data, self.sample_rate)
            logger.info(f"💾 Audio saved to {filename}")
        except Exception as e:
            logger.error(f"❌ Error saving audio: {e}")
    
    def set_emotion(self, emotion: str):
        """Set current emotion for speech synthesis"""
        if emotion in self.emotion_settings:
            self.current_emotion = emotion
            logger.info(f"🎭 Emotion set to: {emotion}")
        else:
            logger.warning(f"⚠️ Unknown emotion: {emotion}. Available: {list(self.emotion_settings.keys())}")
    
    def get_available_emotions(self) -> list:
        """Get list of available emotions"""
        return list(self.emotion_settings.keys())
    
    async def test_speech(self, test_text: str = None):
        """Test speech synthesis with sample text"""
        if test_text is None:
            test_text = "Hello Sir, VAYNSAR is now operational and ready to assist you."
        
        logger.info("🧪 Testing speech synthesis...")
        success = await self.speak(test_text)
        
        if success:
            logger.info("✅ Speech synthesis test successful")
        else:
            logger.error("❌ Speech synthesis test failed")
        
        return success
    
    async def cleanup(self):
        """Cleanup resources"""
        try:
            # Stop any ongoing playback
            sd.stop()
            logger.info("✅ TTS Engine cleanup completed")
        except Exception as e:
            logger.error(f"❌ Error during TTS cleanup: {e}")

# Utility functions
def estimate_speech_duration(text: str, words_per_minute: int = 150) -> float:
    """Estimate speech duration in seconds"""
    word_count = len(text.split())
    duration = (word_count / words_per_minute) * 60
    return duration

def split_long_text(text: str, max_length: int = 200) -> list:
    """Split long text into smaller chunks for synthesis"""
    if len(text) <= max_length:
        return [text]
    
    # Split by sentences first
    import re
    sentences = re.split(r'[.!?]+', text)
    
    chunks = []
    current_chunk = ""
    
    for sentence in sentences:
        sentence = sentence.strip()
        if not sentence:
            continue
            
        if len(current_chunk + sentence) <= max_length:
            current_chunk += sentence + ". "
        else:
            if current_chunk:
                chunks.append(current_chunk.strip())
            current_chunk = sentence + ". "
    
    if current_chunk:
        chunks.append(current_chunk.strip())
    
    return chunks