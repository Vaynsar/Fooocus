"""
Voice Recognition Engine using Whisper
Handles wake word detection and speech-to-text conversion
"""

import asyncio
import logging
import numpy as np
import pyaudio
import whisper
import wave
from typing import Optional, Callable
import threading
import queue
import time

logger = logging.getLogger(__name__)

class VoiceRecognition:
    """Voice recognition system with wake word detection"""
    
    def __init__(self, model_size: str = "base", wake_word: str = "vaynsar"):
        self.model_size = model_size
        self.wake_word = wake_word.lower()
        self.model = None
        self.audio_queue = queue.Queue()
        self.is_listening = False
        self.is_processing = False
        self.wake_word_callback = None
        
        # Audio configuration
        self.sample_rate = 16000
        self.chunk_size = 1024
        self.channels = 1
        self.audio_format = pyaudio.paInt16
        
        # Wake word detection parameters
        self.wake_word_threshold = 0.7
        self.silence_duration = 2.0  # seconds
        self.min_audio_length = 1.0  # seconds
        
        # Initialize audio
        self.audio = pyaudio.PyAudio()
        
    async def initialize(self):
        """Initialize the Whisper model"""
        try:
            logger.info(f"Loading Whisper model: {self.model_size}")
            self.model = whisper.load_model(self.model_size)
            logger.info("✅ Whisper model loaded successfully")
        except Exception as e:
            logger.error(f"❌ Failed to load Whisper model: {e}")
            raise
    
    def set_wake_word_callback(self, callback: Callable):
        """Set callback function for wake word detection"""
        self.wake_word_callback = callback
    
    def start_continuous_listening(self):
        """Start continuous listening for wake word"""
        if self.is_listening:
            return
        
        self.is_listening = True
        self.audio_thread = threading.Thread(target=self._audio_capture_loop)
        self.audio_thread.daemon = True
        self.audio_thread.start()
        
        self.processing_thread = threading.Thread(target=self._audio_processing_loop)
        self.processing_thread.daemon = True
        self.processing_thread.start()
        
        logger.info("🎤 Started continuous voice listening")
    
    def stop_continuous_listening(self):
        """Stop continuous listening"""
        self.is_listening = False
        if hasattr(self, 'audio_thread'):
            self.audio_thread.join(timeout=1)
        if hasattr(self, 'processing_thread'):
            self.processing_thread.join(timeout=1)
        logger.info("🔇 Stopped continuous voice listening")
    
    def _audio_capture_loop(self):
        """Audio capture loop running in separate thread"""
        stream = self.audio.open(
            format=self.audio_format,
            channels=self.channels,
            rate=self.sample_rate,
            input=True,
            frames_per_buffer=self.chunk_size
        )
        
        audio_buffer = []
        silence_start = None
        
        try:
            while self.is_listening:
                data = stream.read(self.chunk_size, exception_on_overflow=False)
                audio_buffer.append(data)
                
                # Convert to numpy array for analysis
                audio_data = np.frombuffer(data, dtype=np.int16)
                volume = np.sqrt(np.mean(audio_data**2))
                
                # Detect speech start/end
                if volume > 500:  # Speech detected
                    if silence_start is not None:
                        silence_start = None
                else:  # Silence detected
                    if silence_start is None:
                        silence_start = time.time()
                    elif time.time() - silence_start > self.silence_duration:
                        # End of speech, process audio
                        if len(audio_buffer) > self.sample_rate * self.min_audio_length:
                            audio_bytes = b''.join(audio_buffer)
                            self.audio_queue.put(audio_bytes)
                        audio_buffer = []
                        silence_start = None
                
                # Keep buffer size manageable
                if len(audio_buffer) > self.sample_rate * 10:  # 10 seconds max
                    audio_buffer = audio_buffer[-self.sample_rate * 5:]  # Keep last 5 seconds
        
        except Exception as e:
            logger.error(f"Audio capture error: {e}")
        finally:
            stream.stop_stream()
            stream.close()
    
    def _audio_processing_loop(self):
        """Audio processing loop running in separate thread"""
        while self.is_listening:
            try:
                if not self.audio_queue.empty():
                    audio_data = self.audio_queue.get(timeout=1)
                    asyncio.create_task(self._process_audio_chunk(audio_data))
                else:
                    time.sleep(0.1)
            except queue.Empty:
                continue
            except Exception as e:
                logger.error(f"Audio processing error: {e}")
    
    async def _process_audio_chunk(self, audio_data: bytes):
        """Process audio chunk for wake word detection"""
        try:
            # Convert bytes to numpy array
            audio_array = np.frombuffer(audio_data, dtype=np.int16).astype(np.float32) / 32768.0
            
            # Transcribe audio
            result = self.model.transcribe(audio_array, language="en")
            text = result["text"].strip().lower()
            
            if text:
                logger.info(f"Transcribed: {text}")
                
                # Check for wake word
                if self.wake_word in text:
                    logger.info(f"🎯 Wake word '{self.wake_word}' detected!")
                    if self.wake_word_callback:
                        await self.wake_word_callback(text)
                
        except Exception as e:
            logger.error(f"Error processing audio chunk: {e}")
    
    async def transcribe_audio(self, audio_data: str) -> Optional[str]:
        """Transcribe audio data to text"""
        try:
            if not self.model:
                await self.initialize()
            
            # Decode base64 audio data if needed
            if isinstance(audio_data, str):
                import base64
                audio_bytes = base64.b64decode(audio_data)
            else:
                audio_bytes = audio_data
            
            # Convert to numpy array
            audio_array = np.frombuffer(audio_bytes, dtype=np.int16).astype(np.float32) / 32768.0
            
            # Transcribe
            result = self.model.transcribe(audio_array, language="en")
            return result["text"].strip()
        
        except Exception as e:
            logger.error(f"Transcription error: {e}")
            return None
    
    def record_audio(self, duration: float = 5.0) -> bytes:
        """Record audio for specified duration"""
        stream = self.audio.open(
            format=self.audio_format,
            channels=self.channels,
            rate=self.sample_rate,
            input=True,
            frames_per_buffer=self.chunk_size
        )
        
        frames = []
        for _ in range(0, int(self.sample_rate / self.chunk_size * duration)):
            data = stream.read(self.chunk_size)
            frames.append(data)
        
        stream.stop_stream()
        stream.close()
        
        return b''.join(frames)
    
    def save_audio(self, audio_data: bytes, filename: str):
        """Save audio data to WAV file"""
        with wave.open(filename, 'wb') as wf:
            wf.setnchannels(self.channels)
            wf.setsampwidth(self.audio.get_sample_size(self.audio_format))
            wf.setframerate(self.sample_rate)
            wf.writeframes(audio_data)
    
    def cleanup(self):
        """Cleanup resources"""
        self.stop_continuous_listening()
        if hasattr(self, 'audio'):
            self.audio.terminate()