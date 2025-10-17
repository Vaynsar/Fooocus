"""
Speech-to-Text Engine for VAYNSAR
Handles voice recognition, wake word detection, and continuous listening
"""

import asyncio
import numpy as np
import pyaudio
from typing import Optional, Callable
import logging

logger = logging.getLogger(__name__)


class VoiceRecognition:
    """
    Voice recognition system with wake word detection and continuous listening
    Uses Whisper for speech-to-text conversion
    """
    
    def __init__(
        self, 
        wake_word: str = "vaynsar",
        model_size: str = "base",
        energy_threshold: float = 300.0
    ):
        """
        Initialize the voice recognition system
        
        Args:
            wake_word: Wake word to activate listening
            model_size: Whisper model size (tiny, base, small, medium, large)
            energy_threshold: Audio energy threshold for voice activity detection
        """
        self.wake_word = wake_word.lower()
        self.model_size = model_size
        self.energy_threshold = energy_threshold
        self.is_listening = False
        self.model = None
        
        # Audio configuration
        self.CHUNK = 1024
        self.FORMAT = pyaudio.paInt16
        self.CHANNELS = 1
        self.RATE = 16000
        self.SILENCE_DURATION = 2.0  # seconds of silence to stop recording
        
        logger.info(f"VoiceRecognition initialized with wake word: {wake_word}")
    
    def load_model(self):
        """Lazy load Whisper model to save memory"""
        if self.model is None:
            try:
                import whisper
                logger.info(f"Loading Whisper model: {self.model_size}")
                self.model = whisper.load_model(self.model_size)
                logger.info("Whisper model loaded successfully")
            except ImportError:
                logger.error("Whisper not installed. Install with: pip install openai-whisper")
                raise
            except Exception as e:
                logger.error(f"Error loading Whisper model: {e}")
                raise
    
    def calculate_energy(self, audio_data: np.ndarray) -> float:
        """Calculate audio energy level"""
        return np.sqrt(np.mean(audio_data**2))
    
    def detect_wake_word(self, text: str) -> bool:
        """
        Check if wake word is present in transcribed text
        
        Args:
            text: Transcribed text to check
            
        Returns:
            True if wake word detected
        """
        return self.wake_word in text.lower()
    
    async def listen_for_wake_word(self, callback: Optional[Callable] = None):
        """
        Continuously listen for wake word
        
        Args:
            callback: Optional callback function when wake word detected
        """
        self.load_model()
        
        p = pyaudio.PyAudio()
        stream = p.open(
            format=self.FORMAT,
            channels=self.CHANNELS,
            rate=self.RATE,
            input=True,
            frames_per_buffer=self.CHUNK
        )
        
        logger.info(f"Listening for wake word: '{self.wake_word}'...")
        
        try:
            audio_buffer = []
            
            while True:
                # Read audio chunk
                data = stream.read(self.CHUNK, exception_on_overflow=False)
                audio_array = np.frombuffer(data, dtype=np.int16)
                
                # Check if there's audio activity
                energy = self.calculate_energy(audio_array)
                
                if energy > self.energy_threshold:
                    audio_buffer.append(audio_array)
                    
                    # Process buffer every 3 seconds
                    if len(audio_buffer) >= int(3 * self.RATE / self.CHUNK):
                        audio_data = np.concatenate(audio_buffer)
                        audio_float = audio_data.astype(np.float32) / 32768.0
                        
                        # Transcribe
                        result = self.model.transcribe(audio_float, language="en")
                        text = result["text"]
                        
                        logger.debug(f"Transcribed: {text}")
                        
                        # Check for wake word
                        if self.detect_wake_word(text):
                            logger.info("Wake word detected!")
                            self.is_listening = True
                            if callback:
                                await callback()
                            return True
                        
                        audio_buffer = []
                
        except KeyboardInterrupt:
            logger.info("Wake word detection stopped")
        finally:
            stream.stop_stream()
            stream.close()
            p.terminate()
    
    def transcribe_audio(self, audio_data: np.ndarray, language: str = "en") -> dict:
        """
        Transcribe audio data to text
        
        Args:
            audio_data: Audio data as numpy array
            language: Language code for transcription
            
        Returns:
            Dictionary with transcription results
        """
        self.load_model()
        
        # Ensure audio is float32
        if audio_data.dtype != np.float32:
            audio_data = audio_data.astype(np.float32) / 32768.0
        
        result = self.model.transcribe(audio_data, language=language)
        
        return {
            "text": result["text"],
            "language": result.get("language", language),
            "segments": result.get("segments", [])
        }
    
    async def continuous_listen(self, timeout: int = 30) -> str:
        """
        Listen continuously until silence detected or timeout
        
        Args:
            timeout: Maximum recording duration in seconds
            
        Returns:
            Transcribed text
        """
        p = pyaudio.PyAudio()
        stream = p.open(
            format=self.FORMAT,
            channels=self.CHANNELS,
            rate=self.RATE,
            input=True,
            frames_per_buffer=self.CHUNK
        )
        
        logger.info("Listening for command...")
        
        try:
            audio_buffer = []
            silence_chunks = 0
            max_silence_chunks = int(self.SILENCE_DURATION * self.RATE / self.CHUNK)
            max_chunks = int(timeout * self.RATE / self.CHUNK)
            
            for i in range(max_chunks):
                data = stream.read(self.CHUNK, exception_on_overflow=False)
                audio_array = np.frombuffer(data, dtype=np.int16)
                energy = self.calculate_energy(audio_array)
                
                if energy > self.energy_threshold:
                    audio_buffer.append(audio_array)
                    silence_chunks = 0
                else:
                    silence_chunks += 1
                    if len(audio_buffer) > 0:  # Only count silence after speech
                        audio_buffer.append(audio_array)
                
                # Stop if silence detected after speech
                if silence_chunks >= max_silence_chunks and len(audio_buffer) > 0:
                    break
            
            if audio_buffer:
                audio_data = np.concatenate(audio_buffer)
                result = self.transcribe_audio(audio_data)
                logger.info(f"Transcribed: {result['text']}")
                return result["text"]
            else:
                logger.warning("No audio detected")
                return ""
                
        finally:
            stream.stop_stream()
            stream.close()
            p.terminate()
            self.is_listening = False


# Alternative: Vosk for offline recognition (lightweight)
class VoskRecognition:
    """
    Lightweight offline voice recognition using Vosk
    Faster but less accurate than Whisper
    """
    
    def __init__(self, model_path: str = "models/vosk-model-en-us-0.22"):
        """
        Initialize Vosk recognition
        
        Args:
            model_path: Path to Vosk model directory
        """
        self.model_path = model_path
        self.recognizer = None
        
    def load_model(self):
        """Load Vosk model"""
        if self.recognizer is None:
            try:
                from vosk import Model, KaldiRecognizer
                import json
                
                model = Model(self.model_path)
                self.recognizer = KaldiRecognizer(model, 16000)
                logger.info("Vosk model loaded successfully")
            except ImportError:
                logger.error("Vosk not installed. Install with: pip install vosk")
                raise
            except Exception as e:
                logger.error(f"Error loading Vosk model: {e}")
                raise
    
    def transcribe_stream(self, audio_stream) -> str:
        """
        Transcribe audio stream in real-time
        
        Args:
            audio_stream: PyAudio stream
            
        Returns:
            Transcribed text
        """
        self.load_model()
        
        result_text = []
        
        while True:
            data = audio_stream.read(4096, exception_on_overflow=False)
            
            if self.recognizer.AcceptWaveform(data):
                result = json.loads(self.recognizer.Result())
                if result.get("text"):
                    result_text.append(result["text"])
            else:
                partial = json.loads(self.recognizer.PartialResult())
                # Can display partial results in real-time
        
        return " ".join(result_text)


if __name__ == "__main__":
    # Test voice recognition
    import asyncio
    
    logging.basicConfig(level=logging.INFO)
    
    async def test_wake_word():
        vr = VoiceRecognition()
        await vr.listen_for_wake_word()
        
        if vr.is_listening:
            command = await vr.continuous_listen()
            print(f"Command received: {command}")
    
    asyncio.run(test_wake_word())
