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

from core.conversation import ConversationManager
from core.stt_engine import VoiceRecognition
from core.tts_engine import VoiceSynthesis
from core.nlp_engine import NLPEngine
from core.action_executor import ActionExecutor
from api.routes import api_router
from api.websocket import WebSocketManager
from integrations.database import init_database
from config.settings import settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Global instances
conversation_manager = None
voice_recognition = None
voice_synthesis = None
nlp_engine = None
action_executor = None
websocket_manager = WebSocketManager()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    global conversation_manager, voice_recognition, voice_synthesis, nlp_engine, action_executor
    
    logger.info("🚀 Starting VAYNSAR AI Assistant...")
    
    # Initialize database
    await init_database()
    logger.info("✅ Database initialized")
    
    # Initialize core components
    try:
        nlp_engine = NLPEngine()
        await nlp_engine.initialize()
        logger.info("✅ NLP Engine initialized")
        
        voice_recognition = VoiceRecognition()
        await voice_recognition.initialize()
        logger.info("✅ Voice Recognition initialized")
        
        voice_synthesis = VoiceSynthesis()
        await voice_synthesis.initialize()
        logger.info("✅ Voice Synthesis initialized")
        
        action_executor = ActionExecutor()
        await action_executor.initialize()
        logger.info("✅ Action Executor initialized")
        
        conversation_manager = ConversationManager(
            nlp_engine=nlp_engine,
            voice_synthesis=voice_synthesis,
            action_executor=action_executor
        )
        logger.info("✅ Conversation Manager initialized")
        
        # Start background voice listening task
        asyncio.create_task(voice_listening_loop())
        logger.info("✅ Voice listening started")
        
        logger.info("🎉 VAYNSAR is ready!")
        
    except Exception as e:
        logger.error(f"❌ Failed to initialize VAYNSAR: {e}")
        raise
    
    yield
    
    # Cleanup on shutdown
    logger.info("🛑 Shutting down VAYNSAR...")
    if voice_recognition:
        await voice_recognition.cleanup()
    if voice_synthesis:
        await voice_synthesis.cleanup()
    logger.info("✅ Cleanup completed")

# Create FastAPI app
app = FastAPI(
    title="VAYNSAR AI Assistant",
    description="Advanced AI Assistant with Voice Interaction and Holographic UI",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(api_router, prefix="/api/v1")

# WebSocket endpoint for real-time communication
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket_manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_json()
            
            # Handle different message types
            if data.get("type") == "voice_input":
                # Process voice input
                response = await process_voice_message(data.get("audio_data"))
                await websocket_manager.send_personal_message(response, websocket)
            
            elif data.get("type") == "text_input":
                # Process text input
                response = await process_text_message(data.get("message"))
                await websocket_manager.send_personal_message(response, websocket)
            
            elif data.get("type") == "command":
                # Execute command
                response = await execute_command(data.get("command"), data.get("params", {}))
                await websocket_manager.send_personal_message(response, websocket)
                
    except WebSocketDisconnect:
        websocket_manager.disconnect(websocket)

async def voice_listening_loop():
    """Background task for continuous voice listening"""
    if not voice_recognition:
        return
        
    logger.info("🎤 Starting voice listening loop...")
    
    while True:
        try:
            # Listen for wake word
            if await voice_recognition.listen_for_wake_word():
                logger.info("👂 Wake word detected!")
                
                # Capture voice input
                audio_data = await voice_recognition.capture_voice_input()
                if audio_data:
                    # Transcribe to text
                    text = await voice_recognition.transcribe_audio(audio_data)
                    if text:
                        logger.info(f"🗣️ Voice input: {text}")
                        
                        # Process through conversation manager
                        response = await conversation_manager.process_input(text, input_type="voice")
                        
                        # Broadcast to connected clients
                        await websocket_manager.broadcast({
                            "type": "voice_interaction",
                            "input": text,
                            "response": response
                        })
            
            # Small delay to prevent excessive CPU usage
            await asyncio.sleep(0.1)
            
        except Exception as e:
            logger.error(f"❌ Error in voice listening loop: {e}")
            await asyncio.sleep(1)

async def process_voice_message(audio_data: bytes) -> dict:
    """Process voice message from WebSocket"""
    try:
        # Transcribe audio
        text = await voice_recognition.transcribe_audio(audio_data)
        if not text:
            return {"error": "Could not transcribe audio"}
        
        # Process through conversation manager
        response = await conversation_manager.process_input(text, input_type="voice")
        return response
        
    except Exception as e:
        logger.error(f"❌ Error processing voice message: {e}")
        return {"error": str(e)}

async def process_text_message(message: str) -> dict:
    """Process text message from WebSocket"""
    try:
        response = await conversation_manager.process_input(message, input_type="text")
        return response
        
    except Exception as e:
        logger.error(f"❌ Error processing text message: {e}")
        return {"error": str(e)}

async def execute_command(command: str, params: dict) -> dict:
    """Execute direct command"""
    try:
        result = await action_executor.execute_command(command, params)
        return {"success": True, "result": result}
        
    except Exception as e:
        logger.error(f"❌ Error executing command: {e}")
        return {"success": False, "error": str(e)}

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "version": "1.0.0",
        "components": {
            "nlp_engine": nlp_engine is not None,
            "voice_recognition": voice_recognition is not None,
            "voice_synthesis": voice_synthesis is not None,
            "action_executor": action_executor is not None,
            "conversation_manager": conversation_manager is not None
        }
    }

# Root endpoint
@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "VAYNSAR AI Assistant API",
        "version": "1.0.0",
        "status": "operational",
        "docs": "/docs"
    }

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level="info"
    )