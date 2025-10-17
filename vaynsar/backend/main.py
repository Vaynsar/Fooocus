from __future__ import annotations

import base64
import os
from typing import Any, Dict, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from .core.nlp_engine import NLPEngine
from .core.conversation import ConversationManager
from .core.tts_engine import VoiceSynthesis
from .core.action_executor import ActionExecutor


class ChatRequest(BaseModel):
    text: str = Field(..., description="User input text to process")
    session_id: str = Field("default", description="Session identifier for context")
    speak: bool = Field(True, description="If true, synthesize speech for reply")
    emotion: Optional[str] = Field(None, description="Emotion cue for TTS: calm|urgent|playful|serious")


class ChatResponse(BaseModel):
    response: str
    intent: str
    entities: Dict[str, Any]
    audio_base64: Optional[str] = None


app = FastAPI(title="VAYNSAR Backend", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Singletons
nlp_engine = NLPEngine()
conversation_manager = ConversationManager()
voice = VoiceSynthesis()
action_executor = ActionExecutor()


@app.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok"}


@app.post("/v1/chat", response_model=ChatResponse)
def chat(req: ChatRequest) -> ChatResponse:
    conversation_manager.ensure_session(req.session_id)
    nlp_result = nlp_engine.process_input(req.text, session_id=req.session_id)

    # Update conversation history
    conversation_manager.add_message(
        session_id=req.session_id,
        role="user",
        content=req.text,
    )
    conversation_manager.add_message(
        session_id=req.session_id,
        role="assistant",
        content=nlp_result["response"],
    )

    audio_b64: Optional[str] = None
    if req.speak:
        audio_bytes = voice.speak(nlp_result["response"], emotion=req.emotion or "calm")
        if audio_bytes:
            audio_b64 = base64.b64encode(audio_bytes).decode("utf-8")

    # Optionally execute command-intents
    if nlp_result["intent"] == "command":
        try:
            action_executor.execute_command(
                intent=nlp_result["intent_detail"],
                entities=nlp_result.get("entities") or {},
                params={"session_id": req.session_id},
            )
        except Exception as exc:  # pragma: no cover - placeholder
            # Don't fail the chat due to command execution issues
            print(f"Action execution failed: {exc}")

    return ChatResponse(
        response=nlp_result["response"],
        intent=nlp_result["intent"],
        entities=nlp_result.get("entities", {}),
        audio_base64=audio_b64,
    )


class STTRequest(BaseModel):
    # Base64-encoded WAV/PCM audio
    audio_base64: str = Field(..., description="Base64-encoded audio data (wav/pcm)")


class STTResponse(BaseModel):
    text: str


@app.post("/v1/stt/transcribe", response_model=STTResponse)
def stt_transcribe(req: STTRequest) -> STTResponse:
    try:
        audio_bytes = base64.b64decode(req.audio_base64)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Invalid audio encoding: {exc}") from exc

    # Lazy import to avoid heavy deps on cold start
    from .core.stt_engine import VoiceRecognition

    stt = VoiceRecognition()
    text = stt.transcribe_audio(audio_bytes)
    return STTResponse(text=text or "")


@app.get("/v1/llm/models")
def list_llm_models() -> Dict[str, Any]:
    try:
        models = nlp_engine.list_models()
        return {"models": models}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
