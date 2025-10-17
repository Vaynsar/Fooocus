from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
from typing import Optional


class VoiceSynthesis:
    """Piper CLI wrapper with simple emotion cues.

    Requires `piper` binary and a voice model file (.onnx) available.
    Provide voice model path via env `PIPER_VOICE` or set `voice_model_path`.
    """

    def __init__(self, voice_model_path: Optional[str] = None) -> None:
        self.voice_model_path = voice_model_path or os.getenv("PIPER_VOICE")
        self.emotion = "calm"

    def set_emotion(self, emotion: str) -> None:
        self.emotion = emotion

    def speak(self, text: str, emotion: str = "calm") -> Optional[bytes]:
        self.set_emotion(emotion)
        piper_bin = shutil.which("piper")
        if piper_bin is None or not self.voice_model_path:
            # Piper unavailable in scaffold; skip synthesis
            return None

        # Map emotion to rate adjustments (very rough proxy)
        # In practice, use SSML or model-specific controls.
        rate = {
            "calm": 1.0,
            "serious": 0.95,
            "urgent": 1.1,
            "playful": 1.05,
        }.get(self.emotion, 1.0)

        with tempfile.TemporaryDirectory() as tmpdir:
            wav_path = os.path.join(tmpdir, "out.wav")
            try:
                proc = subprocess.run(
                    [
                        piper_bin,
                        "--model",
                        self.voice_model_path,
                        "--length_scale",
                        str(1.0 / rate),
                        "--output_file",
                        wav_path,
                    ],
                    input=text.encode("utf-8"),
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    check=True,
                )
                with open(wav_path, "rb") as f:
                    return f.read()
            except Exception:
                return None
