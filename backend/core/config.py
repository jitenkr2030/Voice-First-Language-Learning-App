"""
Application configuration settings
"""

import os
from typing import List, Optional
from pydantic_settings import BaseSettings
from pydantic import AnyHttpUrl, validator


class Settings(BaseSettings):
    """Application settings"""
    
    # API Settings
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "Voice-First Language Learning API"
    VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # Security
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-super-secret-key-change-in-production")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 8  # 8 days
    
    # Database
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql://user:password@localhost/voice_learning"
    )
    
    # Redis
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    
    # CORS
    ALLOWED_HOSTS: List[str] = [
        "http://localhost:3000",
        "http://localhost:19006",  # Expo dev server
        "https://yourdomain.com"
    ]
    
    # OpenAI API
    OPENAI_API_KEY: Optional[str] = os.getenv("OPENAI_API_KEY")
    OPENAI_ORG_ID: Optional[str] = os.getenv("OPENAI_ORG_ID")
    
    # Azure Speech Services
    AZURE_SPEECH_KEY: Optional[str] = os.getenv("AZURE_SPEECH_KEY")
    AZURE_SPEECH_REGION: Optional[str] = os.getenv("AZURE_SPEECH_REGION")
    
    # VibeVoice Settings
    VIBEVOICE_MODEL_PATH: str = os.getenv("VIBEVOICE_MODEL_PATH", "/models/vibevoice")
    VIBEVOICE_VOICES_PATH: str = os.getenv("VIBEVOICE_VOICES_PATH", "/voices")
    VIBEVOICE_SAMPLE_RATE: int = 22050
    
    # Whisper Model
    WHISPER_MODEL_SIZE: str = os.getenv("WHISPER_MODEL_SIZE", "large-v3")
    WHISPER_DEVICE: str = os.getenv("WHISPER_DEVICE", "cuda" if torch.cuda.is_available() else "cpu")
    
    # File Storage
    AWS_ACCESS_KEY_ID: Optional[str] = os.getenv("AWS_ACCESS_KEY_ID")
    AWS_SECRET_ACCESS_KEY: Optional[str] = os.getenv("AWS_SECRET_ACCESS_KEY")
    AWS_S3_BUCKET: str = os.getenv("AWS_S3_BUCKET", "voice-learning-audio")
    AWS_REGION: str = os.getenv("AWS_REGION", "us-east-1")
    
    # Audio Processing
    AUDIO_SAMPLE_RATE: int = 16000
    AUDIO_CHUNK_SIZE: int = 1024
    MAX_AUDIO_DURATION: int = 300  # 5 minutes
    SUPPORTED_AUDIO_FORMATS: List[str] = ["wav", "mp3", "m4a", "flac"]
    
    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 60
    RATE_LIMIT_PER_HOUR: int = 1000
    
    # WebSocket
    WEBSOCKET_PING_INTERVAL: int = 20
    WEBSOCKET_PING_TIMEOUT: int = 10
    
    # Payment (for future use)
    STRIPE_PUBLISHABLE_KEY: Optional[str] = os.getenv("STRIPE_PUBLISHABLE_KEY")
    STRIPE_SECRET_KEY: Optional[str] = os.getenv("STRIPE_SECRET_KEY")
    
    # Email (for notifications)
    SMTP_HOST: Optional[str] = os.getenv("SMTP_HOST")
    SMTP_PORT: int = 587
    SMTP_USER: Optional[str] = os.getenv("SMTP_USER")
    SMTP_PASSWORD: Optional[str] = os.getenv("SMTP_PASSWORD")
    EMAILS_FROM_EMAIL: Optional[str] = os.getenv("EMAILS_FROM_EMAIL")
    
    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # Monitoring
    SENTRY_DSN: Optional[str] = os.getenv("SENTRY_DSN")
    PROMETHEUS_PORT: int = 8001
    
    # AI Model Settings
    MAX_TOKENS: int = 4000
    TEMPERATURE: float = 0.7
    TOP_P: float = 0.9
    
    # Roleplay Settings
    DEFAULT_ROLEPLAY_DURATION: int = 30  # minutes
    MAX_ROLEPLAY_PARTICIPANTS: int = 4
    ROLEPLAY_SCENARIOS: List[str] = [
        "job_interview",
        "visa_interview",
        "customer_support",
        "hospital_conversation",
        "restaurant_order",
        "hotel_booking",
        "corporate_meeting",
        "college_presentation",
        "bank_visit",
        "airport_checkin"
    ]
    
    # Pronunciation Scoring
    PRONUNCIATION_WEIGHTS: dict = {
        "accuracy": 0.4,
        "fluency": 0.3,
        "prosody": 0.2,
        "naturalness": 0.1
    }
    
    # CEFR Levels
    CEFR_LEVELS: List[str] = ["A1", "A2", "B1", "B2", "C1", "C2"]
    
    # Institute Settings
    DEFAULT_BATCH_SIZE: int = 30
    MAX_BATCHES_PER_INSTITUTE: int = 100
    
    # Certificate Settings
    CERTIFICATE_TEMPLATE_PATH: str = "/templates/certificate.pdf"
    CERTIFICATE_ISSUER: str = "Voice Learning Academy"
    
    @validator("ALLOWED_HOSTS", pre=True)
    def assemble_cors_origins(cls, v):
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, (list, str)):
            return v
        else:
            raise ValueError(v)
    
    class Config:
        case_sensitive = True
        env_file = ".env"


# Import torch after defining Settings to avoid circular import
try:
    import torch
except ImportError:
    torch = None


settings = Settings()
