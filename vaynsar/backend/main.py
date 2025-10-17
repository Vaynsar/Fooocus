"""
VAYNSAR - Main FastAPI Server
Central coordinator for all VAYNSAR systems
"""

import asyncio
import logging
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import Dict, List, Optional
from datetime import datetime
import json

# Import VAYNSAR components
from core import VoiceRecognition, NLPEngine, VoiceSynthesis, DialogueManager
from modules import (
    SecurityModule,
    AutomationModule,
    ResearchAssistant,
    HealthModule,
    FinanceModule,
    WorkshopModule
)
from integrations import DatabaseManager, APIManager

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="VAYNSAR",
    description="Advanced AI Assistant API",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class VAYNSAR:
    """
    Main VAYNSAR system coordinator
    """
    
    def __init__(self):
        # Core components
        self.voice_recognition = VoiceRecognition()
        self.nlp_engine = NLPEngine()
        self.tts_engine = VoiceSynthesis()
        self.dialogue_manager = DialogueManager()
        
        # Modules
        self.security = SecurityModule()
        self.automation = AutomationModule()
        self.research = ResearchAssistant()
        self.health = HealthModule()
        self.finance = FinanceModule()
        self.workshop = WorkshopModule()
        
        # Integrations
        self.database = None
        self.api_manager = None
        
        # Active WebSocket connections
        self.active_connections: List[WebSocket] = []
        
        logger.info("VAYNSAR system initialized")
    
    async def initialize(self, config: Dict):
        """Initialize all systems"""
        try:
            # Initialize database
            if "database" in config:
                self.database = DatabaseManager(
                    postgres_config=config["database"]["postgres"],
                    redis_config=config["database"]["redis"]
                )
                await self.database.initialize()
            
            # Initialize API manager
            if "apis" in config:
                self.api_manager = APIManager(config["apis"])
            
            logger.info("VAYNSAR fully initialized")
        
        except Exception as e:
            logger.error(f"Initialization error: {e}")
            raise
    
    async def process_command(
        self,
        text: str,
        session_id: str = "default"
    ) -> Dict:
        """
        Process user command through all systems
        
        Args:
            text: User input text
            session_id: Session identifier
            
        Returns:
            Response dictionary
        """
        try:
            logger.info(f"Processing command: {text}")
            
            # Process through NLP engine
            nlp_result = await self.nlp_engine.process_input(text)
            
            intent = nlp_result["intent"]
            entities = nlp_result["entities"]
            response_text = nlp_result["response"]
            emotion = nlp_result["emotion"]
            
            # Handle dialogue management
            dialogue_response = await self.dialogue_manager.handle_user_input(
                text,
                intent.value if hasattr(intent, "value") else str(intent),
                entities,
                self.nlp_engine
            )
            
            # Execute commands based on intent
            action_result = None
            
            if intent.value == "command":
                action_result = await self.execute_action(text, entities)
            
            # Save to database
            if self.database:
                await self.database.conversations.save_message(
                    session_id=session_id,
                    role="user",
                    content=text,
                    intent=intent.value if hasattr(intent, "value") else str(intent),
                    entities=entities,
                    emotion=emotion.value if hasattr(emotion, "value") else str(emotion)
                )
                
                await self.database.conversations.save_message(
                    session_id=session_id,
                    role="assistant",
                    content=response_text,
                    emotion=emotion.value if hasattr(emotion, "value") else str(emotion)
                )
            
            return {
                "response": response_text,
                "intent": intent.value if hasattr(intent, "value") else str(intent),
                "entities": entities,
                "emotion": emotion.value if hasattr(emotion, "value") else str(emotion),
                "action_result": action_result,
                "timestamp": datetime.now().isoformat()
            }
        
        except Exception as e:
            logger.error(f"Error processing command: {e}")
            return {
                "response": "I apologize, but I encountered an error processing your request.",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def execute_action(self, command: str, entities: Dict) -> Optional[Dict]:
        """
        Execute action based on command
        
        Args:
            command: Command text
            entities: Extracted entities
            
        Returns:
            Action result
        """
        command_lower = command.lower()
        
        # Smart home control
        if any(device in entities.get("devices", []) for device in ["light", "lock", "thermostat"]):
            result = await self.automation.execute_command(command, entities)
            return {"module": "automation", "result": result}
        
        # Security checks
        if "security" in command_lower or "camera" in command_lower:
            status = await self.security.get_security_status()
            return {"module": "security", "result": status}
        
        # Research queries
        if "research" in command_lower or "papers" in command_lower:
            # Extract search query
            query = command_lower.replace("research", "").replace("papers", "").strip()
            papers = await self.research.search_papers(query)
            return {"module": "research", "result": papers}
        
        # Health queries
        if "health" in command_lower or "fitness" in command_lower:
            summary = await self.health.get_health_summary()
            return {"module": "health", "result": summary}
        
        # Finance queries
        if "finance" in command_lower or "portfolio" in command_lower:
            summary = await self.finance.get_financial_summary()
            return {"module": "finance", "result": summary}
        
        # Workshop queries
        if "workshop" in command_lower or "printer" in command_lower:
            status = await self.workshop.get_workshop_status()
            return {"module": "workshop", "result": status}
        
        return None
    
    async def broadcast_message(self, message: Dict):
        """Broadcast message to all connected WebSocket clients"""
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except:
                pass


# Initialize VAYNSAR instance
vaynsar = VAYNSAR()


@app.on_event("startup")
async def startup_event():
    """Initialize VAYNSAR on startup"""
    config = {
        "database": {
            "postgres": {
                "host": "localhost",
                "database": "vaynsar",
                "user": "suryansh",
                "password": "password"
            },
            "redis": {
                "host": "localhost",
                "port": 6379
            }
        },
        "apis": {
            "weather_api_key": "",
            "news_api_key": "",
            "pushover_token": "",
            "telegram_token": ""
        }
    }
    
    try:
        await vaynsar.initialize(config)
    except Exception as e:
        logger.warning(f"Failed to initialize some systems: {e}")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    if vaynsar.database:
        await vaynsar.database.close()


# REST API Endpoints

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": "VAYNSAR",
        "version": "1.0.0",
        "status": "operational",
        "message": "Advanced AI Assistant System"
    }


@app.get("/api/status")
async def get_status():
    """Get system status"""
    return {
        "status": "operational",
        "modules": {
            "security": "active",
            "automation": "active",
            "research": "active",
            "health": "active",
            "finance": "active",
            "workshop": "active"
        },
        "timestamp": datetime.now().isoformat()
    }


@app.post("/api/command")
async def process_command(data: Dict):
    """
    Process text command
    
    Request body:
        {
            "text": "command text",
            "session_id": "optional session id"
        }
    """
    text = data.get("text", "")
    session_id = data.get("session_id", "default")
    
    if not text:
        raise HTTPException(status_code=400, detail="Text is required")
    
    result = await vaynsar.process_command(text, session_id)
    return result


@app.get("/api/security/status")
async def get_security_status():
    """Get security system status"""
    status = await vaynsar.security.get_security_status()
    return status


@app.post("/api/security/lockdown")
async def activate_lockdown(data: Dict):
    """Activate lockdown mode"""
    await vaynsar.security.activate_lockdown()
    return {"status": "lockdown activated"}


@app.get("/api/automation/status")
async def get_automation_status():
    """Get automation system status"""
    status = await vaynsar.automation.get_status()
    return status


@app.post("/api/automation/scene")
async def activate_scene(data: Dict):
    """Activate scene"""
    scene_name = data.get("scene", "")
    if not scene_name:
        raise HTTPException(status_code=400, detail="Scene name required")
    
    success = await vaynsar.automation.scene_manager.activate_scene(scene_name)
    return {"success": success, "scene": scene_name}


@app.get("/api/research/papers")
async def search_papers(query: str, source: str = "arxiv"):
    """Search research papers"""
    papers = await vaynsar.research.search_papers(query, source)
    return {"papers": papers}


@app.get("/api/health/summary")
async def get_health_summary():
    """Get health summary"""
    summary = await vaynsar.health.get_health_summary()
    return summary


@app.get("/api/finance/summary")
async def get_finance_summary():
    """Get financial summary"""
    summary = await vaynsar.finance.get_financial_summary()
    return summary


@app.get("/api/workshop/status")
async def get_workshop_status():
    """Get workshop status"""
    status = await vaynsar.workshop.get_workshop_status()
    return status


# WebSocket Endpoint

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for real-time communication
    """
    await websocket.accept()
    vaynsar.active_connections.append(websocket)
    
    try:
        logger.info("WebSocket client connected")
        
        # Send welcome message
        await websocket.send_json({
            "type": "connection",
            "message": "Connected to VAYNSAR",
            "timestamp": datetime.now().isoformat()
        })
        
        while True:
            # Receive message
            data = await websocket.receive_json()
            
            message_type = data.get("type", "command")
            
            if message_type == "command":
                # Process command
                text = data.get("text", "")
                session_id = data.get("session_id", "default")
                
                result = await vaynsar.process_command(text, session_id)
                
                # Send response
                await websocket.send_json({
                    "type": "response",
                    "data": result
                })
            
            elif message_type == "ping":
                # Respond to ping
                await websocket.send_json({
                    "type": "pong",
                    "timestamp": datetime.now().isoformat()
                })
    
    except WebSocketDisconnect:
        logger.info("WebSocket client disconnected")
        vaynsar.active_connections.remove(websocket)
    
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        vaynsar.active_connections.remove(websocket)


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
