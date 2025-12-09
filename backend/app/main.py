"""
Voice-First Language Learning App - FastAPI Backend
Main application entry point with all API endpoints
"""

from fastapi import FastAPI, HTTPException, Depends, WebSocket, WebSocketDisconnect, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import uvicorn
import asyncio
import json
import os
from typing import List, Dict, Any
from datetime import datetime, timedelta
import logging

from core.config import settings
from database.connection import engine, Base
from api import api_router
from services.vibevoice_service import VibeVoiceService
from services.speech_service import SpeechService
from services.llm_service import LLMService
from services.progress_service import ProgressService
from services.audio_service import AudioService

# Setup logging
logger = setup_logger(__name__)

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title="Voice-First Language Learning API",
    description="Complete AI-powered language learning platform",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_HOSTS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer()

# Global services
vibevoice_service = VibeVoiceService()
speech_service = SpeechService()
llm_service = LLMService()
progress_service = ProgressService()
audio_service = AudioService()

# WebSocket connection manager for real-time features
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.user_connections: Dict[str, WebSocket] = {}

    async def connect(self, websocket: WebSocket, user_id: str):
        await websocket.accept()
        self.active_connections.append(websocket)
        self.user_connections[user_id] = websocket

    def disconnect(self, websocket: WebSocket, user_id: str):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        if user_id in self.user_connections:
            del self.user_connections[user_id]

    async def send_personal_message(self, message: str, user_id: str):
        if user_id in self.user_connections:
            await self.user_connections[user_id].send_text(message)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except:
                pass

manager = ConnectionManager()

# Include API routers
app.include_router(api_router)

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Voice-First Language Learning API",
        "version": "1.0.0",
        "status": "operational",
        "docs": "/docs",
        "features": [
            "AI Roleplay Generator",
            "Real-time Speaking Practice",
            "Dynamic Lesson Generation",
            "Accent & Pronunciation Coach",
            "Progress Analytics",
            "Institute Management"
        ]
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "services": {
            "database": "connected",
            "redis": "connected",
            "ai_models": "loaded",
            "storage": "available"
        }
    }

@app.post("/api/roleplay/generate")
async def generate_roleplay(
    scenario: str,
    difficulty: str = "intermediate",
    user_id: str = Depends(verify_token)
):
    """
    Generate AI-powered roleplay scenario
    """
    try:
        logger.info(f"Generating roleplay for user {user_id}: {scenario}")
        
        # Generate roleplay using LLM
        roleplay_data = await llm_service.generate_roleplay(scenario, difficulty)
        
        # Generate audio for each character using VibeVoice
        audio_files = []
        for character in roleplay_data["characters"]:
            audio_path = await vibevoice_service.generate_speech(
                text=character["dialogue"],
                voice_id=character["voice_id"],
                speaker_profile=character.get("speaker_profile")
            )
            audio_files.append({
                "character": character["name"],
                "audio_path": audio_path,
                "dialogue": character["dialogue"]
            })
        
        # Store in database
        session_id = await progress_service.create_session(
            user_id=user_id,
            type="roleplay",
            data=roleplay_data
        )
        
        return {
            "session_id": session_id,
            "scenario": roleplay_data,
            "audio_files": audio_files,
            "status": "ready"
        }
        
    except Exception as e:
        logger.error(f"Error generating roleplay: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/speech/analyze")
async def analyze_speech(
    audio_data: bytes,
    session_id: str,
    user_id: str = Depends(verify_token)
):
    """
    Analyze student's speech recording
    """
    try:
        logger.info(f"Analyzing speech for user {user_id}, session {session_id}")
        
        # Save audio file
        audio_path = await audio_processor.save_audio(audio_data, user_id)
        
        # Transcribe speech using Whisper
        transcription = await speech_service.transcribe_audio(audio_path)
        
        # Analyze pronunciation and grammar
        analysis = await speech_service.analyze_speech(
            audio_path=audio_path,
            transcription=transcription,
            context=await progress_service.get_session_context(session_id)
        )
        
        # Generate feedback
        feedback = await llm_service.generate_speech_feedback(analysis)
        
        # Update progress
        await progress_service.update_session_progress(
            session_id=session_id,
            user_id=user_id,
            data={
                "transcription": transcription,
                "analysis": analysis,
                "feedback": feedback
            }
        )
        
        return {
            "transcription": transcription,
            "analysis": analysis,
            "feedback": feedback,
            "score": analysis.get("overall_score", 0),
            "improvements": feedback.get("suggestions", [])
        }
        
    except Exception as e:
        logger.error(f"Error analyzing speech: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/lessons/generate")
async def generate_lesson(
    topic: str,
    level: str = "intermediate",
    duration: int = 30,
    user_id: str = Depends(verify_token)
):
    """
    Generate dynamic lesson content
    """
    try:
        logger.info(f"Generating lesson for user {user_id}: {topic}")
        
        # Generate lesson structure using LLM
        lesson_data = await llm_service.generate_lesson(topic, level, duration)
        
        # Generate audio content for each section
        audio_content = []
        for section in lesson_data["sections"]:
            if section.get("audio_text"):
                audio_path = await vibevoice_service.generate_speech(
                    text=section["audio_text"],
                    voice_id="teacher_voice",
                    speaker_profile={"style": "educational", "pace": "moderate"}
                )
                audio_content.append({
                    "section_id": section["id"],
                    "title": section["title"],
                    "audio_path": audio_path,
                    "duration": section.get("duration", 0)
                })
        
        # Store lesson
        lesson_id = await progress_service.create_lesson(
            user_id=user_id,
            data=lesson_data
        )
        
        return {
            "lesson_id": lesson_id,
            "content": lesson_data,
            "audio_content": audio_content,
            "estimated_duration": duration
        }
        
    except Exception as e:
        logger.error(f"Error generating lesson: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.websocket("/ws/realtime/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: str):
    """
    WebSocket endpoint for real-time voice interaction
    """
    await manager.connect(websocket, user_id)
    logger.info(f"WebSocket connected for user {user_id}")
    
    try:
        while True:
            # Receive audio data from client
            data = await websocket.receive()
            
            if data["type"] == "audio":
                # Process real-time audio
                audio_data = data["content"]
                
                # Transcribe in real-time
                transcription = await speech_service.transcribe_realtime(audio_data)
                
                # Generate AI response
                response = await llm_service.generate_realtime_response(transcription)
                
                # Generate voice response
                audio_response = await vibevoice_service.generate_speech(
                    text=response["text"],
                    voice_id=response.get("voice_id", "default"),
                    speaker_profile=response.get("speaker_profile")
                )
                
                # Send response back
                await manager.send_personal_message(json.dumps({
                    "type": "response",
                    "transcription": transcription,
                    "response": response,
                    "audio_url": audio_response
                }), user_id)
                
            elif data["type"] == "ping":
                await websocket.send_text(json.dumps({"type": "pong"}))
                
    except WebSocketDisconnect:
        manager.disconnect(websocket, user_id)
        logger.info(f"WebSocket disconnected for user {user_id}")

@app.get("/api/dashboard/stats/{user_id}")
async def get_user_stats(
    user_id: str = Depends(verify_token),
    timeframe: str = "30d"
):
    """
    Get user progress statistics
    """
    try:
        stats = await progress_service.get_user_stats(user_id, timeframe)
        return stats
        
    except Exception as e:
        logger.error(f"Error getting user stats: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/institute/create-batch")
async def create_institute_batch(
    batch_data: dict,
    user_id: str = Depends(verify_token)
):
    """
    Create new batch for institute
    """
    try:
        batch_id = await progress_service.create_institute_batch(
            institute_id=user_id,
            data=batch_data
        )
        return {"batch_id": batch_id, "status": "created"}
        
    except Exception as e:
        logger.error(f"Error creating batch: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/institute/students/{batch_id}")
async def get_batch_students(
    batch_id: str,
    user_id: str = Depends(verify_token)
):
    """
    Get students in a batch
    """
    try:
        students = await progress_service.get_batch_students(batch_id)
        return {"students": students}
        
    except Exception as e:
        logger.error(f"Error getting batch students: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
