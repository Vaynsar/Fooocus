"""
Text-to-Speech Engine for VAYNSAR
Handles voice synthesis with emotion and personality
"""

import asyncio
import logging
import subprocess
import tempfile
import os
from typing import Optional
from enum import Enum
import numpy as np

logger = logging.getLogger(__name__)


class VoiceEmotion(Enum):
    """Voice emotional states"""
    CALM = "calm"
    URGENT = "urgent"
    PLAYFUL = "playful"
    SERIOUS = "serious"
    SARCASTIC = "sarcastic"


class VoiceSynthesis:
    """
    Text-to-Speech system using Piper TTS
    Supports multiple voices and emotional modulation
    """
    
    def __init__(
        self,
        voice_model: str = "en_GB-alan-medium",
        piper_path: str = "piper",
        speed: float = 1.0
    ):
        """
        Initialize TTS engine
        
        Args:
            voice_model: Voice model name (British English by default)
            piper_path: Path to piper executable
            speed: Speech speed multiplier
        """
        self.voice_model = voice_model
        self.piper_path = piper_path
        self.base_speed = speed
        self.current_emotion = VoiceEmotion.CALM
        
        # Emotion-based parameters
        self.emotion_params = {
            VoiceEmotion.CALM: {"speed": 1.0, "pitch": 0},
            VoiceEmotion.URGENT: {"speed": 1.3, "pitch": 2},
            VoiceEmotion.PLAYFUL: {"speed": 1.1, "pitch": 1},
            VoiceEmotion.SERIOUS: {"speed": 0.9, "pitch": -1},
            VoiceEmotion.SARCASTIC: {"speed": 0.95, "pitch": 1}
        }
        
        logger.info(f"VoiceSynthesis initialized with model: {voice_model}")
    
    async def speak(
        self,
        text: str,
        emotion: Optional[VoiceEmotion] = None,
        wait: bool = True
    ) -> Optional[bytes]:
        """
        Convert text to speech and play it
        
        Args:
            text: Text to synthesize
            emotion: Optional emotion override
            wait: Wait for speech to complete
            
        Returns:
            Audio data as bytes if successful
        """
        if not text:
            logger.warning("Empty text provided to speak")
            return None
        
        emotion = emotion or self.current_emotion
        params = self.emotion_params[emotion]
        
        logger.info(f"Speaking with {emotion.value} emotion: {text[:50]}...")
        
        try:
            # Generate audio using Piper
            audio_data = await self._synthesize_piper(text, params)
            
            if audio_data:
                # Play audio
                await self._play_audio(audio_data, wait)
                return audio_data
            
        except Exception as e:
            logger.error(f"Error in speech synthesis: {e}")
            return None
    
    async def _synthesize_piper(self, text: str, params: dict) -> Optional[bytes]:
        """
        Synthesize speech using Piper TTS
        
        Args:
            text: Text to synthesize
            params: Voice parameters
            
        Returns:
            WAV audio data
        """
        try:
            # Create temporary file for output
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_file:
                tmp_path = tmp_file.name
            
            # Prepare Piper command
            speed = self.base_speed * params["speed"]
            
            # Piper command line
            cmd = [
                self.piper_path,
                "--model", self.voice_model,
                "--output_file", tmp_path,
                "--length_scale", str(1.0 / speed)
            ]
            
            # Run Piper
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdin=asyncio.subprocess.PIPE,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await process.communicate(text.encode())
            
            if process.returncode != 0:
                logger.error(f"Piper error: {stderr.decode()}")
                return None
            
            # Read generated audio
            with open(tmp_path, 'rb') as f:
                audio_data = f.read()
            
            # Clean up
            os.unlink(tmp_path)
            
            return audio_data
            
        except FileNotFoundError:
            logger.error(f"Piper not found at: {self.piper_path}")
            logger.info("Install Piper: https://github.com/rhasspy/piper")
            return None
        except Exception as e:
            logger.error(f"Error synthesizing with Piper: {e}")
            return None
    
    async def _play_audio(self, audio_data: bytes, wait: bool = True):
        """
        Play audio data through speakers
        
        Args:
            audio_data: WAV audio data
            wait: Wait for playback to complete
        """
        try:
            # Save to temporary file
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_file:
                tmp_file.write(audio_data)
                tmp_path = tmp_file.name
            
            # Play using system audio player
            if os.name == 'posix':  # Linux/Mac
                player_cmd = ['aplay', tmp_path] if os.path.exists('/usr/bin/aplay') else ['ffplay', '-nodisp', '-autoexit', tmp_path]
            else:  # Windows
                player_cmd = ['powershell', '-c', f'(New-Object Media.SoundPlayer "{tmp_path}").PlaySync()']
            
            if wait:
                process = await asyncio.create_subprocess_exec(
                    *player_cmd,
                    stdout=asyncio.subprocess.DEVNULL,
                    stderr=asyncio.subprocess.DEVNULL
                )
                await process.wait()
            else:
                asyncio.create_task(asyncio.create_subprocess_exec(
                    *player_cmd,
                    stdout=asyncio.subprocess.DEVNULL,
                    stderr=asyncio.subprocess.DEVNULL
                ))
            
            # Clean up after a delay
            await asyncio.sleep(0.5)
            try:
                os.unlink(tmp_path)
            except:
                pass
                
        except Exception as e:
            logger.error(f"Error playing audio: {e}")
    
    def set_emotion(self, emotion: VoiceEmotion):
        """
        Set current emotional state
        
        Args:
            emotion: Emotion to set
        """
        self.current_emotion = emotion
        logger.info(f"Voice emotion set to: {emotion.value}")
    
    def set_speed(self, speed: float):
        """
        Set base speech speed
        
        Args:
            speed: Speed multiplier (1.0 = normal)
        """
        self.base_speed = speed
        logger.info(f"Base speech speed set to: {speed}")


class CoquiTTS:
    """
    Alternative TTS using Coqui TTS
    More advanced but requires more resources
    """
    
    def __init__(self, model_name: str = "tts_models/en/ljspeech/tacotron2-DDC"):
        """
        Initialize Coqui TTS
        
        Args:
            model_name: Coqui TTS model name
        """
        self.model_name = model_name
        self.tts = None
        logger.info(f"CoquiTTS initialized with model: {model_name}")
    
    def load_model(self):
        """Lazy load TTS model"""
        if self.tts is None:
            try:
                from TTS.api import TTS
                logger.info("Loading Coqui TTS model...")
                self.tts = TTS(model_name=self.model_name)
                logger.info("Coqui TTS model loaded")
            except ImportError:
                logger.error("Coqui TTS not installed. Install with: pip install TTS")
                raise
            except Exception as e:
                logger.error(f"Error loading Coqui TTS: {e}")
                raise
    
    async def speak(self, text: str, output_path: Optional[str] = None) -> str:
        """
        Synthesize speech using Coqui TTS
        
        Args:
            text: Text to synthesize
            output_path: Optional output file path
            
        Returns:
            Path to generated audio file
        """
        self.load_model()
        
        if output_path is None:
            output_path = tempfile.mktemp(suffix=".wav")
        
        try:
            # Generate speech
            self.tts.tts_to_file(text=text, file_path=output_path)
            logger.info(f"Speech generated: {output_path}")
            return output_path
        except Exception as e:
            logger.error(f"Error generating speech with Coqui: {e}")
            return None


class AudioMixer:
    """
    Mix speech with background audio and sound effects
    """
    
    def __init__(self):
        self.ambient_volume = 0.3
        self.speech_volume = 1.0
    
    async def mix_with_ambient(
        self,
        speech_data: bytes,
        ambient_path: str,
        output_path: Optional[str] = None
    ) -> str:
        """
        Mix speech with ambient background audio
        
        Args:
            speech_data: Speech audio data
            ambient_path: Path to ambient audio file
            output_path: Optional output path
            
        Returns:
            Path to mixed audio
        """
        if output_path is None:
            output_path = tempfile.mktemp(suffix=".wav")
        
        try:
            # Save speech to temp file
            speech_path = tempfile.mktemp(suffix=".wav")
            with open(speech_path, 'wb') as f:
                f.write(speech_data)
            
            # Use ffmpeg to mix
            cmd = [
                'ffmpeg', '-y',
                '-i', speech_path,
                '-i', ambient_path,
                '-filter_complex',
                f'[0:a]volume={self.speech_volume}[a1];[1:a]volume={self.ambient_volume}[a2];[a1][a2]amix=inputs=2:duration=first',
                output_path
            ]
            
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.DEVNULL,
                stderr=asyncio.subprocess.DEVNULL
            )
            await process.wait()
            
            # Clean up
            os.unlink(speech_path)
            
            return output_path
            
        except Exception as e:
            logger.error(f"Error mixing audio: {e}")
            return None
    
    def set_volumes(self, speech: float = 1.0, ambient: float = 0.3):
        """
        Set volume levels
        
        Args:
            speech: Speech volume (0.0-1.0)
            ambient: Ambient volume (0.0-1.0)
        """
        self.speech_volume = speech
        self.ambient_volume = ambient


class VoiceEffects:
    """
    Apply audio effects to voice synthesis
    """
    
    @staticmethod
    async def apply_reverb(
        audio_data: bytes,
        room_size: float = 0.5,
        damping: float = 0.5
    ) -> bytes:
        """
        Apply reverb effect for holographic/futuristic sound
        
        Args:
            audio_data: Input audio
            room_size: Room size parameter
            damping: Damping parameter
            
        Returns:
            Processed audio
        """
        # Implementation would use audio processing library
        # like sox or pydub
        return audio_data
    
    @staticmethod
    async def apply_radio_effect(audio_data: bytes) -> bytes:
        """
        Apply radio/communication effect
        """
        # Simulate radio transmission effect
        return audio_data


if __name__ == "__main__":
    # Test TTS
    async def test_tts():
        tts = VoiceSynthesis()
        
        # Test different emotions
        await tts.speak("Good morning, Sir. All systems operational.", VoiceEmotion.CALM)
        await tts.speak("Warning! Security breach detected!", VoiceEmotion.URGENT)
        await tts.speak("Oh wonderful, another firmware update.", VoiceEmotion.SARCASTIC)
        await tts.speak("I've prepared a detailed analysis of your request.", VoiceEmotion.SERIOUS)
    
    asyncio.run(test_tts())
