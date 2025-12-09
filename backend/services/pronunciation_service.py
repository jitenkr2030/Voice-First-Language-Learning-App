"""
Pronunciation service
"""
from datetime import datetime
from typing import Dict, List, Any, Optional
from sqlalchemy.orm import Session
import difflib

from ..core.config import settings
from ..models.database import User, SpeechAnalysis
from ..services.speech_service import SpeechService

class PronunciationService:
    """Service for pronunciation analysis"""
    
    def __init__(self):
        self.speech_service = SpeechService()
    
    async def analyze_pronunciation(
        self, 
        audio_path: str, 
        reference_text: str, 
        user_id: str, 
        db: Session
    ) -> Dict[str, Any]:
        """Analyze pronunciation accuracy"""
        # Transcribe audio
        transcription_result = await self.speech_service.transcribe_audio(audio_path)
        transcribed_text = transcription_result["text"]
        
        # Compare with reference text
        similarity_score = self.calculate_text_similarity(reference_text, transcribed_text)
        
        # Analyze pronunciation at word level
        word_analysis = self.analyze_word_pronunciation(reference_text, transcribed_text)
        
        # Calculate pronunciation score
        pronunciation_score = self.calculate_pronunciation_score(
            similarity_score, word_analysis
        )
        
        # Generate feedback
        feedback = self.generate_pronunciation_feedback(
            word_analysis, pronunciation_score
        )
        
        # Save analysis to database
        analysis = SpeechAnalysis(
            id=f"analysis_{datetime.utcnow().timestamp()}",
            user_id=user_id,
            exercise_type="pronunciation",
            reference_text=reference_text,
            transcribed_text=transcribed_text,
            pronunciation_score=pronunciation_score["overall"],
            fluency_score=transcription_result.get("confidence", 0.0),
            feedback=feedback,
            created_at=datetime.utcnow()
        )
        
        db.add(analysis)
        db.commit()
        
        return {
            "transcribed_text": transcribed_text,
            "pronunciation_score": pronunciation_score,
            "word_analysis": word_analysis,
            "feedback": feedback,
            "recommendations": self.get_pronunciation_recommendations(word_analysis)
        }
    
    def calculate_text_similarity(self, reference: str, actual: str) -> float:
        """Calculate similarity between reference and actual text"""
        reference_words = reference.lower().split()
        actual_words = actual.lower().split()
        
        # Use sequence matcher to calculate similarity
        similarity = difflib.SequenceMatcher(None, reference_words, actual_words).ratio()
        return similarity
    
    def analyze_word_pronunciation(self, reference: str, actual: str) -> List[Dict[str, Any]]:
        """Analyze pronunciation at word level"""
        reference_words = reference.lower().split()
        actual_words = actual.lower().split()
        
        word_analysis = []
        
        for i, ref_word in enumerate(reference_words):
            actual_word = actual_words[i] if i < len(actual_words) else ""
            
            if ref_word == actual_word:
                status = "correct"
                confidence = 1.0
            elif actual_word in reference_words:
                status = "misplaced"
                confidence = 0.7
            else:
                status = "incorrect"
                confidence = 0.2
            
            word_analysis.append({
                "reference_word": ref_word,
                "actual_word": actual_word,
                "status": status,
                "confidence": confidence,
                "phonetic_similarity": self.calculate_phonetic_similarity(ref_word, actual_word)
            })
        
        return word_analysis
    
    def calculate_phonetic_similarity(self, word1: str, word2: str) -> float:
        """Calculate phonetic similarity between words (simplified)"""
        # In production, use phonetic algorithms like Soundex or Metaphone
        if not word1 or not word2:
            return 0.0
        
        # Simple character-based similarity as placeholder
        common_chars = set(word1) & set(word2)
        total_chars = set(word1) | set(word2)
        return len(common_chars) / len(total_chars) if total_chars else 0.0
    
    def calculate_pronunciation_score(
        self, 
        similarity_score: float, 
        word_analysis: List[Dict[str, Any]]
    ) -> Dict[str, float]:
        """Calculate overall pronunciation score"""
        # Weight different factors
        text_similarity_weight = 0.4
        word_accuracy_weight = 0.4
        phonetic_similarity_weight = 0.2
        
        # Calculate word accuracy
        correct_words = sum(1 for word in word_analysis if word["status"] == "correct")
        word_accuracy = correct_words / len(word_analysis) if word_analysis else 0
        
        # Calculate average phonetic similarity
        phonetic_scores = [word["phonetic_similarity"] for word in word_analysis]
        avg_phonetic_similarity = sum(phonetic_scores) / len(phonetic_scores) if phonetic_scores else 0
        
        # Calculate overall score
        overall_score = (
            similarity_score * text_similarity_weight +
            word_accuracy * word_accuracy_weight +
            avg_phonetic_similarity * phonetic_similarity_weight
        )
        
        return {
            "overall": round(overall_score * 100, 2),
            "text_similarity": round(similarity_score * 100, 2),
            "word_accuracy": round(word_accuracy * 100, 2),
            "phonetic_similarity": round(avg_phonetic_similarity * 100, 2)
        }
    
    def generate_pronunciation_feedback(
        self, 
        word_analysis: List[Dict[str, Any]], 
        score: Dict[str, float]
    ) -> Dict[str, Any]:
        """Generate pronunciation feedback"""
        feedback = {
            "overall_feedback": "",
            "specific_issues": [],
            "strengths": [],
            "areas_for_improvement": []
        }
        
        # Overall feedback based on score
        if score["overall"] >= 80:
            feedback["overall_feedback"] = "Excellent pronunciation! Your speech is very clear and accurate."
        elif score["overall"] >= 60:
            feedback["overall_feedback"] = "Good pronunciation with room for improvement."
        else:
            feedback["overall_feedback"] = "Keep practicing! Focus on the areas mentioned below."
        
        # Identify specific issues
        for word in word_analysis:
            if word["status"] == "incorrect":
                feedback["specific_issues"].append({
                    "word": word["reference_word"],
                    "issue": "Incorrect pronunciation",
                    "suggestion": f"Try pronouncing '{word['reference_word']}' more carefully"
                })
            elif word["status"] == "misplaced":
                feedback["specific_issues"].append({
                    "word": word["reference_word"],
                    "issue": "Word placed in wrong position",
                    "suggestion": f"Focus on the correct word order for '{word['reference_word']}'"
                })
        
        # Identify strengths
        correct_words = [word["reference_word"] for word in word_analysis if word["status"] == "correct"]
        if correct_words:
            feedback["strengths"].append(f"You pronounced these words correctly: {', '.join(correct_words[:3])}")
        
        # Areas for improvement
        if score["text_similarity"] < 70:
            feedback["areas_for_improvement"].append("Work on speaking the exact words from the text")
        if score["word_accuracy"] < 70:
            feedback["areas_for_improvement"].append("Focus on pronouncing individual words clearly")
        if score["phonetic_similarity"] < 60:
            feedback["areas_for_improvement"].append("Practice the sounds and pronunciation of English phonemes")
        
        return feedback
    
    def get_pronunciation_recommendations(self, word_analysis: List[Dict[str, Any]]) -> List[str]:
        """Get pronunciation recommendations"""
        recommendations = []
        
        # Count incorrect words
        incorrect_words = [word for word in word_analysis if word["status"] == "incorrect"]
        
        if len(incorrect_words) > 3:
            recommendations.append("Practice speaking slower to improve clarity")
        
        if any(word["confidence"] < 0.5 for word in word_analysis):
            recommendations.append("Focus on one word at a time for better pronunciation")
        
        recommendations.extend([
            "Use a mirror to watch your mouth movements",
            "Record yourself and compare with native speakers",
            "Practice difficult words multiple times"
        ])
        
        return recommendations
    
    async def compare_pronunciations(
        self, 
        audio_path1: str, 
        audio_path2: str, 
        reference_text: Optional[str], 
        user_id: str, 
        db: Session
    ) -> Dict[str, Any]:
        """Compare two pronunciations for improvement tracking"""
        # Analyze both audio files
        analysis1 = await self.analyze_pronunciation(audio_path1, reference_text or "", user_id, db)
        analysis2 = await self.analyze_pronunciation(audio_path2, reference_text or "", user_id, db)
        
        # Compare scores
        score_improvement = analysis2["pronunciation_score"]["overall"] - analysis1["pronunciation_score"]["overall"]
        
        # Identify improvement areas
        improvements = []
        if score_improvement > 5:
            improvements.append("Overall pronunciation has improved!")
        
        # Compare word-level analysis
        word_improvements = []
        if len(analysis1["word_analysis"]) == len(analysis2["word_analysis"]):
            for i, (word1, word2) in enumerate(zip(analysis1["word_analysis"], analysis2["word_analysis"])):
                if word1["status"] != word2["status"]:
                    if word2["status"] == "correct" and word1["status"] != "correct":
                        word_improvements.append(f"'{word1['reference_word']}' pronunciation improved!")
        
        return {
            "first_analysis": analysis1,
            "second_analysis": analysis2,
            "score_improvement": round(score_improvement, 2),
            "improvements": improvements,
            "word_improvements": word_improvements,
            "recommendation": "Keep practicing the areas that still need work!"
        }