"""
VAYNSAR - Advanced AI Assistant
Main FastAPI application entry point
"""

import asyncio
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import uvicorn

from core.stt_engine import VoiceRecognition
from core.nlp_engine import NLPEngine
from core.tts_engine import VoiceSynthesis
from core.conversation import ConversationManager
from core.action_executor import ActionExecutor
from integrations.database import DatabaseManager
from integrations.websocket_manager import WebSocketManager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global instances
voice_recognition = None
nlp_engine = None
tts_engine = None
conversation_manager = None
action_executor = None
db_manager = None
websocket_manager = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    global voice_recognition, nlp_engine, tts_engine, conversation_manager, action_executor, db_manager, websocket_manager
    
    logger.info("🚀 Starting VAYNSAR...")
    
    # Initialize components
    try:
        db_manager = DatabaseManager()
        await db_manager.initialize()
        
        voice_recognition = VoiceRecognition()
        nlp_engine = NLPEngine()
        tts_engine = VoiceSynthesis()
        conversation_manager = ConversationManager()
        action_executor = ActionExecutor(db_manager)
        websocket_manager = WebSocketManager()
        
        logger.info("✅ VAYNSAR initialized successfully")
        
    except Exception as e:
        logger.error(f"❌ Failed to initialize VAYNSAR: {e}")
        raise
    
    yield
    
    # Cleanup
    logger.info("🛑 Shutting down VAYNSAR...")
    if websocket_manager:
        await websocket_manager.disconnect_all()

# Create FastAPI app
app = FastAPI(
    title="VAYNSAR AI Assistant",
    description="Advanced AI assistant with voice interaction and holographic UI",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# WebSocket endpoint for real-time communication
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time voice and UI communication"""
    await websocket_manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_json()
            await handle_websocket_message(websocket, data)
    except WebSocketDisconnect:
        websocket_manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        websocket_manager.disconnect(websocket)

async def handle_websocket_message(websocket: WebSocket, data: dict):
    """Handle incoming WebSocket messages"""
    message_type = data.get("type")
    
    if message_type == "voice_audio":
        # Process voice input
        audio_data = data.get("audio")
        await process_voice_input(websocket, audio_data)
    
    elif message_type == "text_input":
        # Process text input
        text = data.get("text")
        await process_text_input(websocket, text)
    
    elif message_type == "ui_command":
        # Handle UI commands
        command = data.get("command")
        await handle_ui_command(websocket, command)

async def process_voice_input(websocket: WebSocket, audio_data: str):
    """Process voice input and generate response"""
    try:
        # Convert audio to text
        text = await voice_recognition.transcribe_audio(audio_data)
        
        if text:
            # Process with NLP engine
            response = await nlp_engine.process_input(text)
            
            # Update conversation context
            conversation_manager.add_user_message(text)
            conversation_manager.add_assistant_message(response["response"])
            
            # Execute any actions
            if response.get("intent") == "command":
                action_result = await action_executor.execute_command(
                    response["intent"], 
                    response.get("entities", {}), 
                    response.get("params", {})
                )
                response["action_result"] = action_result
            
            # Generate speech response
            audio_response = await tts_engine.speak(response["response"])
            
            # Send response back to frontend
            await websocket.send_json({
                "type": "voice_response",
                "text": response["response"],
                "audio": audio_response,
                "intent": response["intent"],
                "entities": response.get("entities", {}),
                "action_result": response.get("action_result")
            })
    
    except Exception as e:
        logger.error(f"Error processing voice input: {e}")
        await websocket.send_json({
            "type": "error",
            "message": "Failed to process voice input"
        })

async def process_text_input(websocket: WebSocket, text: str):
    """Process text input and generate response"""
    try:
        # Process with NLP engine
        response = await nlp_engine.process_input(text)
        
        # Update conversation context
        conversation_manager.add_user_message(text)
        conversation_manager.add_assistant_message(response["response"])
        
        # Execute any actions
        if response.get("intent") == "command":
            action_result = await action_executor.execute_command(
                response["intent"], 
                response.get("entities", {}), 
                response.get("params", {})
            )
            response["action_result"] = action_result
        
        # Send response back to frontend
        await websocket.send_json({
            "type": "text_response",
            "text": response["response"],
            "intent": response["intent"],
            "entities": response.get("entities", {}),
            "action_result": response.get("action_result")
        })
    
    except Exception as e:
        logger.error(f"Error processing text input: {e}")
        await websocket.send_json({
            "type": "error",
            "message": "Failed to process text input"
        })

async def handle_ui_command(websocket: WebSocket, command: dict):
    """Handle UI-specific commands"""
    try:
        command_type = command.get("type")
        
        if command_type == "get_system_status":
            status = await action_executor.get_system_status()
            await websocket.send_json({
                "type": "system_status",
                "data": status
            })
        
        elif command_type == "get_conversation_history":
            history = conversation_manager.get_conversation_history()
            await websocket.send_json({
                "type": "conversation_history",
                "data": history
            })
    
    except Exception as e:
        logger.error(f"Error handling UI command: {e}")
        await websocket.send_json({
            "type": "error",
            "message": "Failed to handle UI command"
        })

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "VAYNSAR",
        "version": "1.0.0"
    }

# API endpoints
@app.get("/api/status")
async def get_status():
    """Get system status"""
    if action_executor:
        return await action_executor.get_system_status()
    return {"status": "initializing"}

@app.get("/api/conversation")
async def get_conversation():
    """Get conversation history"""
    if conversation_manager:
        return conversation_manager.get_conversation_history()
    return {"conversation": []}

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )