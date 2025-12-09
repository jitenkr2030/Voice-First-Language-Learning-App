"""
Speech Service - Speech-to-Text and Pronunciation Analysis
Handles Whisper integration and pronunciation scoring
"""

import asyncio
import torch
import whisper
import librosa
import soundfile as sf
import numpy as np
from typing import Dict, List, Any, Optional, Tuple
import logging
from pathlib import Path
import json
import re
from datetime import datetime

from core.config import settings
from utils.logger import setup_logger
from utils.audio_processor import AudioProcessor

logger = setup_logger(__name__)


class SpeechService:
    """Speech processing service with Whisper and pronunciation analysis"""
    
    def __init__(self):
        self.whisper_model = None
        self.audio_processor = AudioProcessor()
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.supported_languages = ["en", "hi", "ta", "te", "bn"]  # English, Hindi, Tamil, Telugu, Bengali
        
    async def initialize_model(self):
        """Initialize Whisper model"""
        try:
            logger.info(f"Initializing Whisper model: {settings.WHISPER_MODEL_SIZE}")
            
            self.whisper_model = whisper.load_model(
                settings.WHISPER_MODEL_SIZE,
                device=self.device.type
            )
            
            logger.info("Whisper model loaded successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize Whisper model: {str(e)}")
            raise
    
    async def transcribe_audio(self, audio_path: str, language: str = "en") -> Dict[str, Any]:
        """
        Transcribe audio file to text using Whisper
        
        Args:
            audio_path: Path to audio file
            language: Target language code
            
        Returns:
            Dictionary with transcription results
        """
        try:
            if not self.whisper_model:
                await self.initialize_model()
            
            # Load and preprocess audio
            audio_data = await self._load_audio(audio_path)
            
            # Transcribe with Whisper
            result = self.whisper_model.transcribe(
                audio_data,
                language=language,
                task="transcribe",
                verbose=True
            )
            
            # Process result
            transcription_result = {
                "text": result["text"].strip(),
                "language": result.get("language", language),
                "confidence": self._calculate_confidence(result),
                "segments": self._process_segments(result.get("segments", [])),
                "timestamp": datetime.now().isoformat(),
                "audio_duration": len(audio_data) / self.whisper_model.dims.n_mels
            }
            
            logger.info(f"Transcription completed: {len(transcription_result['text'])} characters")
            return transcription_result
            
        except Exception as e:
            logger.error(f"Error transcribing audio: {str(e)}")
            raise
    
    async def transcribe_realtime(self, audio_chunk: bytes) -> str:
        """
        Transcribe real-time audio chunk
        
        Args:
            audio_chunk: Raw audio bytes
            
        Returns:
            Transcribed text
        """
        try:
            if not self.whisper_model:
                await self.initialize_model()
            
            # Convert bytes to numpy array
            audio_array = self._bytes_to_audio(audio_chunk)
            
            # Transcribe chunk
            result = self.whisper_model.transcribe(
                audio_array,
                language="en",
                task="transcribe",
                verbose=False
            )
            
            return result["text"].strip()
            
        except Exception as e:
            logger.error(f"Error in real-time transcription: {str(e)}")
            return ""
    
    async def analyze_speech(
        self, 
        audio_path: str, 
        transcription: str, 
        context: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Comprehensive speech analysis
        
        Args:
            audio_path: Path to audio file
            transcription: Transcribed text
            context: Optional context information
            
        Returns:
            Comprehensive analysis results
        """
        try:
            # Load audio for analysis
            audio_data, sample_rate = librosa.load(audio_path, sr=None)
            
            # Perform various analyses
            pronunciation_score = await self._analyze_pronunciation(audio_data, transcription)
            fluency_score = await self._analyze_fluency(audio_data, transcription)
            prosody_score = await self._analyze_prosody(audio_data, transcription)
            grammar_score = await self._analyze_grammar(transcription)
            naturalness_score = await self._analyze_naturalness(audio_data, transcription)
            
            # Calculate overall score
            weights = settings.PRONUNCIATION_WEIGHTS
            overall_score = (
                pronunciation_score * weights["accuracy"] +
                fluency_score * weights["fluency"] +
                prosody_score * weights["prosody"] +
                naturalness_score * weights["naturalness"]
            )
            
            # Extract specific issues
            issues = await self._extract_speech_issues(audio_data, transcription)
            
            analysis_result = {
                "overall_score": round(overall_score, 2),
                "pronunciation_score": round(pronunciation_score, 2),
                "fluency_score": round(fluency_score, 2),
                "prosody_score": round(prosody_score, 2),
                "grammar_score": round(grammar_score, 2),
                "naturalness_score": round(naturalness_score, 2),
                "issues": issues,
                "recommendations": self._generate_recommendations(issues, overall_score),
                "context": context,
                "timestamp": datetime.now().isoformat()
            }
            
            logger.info(f"Speech analysis completed. Overall score: {overall_score}")
            return analysis_result
            
        except Exception as e:
            logger.error(f"Error analyzing speech: {str(e)}")
            raise
    
    async def _analyze_pronunciation(self, audio_data: np.ndarray, transcription: str) -> float:
        """Analyze pronunciation accuracy"""
        try:
            # Extract features
            mfcc_features = librosa.feature.mfcc(y=audio_data, n_mfcc=13)
            spectral_features = librosa.feature.spectral_centroid(y=audio_data)
            
            # Calculate pronunciation metrics
            spectral_centroid_mean = np.mean(spectral_features)
            mfcc_variance = np.var(mfcc_features)
            
            # Simple pronunciation scoring (placeholder for more sophisticated analysis)
            base_score = 75.0
            
            # Adjust based on audio quality indicators
            if spectral_centroid_mean > 2000:  # Higher frequency indicates clearer pronunciation
                base_score += 10
            if mfcc_variance > 100:  # More variation indicates better articulation
                base_score += 5
            
            # Adjust based on text length and complexity
            words = len(transcription.split())
            if words > 20:  # Longer text shows sustained pronunciation
                base_score += 5
            
            return min(base_score, 100.0)
            
        except Exception as e:
            logger.error(f"Error in pronunciation analysis: {str(e)}")
            return 50.0
    
    async def _analyze_fluency(self, audio_data: np.ndarray, transcription: str) -> float:
        """Analyze speech fluency"""
        try:
            # Calculate speaking rate
            duration = len(audio_data) / 22050  # Assuming 22kHz sample rate
            words = len(transcription.split())
            words_per_minute = (words / duration) * 60
            
            # Ideal speaking rate for language learners
            ideal_wpm = 120  # words per minute
            
            # Calculate fluency score
            if words_per_minute == 0:
                return 0.0
            
            # Score based on how close to ideal rate
            deviation = abs(words_per_minute - ideal_wpm) / ideal_wpm
            fluency_score = max(0, 100 - (deviation * 100))
            
            # Pause analysis
            energy = librosa.feature.rms(y=audio_data)[0]
            pause_threshold = np.percentile(energy, 10)
            pauses = np.sum(energy < pause_threshold)
            
            # Adjust for appropriate pausing
            if 5 <= pauses <= 15:  # Good number of pauses
                fluency_score += 10
            
            return min(fluency_score, 100.0)
            
        except Exception as e:
            logger.error(f"Error in fluency analysis: {str(e)}")
            return 50.0
    
    async def _analyze_prosody(self, audio_data: np.ndarray, transcription: str) -> float:
        """Analyze prosody (rhythm, stress, intonation)"""
        try:
            # Extract prosodic features
            pitch = librosa.piptrack(y=audio_data)
            pitch_values = []
            
            # Extract pitch values
            for t in range(pitch[1].shape[1]):
                index = pitch[1][:, t].argmax()
                pitch_values.append(pitch[0][index, t])
            
            pitch_values = [p for p in pitch_values if p > 0]
            
            if len(pitch_values) == 0:
                return 50.0
            
            # Calculate prosodic metrics
            pitch_range = max(pitch_values) - min(pitch_values)
            pitch_variance = np.var(pitch_values)
            
            # Score based on pitch variation (indicates intonation)
            if pitch_range > 200:  # Good pitch range
                base_score = 70.0
            else:
                base_score = 50.0
            
            # Adjust for appropriate variance
            if pitch_variance > 10000:  # Good pitch variation
                base_score += 20
            
            return min(base_score, 100.0)
            
        except Exception as e:
            logger.error(f"Error in prosody analysis: {str(e)}")
            return 50.0
    
    async def _analyze_grammar(self, transcription: str) -> float:
        """Analyze grammar in transcription"""
        try:
            # Simple grammar scoring (placeholder for more sophisticated NLP)
            base_score = 60.0
            
            # Check for common grammar indicators
            sentences = re.split(r'[.!?]+', transcription)
            sentences = [s.strip() for s in sentences if s.strip()]
            
            if len(sentences) == 0:
                return 0.0
            
            # Score based on sentence structure
            for sentence in sentences:
                words = sentence.split()
                if len(words) > 3:  # Minimum meaningful sentence length
                    base_score += 2
            
            # Check for proper capitalization
            if transcription[0].isupper() if transcription else False:
                base_score += 5
            
            # Check for ending punctuation
            if transcription.endswith(('.', '!', '?')):
                base_score += 5
            
            return min(base_score, 100.0)
            
        except Exception as e:
            logger.error(f"Error in grammar analysis: {str(e)}")
            return 50.0
    
    async def _analyze_naturalness(self, audio_data: np.ndarray, transcription: str) -> float:
        """Analyze speech naturalness"""
        try:
            # Calculate naturalness indicators
            energy = librosa.feature.rms(y=audio_data)[0]
            spectral_centroid = librosa.feature.spectral_centroid(y=audio_data)[0]
            
            # Natural speech has varied energy and spectral content
            energy_variance = np.var(energy)
            spectral_variance = np.var(spectral_centroid)
            
            base_score = 60.0
            
            # Adjust based on energy variation
            if energy_variance > 0.01:
                base_score += 15
            
            # Adjust based on spectral variation
            if spectral_variance > 1000000:
                base_score += 15
            
            # Check speech duration vs content
            duration = len(audio_data) / 22050
            words = len(transcription.split())
            words_per_second = words / duration if duration > 0 else 0
            
            if 1.5 <= words_per_second <= 3.0:  # Natural speaking pace
                base_score += 10
            
            return min(base_score, 100.0)
            
        except Exception as e:
            logger.error(f"Error in naturalness analysis: {str(e)}")
            return 50.0
    
    async def _extract_speech_issues(self, audio_data: np.ndarray, transcription: str) -> List[Dict]:
        """Extract specific speech issues for feedback"""
        issues = []
        
        try:
            # Volume issues
            energy = librosa.feature.rms(y=audio_data)[0]
            avg_energy = np.mean(energy)
            
            if avg_energy < 0.01:
                issues.append({
                    "type": "volume",
                    "severity": "high",
                    "description": "Speech volume is too low. Try speaking louder.",
                    "recommendation": "Project your voice more clearly."
                })
            elif avg_energy > 0.1:
                issues.append({
                    "type": "volume", 
                    "severity": "medium",
                    "description": "Speech volume is too high. Try speaking more softly.",
                    "recommendation": "Reduce volume for clearer articulation."
                })
            
            # Speed issues
            duration = len(audio_data) / 22050
            words = len(transcription.split())
            words_per_minute = (words / duration) * 60
            
            if words_per_minute < 80:
                issues.append({
                    "type": "speed",
                    "severity": "medium",
                    "description": "Speech is too slow. Try speaking faster.",
                    "recommendation": "Practice speaking at a more natural pace."
                })
            elif words_per_minute > 180:
                issues.append({
                    "type": "speed",
                    "severity": "medium", 
                    "description": "Speech is too fast. Try slowing down.",
                    "recommendation": "Take your time to articulate each word clearly."
                })
            
            # Pause analysis
            pause_threshold = np.percentile(energy, 10)
            long_pauses = energy < (pause_threshold * 0.5)
            
            if np.sum(long_pauses) > len(energy) * 0.3:
                issues.append({
                    "type": "pauses",
                    "severity": "low",
                    "description": "Too many long pauses detected.",
                    "recommendation": "Try to maintain more consistent flow in your speech."
                })
            
        except Exception as e:
            logger.error(f"Error extracting speech issues: {str(e)}")
        
        return issues
    
    def _generate_recommendations(self, issues: List[Dict], overall_score: float) -> List[str]:
        """Generate personalized recommendations"""
        recommendations = []
        
        if overall_score < 60:
            recommendations.append("Focus on basic pronunciation practice with simple words and phrases.")
        elif overall_score < 80:
            recommendations.append("Work on fluency by practicing longer sentences and conversations.")
        else:
            recommendations.append("Excellent progress! Focus on advanced conversation skills and natural expression.")
        
        # Add specific recommendations based on issues
        issue_types = [issue["type"] for issue in issues]
        
        if "volume" in issue_types:
            recommendations.append("Practice projection exercises to improve voice clarity.")
        
        if "speed" in issue_types:
            recommendations.append("Use a metronome or speaking pace guide to maintain consistent speed.")
        
        if "pauses" in issue_types:
            recommendations.append("Practice reading aloud to reduce unnecessary pauses.")
        
        # Always include general recommendations
        recommendations.extend([
            "Record yourself regularly to track improvement.",
            "Practice with native speaker audio for reference.",
            "Use tongue twisters to improve articulation."
        ])
        
        return recommendations
    
    def _calculate_confidence(self, whisper_result: Dict) -> float:
        """Calculate confidence score from Whisper result"""
        # Placeholder - Whisper doesn't provide confidence scores directly
        # In a real implementation, you'd use Whisper's log probability features
        return 0.85
    
    def _process_segments(self, segments: List[Dict]) -> List[Dict]:
        """Process Whisper segments for better formatting"""
        processed_segments = []
        for segment in segments:
            processed_segments.append({
                "start": segment.get("start", 0),
                "end": segment.get("end", 0),
                "text": segment.get("text", "").strip(),
                "confidence": segment.get("avg_logprob", -1)
            })
        return processed_segments
    
    async def _load_audio(self, audio_path: str) -> np.ndarray:
        """Load audio file"""
        try:
            audio_data, sample_rate = librosa.load(audio_path, sr=16000)
            return audio_data
        except Exception as e:
            logger.error(f"Error loading audio: {str(e)}")
            raise
    
    def _bytes_to_audio(self, audio_bytes: bytes) -> np.ndarray:
        """Convert audio bytes to numpy array"""
        # Placeholder implementation
        # In reality, this would decode the audio format (PCM, MP3, etc.)
        return np.random.normal(0, 0.1, 1024).astype(np.float32)
    
    async def batch_transcribe(self, audio_paths: List[str]) -> List[Dict[str, Any]]:
        """Transcribe multiple audio files"""
        tasks = []
        for path in audio_paths:
            task = self.transcribe_audio(path)
            tasks.append(task)
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        transcriptions = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                logger.error(f"Failed to transcribe {audio_paths[i]}: {result}")
                transcriptions.append({"success": False, "error": str(result)})
            else:
                transcriptions.append({"success": True, "result": result})
        
        return transcriptions


# Initialize service instance
speech_service = SpeechService()
