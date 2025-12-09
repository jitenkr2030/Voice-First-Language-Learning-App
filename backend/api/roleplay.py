"""
Roleplay API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from typing import List, Optional
import uuid
import os

from ..core.config import settings
from ..models.database import User, Conversation, ConversationTurn
from ..database.connection import get_db
from ..services.roleplay_service import RoleplayService
from ..services.speech_service import SpeechService
from ..services.audio_service import AudioService
from ..schemas.roleplay import (
    ScenarioRequest, ScenarioResponse, ConversationResponse,
    TurnResponse, UserResponse as UserResponseSchema
)

router = APIRouter(prefix="/roleplay", tags=["roleplay"])
security = HTTPBearer()
roleplay_service = RoleplayService()
speech_service = SpeechService()
audio_service = AudioService()

@router.post("/scenarios", response_model=ScenarioResponse)
async def generate_scenario(
    request: ScenarioRequest,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Generate a roleplay scenario"""
    user_id = roleplay_service.verify_token(credentials.credentials)
    scenario = await roleplay_service.generate_scenario(
        user_id, request, db
    )
    return scenario

@router.get("/scenarios", response_model=List[ScenarioResponse])
async def get_scenarios(
    difficulty: Optional[str] = None,
    topic: Optional[str] = None,
    limit: int = 10,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Get available scenarios"""
    user_id = roleplay_service.verify_token(credentials.credentials)
    scenarios = await roleplay_service.get_scenarios(
        user_id, difficulty, topic, limit, db
    )
    return scenarios

@router.post("/conversations", response_model=ConversationResponse)
async def start_conversation(
    request: dict,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Start a new conversation"""
    user_id = roleplay_service.verify_token(credentials.credentials)
    scenario_id = request.get("scenario_id")
    
    conversation = await roleplay_service.start_conversation(
        user_id, scenario_id, db
    )
    return conversation

@router.get("/conversations/{conversation_id}", response_model=ConversationResponse)
async def get_conversation(
    conversation_id: str,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Get conversation details"""
    user_id = roleplay_service.verify_token(credentials.credentials)
    conversation = await roleplay_service.get_conversation(
        user_id, conversation_id, db
    )
    return conversation

@router.get("/conversations/{conversation_id}/turns", response_model=List[TurnResponse])
async def get_conversation_turns(
    conversation_id: str,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Get all turns in a conversation"""
    user_id = roleplay_service.verify_token(credentials.credentials)
    turns = await roleplay_service.get_conversation_turns(
        user_id, conversation_id, db
    )
    return turns

@router.post("/conversations/{conversation_id}/response")
async def submit_user_response(
    conversation_id: str,
    audio_file: UploadFile = File(...),
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Submit user audio response"""
    user_id = roleplay_service.verify_token(credentials.credentials)
    
    # Save uploaded audio file
    file_id = str(uuid.uuid4())
    audio_path = f"/tmp/{file_id}.wav"
    
    with open(audio_path, "wb") as buffer:
        content = await audio_file.read()
        buffer.write(content)
    
    try:
        # Transcribe audio
        transcription = await speech_service.transcribe_audio(audio_path)
        
        # Process response and generate AI reply
        result = await roleplay_service.process_user_response(
            user_id, conversation_id, transcription["text"], db
        )
        
        return result
    finally:
        # Clean up temporary file
        if os.path.exists(audio_path):
            os.remove(audio_path)

@router.post("/conversations/{conversation_id}/feedback")
async def get_conversation_feedback(
    conversation_id: str,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Get detailed feedback for a conversation"""
    user_id = roleplay_service.verify_token(credentials.credentials)
    feedback = await roleplay_service.get_conversation_feedback(
        user_id, conversation_id, db
    )
    return feedback

@router.post("/conversations/{conversation_id}/end")
async def end_conversation(
    conversation_id: str,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """End a conversation and calculate final score"""
    user_id = roleplay_service.verify_token(credentials.credentials)
    result = await roleplay_service.end_conversation(
        user_id, conversation_id, db
    )
    return result

@router.get("/statistics", response_model=dict)
async def get_roleplay_statistics(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Get user's roleplay statistics"""
    user_id = roleplay_service.verify_token(credentials.credentials)
    stats = await roleplay_service.get_user_statistics(user_id, db)
    return stats