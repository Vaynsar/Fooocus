"""
VAYNSAR Speech-to-Text Engine
Handles voice recognition, wake word detection, and audio processing
"""

import asyncio
import logging
import numpy as np
import pyaudio
import wave
import io
import threading
from typing import Optional, Callable
import whisper
import webrtcvad
from scipy import signal
import time

from config.settings import settings

logger = logging.getLogger(__name__)

class VoiceRecognition:
    """Advanced voice recognition system with wake word detection"""
    
    def __init__(self):
        self.whisper_model = None
        self.vad = None
        self.audio_stream = None
        self.is_listening = False
        self.wake_word_detected = False
        self.audio_buffer = []
        self.sample_rate = settings.SAMPLE_RATE
        self.chunk_size = settings.CHUNK_SIZE
        self.channels = settings.CHANNELS
        self.wake_word = settings.WAKE_WORD.lower()
        self.confidence_threshold = settings.VOICE_CONFIDENCE_THRESHOLD
        
        # Audio processing parameters
        self.silence_threshold = 500  # Adjust based on environment
        self.silence_duration = 2.0  # Seconds of silence to stop recording
        self.max_recording_duration = 30.0  # Maximum recording length
        
        # Wake word detection
        self.wake_word_buffer_size = 3  # Seconds of audio to analyze
        self.wake_word_check_interval = 0.5  # Check every 0.5 seconds
        
    async def initialize(self):
        """Initialize the voice recognition system"""
        try:
            logger.info("🎤 Initializing Voice Recognition...")
            
            # Load Whisper model
            model_size = settings.WHISPER_MODEL
            logger.info(f"Loading Whisper model: {model_size}")
            self.whisper_model = whisper.load_model(model_size)
            logger.info("✅ Whisper model loaded")
            
            # Initialize VAD (Voice Activity Detection)
            self.vad = webrtcvad.Vad(2)  # Aggressiveness level 0-3
            logger.info("✅ Voice Activity Detection initialized")
            
            # Initialize PyAudio
            self.audio = pyaudio.PyAudio()
            logger.info("✅ Audio system initialized")
            
            # Test microphone
            await self._test_microphone()
            
            logger.info("🎉 Voice Recognition system ready!")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize Voice Recognition: {e}")
            raise
    
    async def _test_microphone(self):
        """Test microphone availability"""
        try:
            # Get default input device
            device_info = self.audio.get_default_input_device_info()
            logger.info(f"Using microphone: {device_info['name']}")
            
            # Test recording
            test_stream = self.audio.open(
                format=pyaudio.paInt16,
                channels=self.channels,
                rate=self.sample_rate,
                input=True,
                frames_per_buffer=self.chunk_size
            )
            
            # Record a small sample
            test_data = test_stream.read(self.chunk_size)
            test_stream.stop_stream()
            test_stream.close()
            
            if len(test_data) > 0:
                logger.info("✅ Microphone test successful")
            else:
                raise Exception("No audio data received from microphone")
                
        except Exception as e:
            logger.error(f"❌ Microphone test failed: {e}")
            raise
    
    async def listen_for_wake_word(self) -> bool:
        """Listen for wake word in continuous audio stream"""
        if self.is_listening:
            return False
            
        try:
            # Start audio stream
            stream = self.audio.open(
                format=pyaudio.paInt16,
                channels=self.channels,
                rate=self.sample_rate,
                input=True,
                frames_per_buffer=self.chunk_size,
                stream_callback=self._audio_callback
            )
            
            # Buffer for wake word detection
            wake_word_buffer = []
            buffer_size = int(self.sample_rate * self.wake_word_buffer_size / self.chunk_size)
            
            stream.start_stream()
            
            while stream.is_active():
                await asyncio.sleep(self.wake_word_check_interval)
                
                # Check if we have enough audio data
                if len(self.audio_buffer) >= buffer_size:
                    # Get recent audio data
                    recent_audio = self.audio_buffer[-buffer_size:]
                    
                    # Convert to numpy array
                    audio_data = np.concatenate(recent_audio)
                    
                    # Check for wake word
                    if await self._detect_wake_word(audio_data):
                        logger.info(f"🎯 Wake word '{self.wake_word}' detected!")
                        stream.stop_stream()
                        stream.close()
                        self.audio_buffer.clear()
                        return True
                
                # Limit buffer size to prevent memory issues
                if len(self.audio_buffer) > buffer_size * 2:
                    self.audio_buffer = self.audio_buffer[-buffer_size:]
            
            stream.stop_stream()
            stream.close()
            return False
            
        except Exception as e:
            logger.error(f"❌ Error in wake word detection: {e}")
            return False
    
    def _audio_callback(self, in_data, frame_count, time_info, status):
        """Callback for audio stream"""
        if status:
            logger.warning(f"Audio callback status: {status}")
        
        # Convert bytes to numpy array
        audio_chunk = np.frombuffer(in_data, dtype=np.int16)
        self.audio_buffer.append(audio_chunk)
        
        return (in_data, pyaudio.paContinue)
    
    async def _detect_wake_word(self, audio_data: np.ndarray) -> bool:
        """Detect wake word in audio data using Whisper"""
        try:
            # Normalize audio
            audio_float = audio_data.astype(np.float32) / 32768.0
            
            # Transcribe audio
            result = self.whisper_model.transcribe(
                audio_float,
                language="en",
                task="transcribe",
                no_speech_threshold=0.6,
                logprob_threshold=-1.0
            )
            
            # Check if transcription contains wake word
            text = result.get("text", "").lower().strip()
            
            if text and self.wake_word in text:
                # Check confidence (if available)
                segments = result.get("segments", [])
                if segments:
                    avg_confidence = np.mean([seg.get("no_speech_prob", 1.0) for seg in segments])
                    if avg_confidence < 0.5:  # Lower no_speech_prob means higher confidence
                        return True
                else:
                    # Fallback: simple keyword matching
                    words = text.split()
                    return any(self.wake_word in word for word in words)
            
            return False
            
        except Exception as e:
            logger.error(f"❌ Error detecting wake word: {e}")
            return False
    
    async def capture_voice_input(self, max_duration: float = None) -> Optional[bytes]:
        """Capture voice input after wake word detection"""
        if max_duration is None:
            max_duration = self.max_recording_duration
            
        try:
            logger.info("🎙️ Listening for voice input...")
            
            # Start recording
            stream = self.audio.open(
                format=pyaudio.paInt16,
                channels=self.channels,
                rate=self.sample_rate,
                input=True,
                frames_per_buffer=self.chunk_size
            )
            
            frames = []
            silence_frames = 0
            max_silence_frames = int(self.silence_duration * self.sample_rate / self.chunk_size)
            max_frames = int(max_duration * self.sample_rate / self.chunk_size)
            
            stream.start_stream()
            
            for i in range(max_frames):
                data = stream.read(self.chunk_size)
                frames.append(data)
                
                # Check for silence
                audio_chunk = np.frombuffer(data, dtype=np.int16)
                if self._is_silence(audio_chunk):
                    silence_frames += 1
                else:
                    silence_frames = 0
                
                # Stop if silence detected for too long
                if silence_frames > max_silence_frames and len(frames) > 10:
                    logger.info("🔇 Silence detected, stopping recording")
                    break
                
                await asyncio.sleep(0.001)  # Small delay to prevent blocking
            
            stream.stop_stream()
            stream.close()
            
            if len(frames) > 5:  # Minimum frames for valid input
                # Convert to bytes
                audio_data = b''.join(frames)
                logger.info(f"✅ Captured {len(frames)} frames of audio")
                return audio_data
            else:
                logger.warning("⚠️ Insufficient audio data captured")
                return None
                
        except Exception as e:
            logger.error(f"❌ Error capturing voice input: {e}")
            return None
    
    def _is_silence(self, audio_chunk: np.ndarray) -> bool:
        """Check if audio chunk is silence"""
        return np.max(np.abs(audio_chunk)) < self.silence_threshold
    
    async def transcribe_audio(self, audio_data: bytes) -> Optional[str]:
        """Transcribe audio data to text using Whisper"""
        try:
            # Convert bytes to numpy array
            audio_np = np.frombuffer(audio_data, dtype=np.int16)
            
            # Normalize to float32
            audio_float = audio_np.astype(np.float32) / 32768.0
            
            # Transcribe with Whisper
            result = self.whisper_model.transcribe(
                audio_float,
                language="en",
                task="transcribe",
                temperature=0.0,  # More deterministic
                no_speech_threshold=0.6,
                logprob_threshold=-1.0,
                compression_ratio_threshold=2.4
            )
            
            text = result.get("text", "").strip()
            
            if text:
                # Calculate confidence score
                segments = result.get("segments", [])
                if segments:
                    avg_confidence = 1.0 - np.mean([seg.get("no_speech_prob", 0.5) for seg in segments])
                    logger.info(f"📝 Transcribed: '{text}' (confidence: {avg_confidence:.2f})")
                    
                    if avg_confidence >= self.confidence_threshold:
                        return text
                    else:
                        logger.warning(f"⚠️ Low confidence transcription: {avg_confidence:.2f}")
                        return None
                else:
                    logger.info(f"📝 Transcribed: '{text}'")
                    return text
            else:
                logger.warning("⚠️ No speech detected in audio")
                return None
                
        except Exception as e:
            logger.error(f"❌ Error transcribing audio: {e}")
            return None
    
    async def save_audio_file(self, audio_data: bytes, filename: str):
        """Save audio data to WAV file for debugging"""
        try:
            with wave.open(filename, 'wb') as wf:
                wf.setnchannels(self.channels)
                wf.setsampwidth(self.audio.get_sample_size(pyaudio.paInt16))
                wf.setframerate(self.sample_rate)
                wf.writeframes(audio_data)
            logger.info(f"💾 Audio saved to {filename}")
        except Exception as e:
            logger.error(f"❌ Error saving audio file: {e}")
    
    async def cleanup(self):
        """Cleanup resources"""
        try:
            if hasattr(self, 'audio') and self.audio:
                self.audio.terminate()
            logger.info("✅ Voice Recognition cleanup completed")
        except Exception as e:
            logger.error(f"❌ Error during cleanup: {e}")

# Utility functions for audio processing
def preprocess_audio(audio_data: np.ndarray, sample_rate: int) -> np.ndarray:
    """Preprocess audio data for better recognition"""
    # Normalize
    audio_data = audio_data.astype(np.float32)
    audio_data = audio_data / np.max(np.abs(audio_data))
    
    # Apply high-pass filter to remove low-frequency noise
    nyquist = sample_rate // 2
    low_cutoff = 80  # Hz
    high = low_cutoff / nyquist
    b, a = signal.butter(5, high, btype='high')
    audio_data = signal.filtfilt(b, a, audio_data)
    
    return audio_data

def detect_speech_activity(audio_data: np.ndarray, sample_rate: int) -> bool:
    """Detect if audio contains speech activity"""
    # Simple energy-based VAD
    energy = np.sum(audio_data ** 2) / len(audio_data)
    return energy > 0.01  # Threshold may need adjustment