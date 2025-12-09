"""
Speech Analysis API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from typing import List, Optional
import uuid
import os

from ..core.config import settings
from ..models.database import User, SpeechAnalysis
from ..database.connection import get_db
from ..services.speech_service import SpeechService
from ..services.pronunciation_service import PronunciationService
from ..schemas.speech import (
    SpeechAnalysisResponse, PronunciationFeedback,
    FluencyAnalysis, AudioUploadResponse
)

router = APIRouter(prefix="/speech", tags=["speech"])
security = HTTPBearer()
speech_service = SpeechService()
pronunciation_service = PronunciationService()

@router.post("/transcribe", response_model=dict)
async def transcribe_audio(
    audio_file: UploadFile = File(...),
    language: str = Form("en"),
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """Transcribe audio file to text"""
    user_id = speech_service.verify_token(credentials.credentials)
    
    # Save uploaded audio file temporarily
    file_id = str(uuid.uuid4())
    audio_path = f"/tmp/{file_id}_{audio_file.filename}"
    
    try:
        with open(audio_path, "wb") as buffer:
            content = await audio_file.read()
            buffer.write(content)
        
        # Transcribe audio
        result = await speech_service.transcribe_audio(
            audio_path, language=language
        )
        
        return {
            "transcription": result["text"],
            "confidence": result.get("confidence", 0.0),
            "language": result.get("language", language),
            "duration": result.get("duration", 0.0)
        }
    finally:
        # Clean up temporary file
        if os.path.exists(audio_path):
            os.remove(audio_path)

@router.post("/analyze", response_model=SpeechAnalysisResponse)
async def analyze_speech(
    audio_file: UploadFile = File(...),
    reference_text: Optional[str] = Form(None),
    exercise_type: Optional[str] = Form("pronunciation"),
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Comprehensive speech analysis"""
    user_id = speech_service.verify_token(credentials.credentials)
    
    # Save uploaded audio file temporarily
    file_id = str(uuid.uuid4())
    audio_path = f"/tmp/{file_id}_{audio_file.filename}"
    
    try:
        with open(audio_path, "wb") as buffer:
            content = await audio_file.read()
            buffer.write(content)
        
        # Perform comprehensive analysis
        analysis = await speech_service.comprehensive_analysis(
            audio_path, reference_text, exercise_type, db
        )
        
        return analysis
    finally:
        # Clean up temporary file
        if os.path.exists(audio_path):
            os.remove(audio_path)

@router.post("/pronunciation", response_model=PronunciationFeedback)
async def analyze_pronunciation(
    audio_file: UploadFile = File(...),
    reference_text: str = Form(...),
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Analyze pronunciation accuracy"""
    user_id = speech_service.verify_token(credentials.credentials)
    
    # Save uploaded audio file temporarily
    file_id = str(uuid.uuid4())
    audio_path = f"/tmp/{file_id}_{audio_file.filename}"
    
    try:
        with open(audio_path, "wb") as buffer:
            content = await audio_file.read()
            buffer.write(content)
        
        # Analyze pronunciation
        feedback = await pronunciation_service.analyze_pronunciation(
            audio_path, reference_text, user_id, db
        )
        
        return feedback
    finally:
        # Clean up temporary file
        if os.path.exists(audio_path):
            os.remove(audio_path)

@router.post("/fluency", response_model=FluencyAnalysis)
async def analyze_fluency(
    audio_file: UploadFile = File(...),
    reference_text: Optional[str] = Form(None),
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Analyze speech fluency"""
    user_id = speech_service.verify_token(credentials.credentials)
    
    # Save uploaded audio file temporarily
    file_id = str(uuid.uuid4())
    audio_path = f"/tmp/{file_id}_{audio_file.filename}"
    
    try:
        with open(audio_path, "wb") as buffer:
            content = await audio_file.read()
            buffer.write(content)
        
        # Analyze fluency
        analysis = await speech_service.analyze_fluency(
            audio_path, reference_text, user_id, db
        )
        
        return analysis
    finally:
        # Clean up temporary file
        if os.path.exists(audio_path):
            os.remove(audio_path)

@router.get("/history", response_model=List[SpeechAnalysisResponse])
async def get_speech_analysis_history(
    limit: int = 20,
    offset: int = 0,
    exercise_type: Optional[str] = None,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Get user's speech analysis history"""
    user_id = speech_service.verify_token(credentials.credentials)
    
    query = db.query(SpeechAnalysis).filter(
        SpeechAnalysis.user_id == user_id
    ).order_by(SpeechAnalysis.created_at.desc())
    
    if exercise_type:
        query = query.filter(SpeechAnalysis.exercise_type == exercise_type)
    
    analyses = query.offset(offset).limit(limit).all()
    
    return [SpeechAnalysisResponse.from_orm(analysis) for analysis in analyses]

@router.get("/statistics", response_model=dict)
async def get_speech_statistics(
    time_range: str = "30d",
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Get user's speech analysis statistics"""
    user_id = speech_service.verify_token(credentials.credentials)
    stats = await speech_service.get_user_statistics(user_id, time_range, db)
    return stats

@router.post("/compare")
async def compare_pronunciation(
    audio_file1: UploadFile = File(...),
    audio_file2: UploadFile = File(...),
    reference_text: Optional[str] = Form(None),
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Compare two audio files for pronunciation improvement"""
    user_id = speech_service.verify_token(credentials.credentials)
    
    # Save both audio files temporarily
    file_id1 = str(uuid.uuid4())
    file_id2 = str(uuid.uuid4())
    audio_path1 = f"/tmp/{file_id1}_{audio_file1.filename}"
    audio_path2 = f"/tmp/{file_id2}_{audio_file2.filename}"
    
    try:
        # Save first file
        with open(audio_path1, "wb") as buffer:
            content1 = await audio_file1.read()
            buffer.write(content1)
        
        # Save second file
        with open(audio_path2, "wb") as buffer:
            content2 = await audio_file2.read()
            buffer.write(content2)
        
        # Compare pronunciations
        comparison = await pronunciation_service.compare_pronunciations(
            audio_path1, audio_path2, reference_text, user_id, db
        )
        
        return comparison
    finally:
        # Clean up temporary files
        for path in [audio_path1, audio_path2]:
            if os.path.exists(path):
                os.remove(path)