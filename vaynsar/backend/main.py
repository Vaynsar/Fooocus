from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, Any
import os
import yaml
import uuid

from core.nlp_engine import NLPEngine
from core.conversation import ConversationManager
from core.action_executor import ActionExecutor

CONFIG_PATH = os.environ.get("CONFIG_PATH", "/workspace/vaynsar/config/settings.yaml")


def load_settings() -> Dict[str, Any]:
    try:
        with open(CONFIG_PATH, "r") as f:
            return yaml.safe_load(f) or {}
    except FileNotFoundError:
        return {}


class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None


class ChatResponse(BaseModel):
    reply: str
    intent: Optional[str] = None
    session_id: Optional[str] = None


app = FastAPI(title="VAYNSAR Backend", version="0.1.0")

# CORS for local dev
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health() -> Dict[str, str]:
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest) -> ChatResponse:
    # Initialize engines lazily on first use
    global nlp_engine, conversation_manager, action_executor
    try:
        nlp_engine
    except NameError:
        settings = load_settings()
        model = settings.get("llm", {}).get("model", "llama3")
        nlp_engine = NLPEngine(model=model)
    try:
        conversation_manager
    except NameError:
        conversation_manager = ConversationManager()
    try:
        action_executor
    except NameError:
        action_executor = ActionExecutor()

    # Basic chat flow with intent routing
    session_id = req.session_id or str(uuid.uuid4())
    user_text = req.message.strip()
    if not user_text:
        return ChatResponse(reply="I didn't catch that. Please say it again.", session_id=session_id)

    conversation_manager.add_user_message(session_id, user_text)
    nlp_result = nlp_engine.process_input(user_text)
    intent = nlp_result.get("intent", "chat")
    entities = nlp_result.get("entities", {})
    reply_text = nlp_result.get("response", "...")

    if intent == "command":
        action_result = action_executor.execute_command(intent, entities, params={})
        # Minimal human-readable aggregation of action result
        status = action_result.get("status", "ok")
        detail = action_result.get("detail")
        if detail:
            reply_text = f"Command executed ({status}): {detail}"
        else:
            reply_text = f"Command executed ({status})."

    conversation_manager.add_assistant_message(session_id, reply_text)
    return ChatResponse(reply=reply_text, intent=intent, session_id=session_id)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
