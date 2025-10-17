class VoiceRecognition:
    def __init__(self, wake_word: str = "vaynsar") -> None:
        self.wake_word = wake_word.lower()
        self.is_listening = False

    def listen_for_wake_word(self) -> bool:
        # Placeholder: integration with wake-word engine pending
        return False

    def transcribe_audio(self, audio_data: bytes) -> str:
        # Placeholder transcription
        return "[STT Placeholder Transcript]"

    def continuous_listen(self) -> str:
        # Placeholder streaming
        return "[STT Placeholder Continuous Transcript]"
