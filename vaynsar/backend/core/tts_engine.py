from typing import Optional


class VoiceSynthesis:
    def __init__(self, voice_model: str = "en_GB-alan-medium") -> None:
        self.voice_model = voice_model
        self.emotion: str = "calm"

    def speak(self, text: str, emotion: Optional[str] = None) -> bytes:
        # Placeholder: return bytes as a stand-in for audio
        if emotion:
            self.emotion = emotion
        synthesized = f"[TTS {self.voice_model} | emotion={self.emotion}] {text}"
        return synthesized.encode("utf-8")

    def set_emotion(self, emotion: str) -> None:
        self.emotion = emotion
