"""
VAYNSAR Configuration Settings
"""

import os
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field

class Settings(BaseSettings):
    """Application settings"""
    
    # Application
    APP_NAME: str = "VAYNSAR"
    VERSION: str = "1.0.0"
    DEBUG: bool = Field(default=False, env="DEBUG")
    
    # Database
    POSTGRES_URL: str = Field(
        default="postgresql://suryansh:secure_password@localhost:5432/vaynsar",
        env="POSTGRES_URL"
    )
    
    # Redis
    REDIS_URL: str = Field(default="redis://localhost:6379", env="REDIS_URL")
    
    # Ollama/LLM
    OLLAMA_HOST: str = Field(default="http://localhost:11434", env="OLLAMA_HOST")
    LLM_MODEL: str = Field(default="llama3", env="LLM_MODEL")
    LLM_TEMPERATURE: float = Field(default=0.7, env="LLM_TEMPERATURE")
    
    # Voice Recognition
    WHISPER_MODEL: str = Field(default="base", env="WHISPER_MODEL")
    WAKE_WORD: str = Field(default="vaynsar", env="WAKE_WORD")
    VOICE_CONFIDENCE_THRESHOLD: float = Field(default=0.8, env="VOICE_CONFIDENCE_THRESHOLD")
    
    # Text-to-Speech
    TTS_ENGINE: str = Field(default="piper", env="TTS_ENGINE")  # piper or coqui
    TTS_VOICE: str = Field(default="en_GB-alan-medium", env="TTS_VOICE")
    TTS_SPEED: float = Field(default=1.0, env="TTS_SPEED")
    
    # Audio Settings
    SAMPLE_RATE: int = Field(default=16000, env="SAMPLE_RATE")
    CHUNK_SIZE: int = Field(default=1024, env="CHUNK_SIZE")
    CHANNELS: int = Field(default=1, env="CHANNELS")
    
    # Security
    SECRET_KEY: str = Field(
        default="your-secret-key-change-this-in-production",
        env="SECRET_KEY"
    )
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=30, env="ACCESS_TOKEN_EXPIRE_MINUTES")
    
    # Home Assistant
    HOMEASSISTANT_URL: Optional[str] = Field(default=None, env="HOMEASSISTANT_URL")
    HOMEASSISTANT_TOKEN: Optional[str] = Field(default=None, env="HOMEASSISTANT_TOKEN")
    
    # External APIs
    OPENAI_API_KEY: Optional[str] = Field(default=None, env="OPENAI_API_KEY")
    GOOGLE_API_KEY: Optional[str] = Field(default=None, env="GOOGLE_API_KEY")
    WEATHER_API_KEY: Optional[str] = Field(default=None, env="WEATHER_API_KEY")
    
    # File Paths
    MODELS_DIR: str = Field(default="./models", env="MODELS_DIR")
    DATA_DIR: str = Field(default="./data", env="DATA_DIR")
    LOGS_DIR: str = Field(default="./logs", env="LOGS_DIR")
    UPLOADS_DIR: str = Field(default="./uploads", env="UPLOADS_DIR")
    
    # Conversation Settings
    CONVERSATION_MEMORY_DAYS: int = Field(default=30, env="CONVERSATION_MEMORY_DAYS")
    MAX_CONVERSATION_LENGTH: int = Field(default=50, env="MAX_CONVERSATION_LENGTH")
    
    # Security Settings
    SECURITY_ALERT_LEVEL: str = Field(default="medium", env="SECURITY_ALERT_LEVEL")
    CAMERA_RECORDING_ENABLED: bool = Field(default=True, env="CAMERA_RECORDING_ENABLED")
    
    # UI Settings
    HOLOGRAPHIC_UI_ENABLED: bool = Field(default=True, env="HOLOGRAPHIC_UI_ENABLED")
    UI_THEME: str = Field(default="dark", env="UI_THEME")
    
    # Performance Settings
    MAX_WORKERS: int = Field(default=4, env="MAX_WORKERS")
    CACHE_TTL: int = Field(default=3600, env="CACHE_TTL")  # 1 hour
    
    class Config:
        env_file = ".env"
        case_sensitive = True

# Create global settings instance
settings = Settings()

# Ensure directories exist
os.makedirs(settings.MODELS_DIR, exist_ok=True)
os.makedirs(settings.DATA_DIR, exist_ok=True)
os.makedirs(settings.LOGS_DIR, exist_ok=True)
os.makedirs(settings.UPLOADS_DIR, exist_ok=True)