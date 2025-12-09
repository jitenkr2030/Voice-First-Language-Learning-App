"""
LLM Service - Large Language Model Integration
Handles conversation generation, feedback, and lesson creation
"""

import asyncio
import openai
import json
from typing import Dict, List, Any, Optional
import logging
from datetime import datetime
import random

from core.config import settings
from utils.logger import setup_logger

logger = setup_logger(__name__)


class LLMService:
    """LLM service for conversation generation and feedback"""
    
    def __init__(self):
        self.client = None
        self.model = "gpt-4" if settings.OPENAI_API_KEY else "mock-llm"
        self.roleplay_scenarios = self._load_roleplay_scenarios()
        self.conversation_templates = self._load_conversation_templates()
        
    def _initialize_client(self):
        """Initialize OpenAI client"""
        if not self.client and settings.OPENAI_API_KEY:
            self.client = openai.OpenAI(
                api_key=settings.OPENAI_API_KEY,
                organization=settings.OPENAI_ORG_ID
            )
    
    def _load_roleplay_scenarios(self) -> Dict[str, Dict]:
        """Load roleplay scenario templates"""
        return {
            "job_interview": {
                "name": "Job Interview",
                "description": "Practice for professional job interviews",
                "characters": [
                    {
                        "id": "interviewer",
                        "name": "HR Interviewer",
                        "role": "professional",
                        "voice_id": "interviewer",
                        "personality": "professional, probing, friendly"
                    },
                    {
                        "id": "panelist", 
                        "name": "Technical Panelist",
                        "role": "technical",
                        "voice_id": "interviewer",
                        "personality": "analytical, detailed, challenging"
                    }
                ],
                "context": "You are conducting a job interview for a software developer position. The candidate is a recent graduate looking to join your tech team.",
                "evaluation_criteria": [
                    "communication_clarity",
                    "technical_knowledge",
                    "problem_solving_approach",
                    "professionalism",
                    "confidence_level"
                ]
            },
            "visa_interview": {
                "name": "Visa Interview",
                "description": "Practice for visa application interviews",
                "characters": [
                    {
                        "id": "consular_officer",
                        "name": "Consular Officer",
                        "role": "official",
                        "voice_id": "interviewer",
                        "personality": "formal, thorough, skeptical"
                    }
                ],
                "context": "You are a consular officer interviewing someone for a student visa. Ask about their study plans, ties to home country, and financial situation.",
                "evaluation_criteria": [
                    "clarity_of_purpose",
                    "financial_readiness",
                    "ties_to_home_country",
                    "english_proficiency",
                    "confidence_under_pressure"
                ]
            },
            "customer_support": {
                "name": "Customer Support",
                "description": "Practice handling customer complaints and support",
                "characters": [
                    {
                        "id": "customer",
                        "name": "Frustrated Customer",
                        "role": "customer",
                        "voice_id": "customer_service",
                        "personality": "upset, demanding, seeking_solution"
                    }
                ],
                "context": "You are a customer service representative. A customer is calling about a product issue and is frustrated with the service.",
                "evaluation_criteria": [
                    "empathy_demonstration",
                    "problem_resolution_skills",
                    "patience_under_pressure",
                    "professional_tone",
                    "solution_provision"
                ]
            },
            "hospital_conversation": {
                "name": "Hospital Conversation",
                "description": "Practice medical communication scenarios",
                "characters": [
                    {
                        "id": "doctor",
                        "name": "Doctor",
                        "role": "medical",
                        "voice_id": "doctor",
                        "personality": "caring, professional, informative"
                    },
                    {
                        "id": "nurse",
                        "name": "Nurse",
                        "role": "medical",
                        "voice_id": "doctor",
                        "personality": "helpful, attentive, supportive"
                    }
                ],
                "context": "You are visiting a hospital for a routine checkup. Interact with the medical staff about your symptoms and concerns.",
                "evaluation_criteria": [
                    "clear_symptom_description",
                    "medical_terminology_usage",
                    "questions_asking",
                    "understanding_instructions",
                    "overall_communication"
                ]
            },
            "restaurant_order": {
                "name": "Restaurant Ordering",
                "description": "Practice ordering food and dining etiquette",
                "characters": [
                    {
                        "id": "waiter",
                        "name": "Waiter",
                        "role": "service",
                        "voice_id": "waiter",
                        "personality": "friendly, helpful, attentive"
                    }
                ],
                "context": "You are at a restaurant and need to order food. Interact with the waiter about menu items, dietary restrictions, and service.",
                "evaluation_criteria": [
                    "menu_understanding",
                    "order_clarity",
                    "polite_interaction",
                    "special_requests",
                    "payment_discussion"
                ]
            }
        }
    
    def _load_conversation_templates(self) -> Dict[str, List[str]]:
        """Load conversation response templates"""
        return {
            "encouragement": [
                "That's a great point! Can you elaborate on that?",
                "Excellent! I'm impressed with your communication skills.",
                "Well said! How did you come to that conclusion?",
                "That's an interesting perspective. Tell me more.",
                "Great answer! What would you do differently in this situation?"
            ],
            "follow_up": [
                "That's helpful to know. Can you give me an example?",
                "Interesting. How do you think this applies to other situations?",
                "I see. What challenges might arise from this approach?",
                "That makes sense. What would you recommend as the next step?",
                "Good point. How long do you think this would take to implement?"
            ],
            "clarification": [
                "Could you clarify what you mean by that?",
                "I want to make sure I understand correctly. Are you saying...?",
                "That's a bit unclear to me. Could you rephrase that?",
                "I'm not sure I follow. Could you provide more details?",
                "Could you break that down into simpler terms?"
            ],
            "challenge": [
                "That's one way to look at it. What about the opposite perspective?",
                "I understand your position, but have you considered...?",
                "That's an interesting take. What evidence supports this view?",
                "How would you respond if someone disagreed with you?",
                "What are the potential drawbacks of this approach?"
            ]
        }
    
    async def generate_roleplay(
        self, 
        scenario: str, 
        difficulty: str = "intermediate"
    ) -> Dict[str, Any]:
        """
        Generate roleplay scenario with characters and initial dialogue
        
        Args:
            scenario: Scenario type (job_interview, visa_interview, etc.)
            difficulty: Difficulty level (beginner, intermediate, advanced)
            
        Returns:
            Complete roleplay scenario data
        """
        try:
            if scenario not in self.roleplay_scenarios:
                scenario = "job_interview"  # Default fallback
            
            scenario_data = self.roleplay_scenarios[scenario]
            
            # Generate initial dialogue
            initial_dialogue = await self._generate_initial_dialogue(
                scenario_data, 
                difficulty
            )
            
            # Create character profiles
            characters = scenario_data["characters"]
            
            # Generate AI dialogue for characters
            ai_dialogues = {}
            for character in characters:
                ai_dialogues[character["id"]] = await self._generate_character_dialogue(
                    character, 
                    initial_dialogue, 
                    difficulty
                )
            
            roleplay_data = {
                "scenario": scenario,
                "title": scenario_data["name"],
                "description": scenario_data["description"],
                "context": scenario_data["context"],
                "difficulty": difficulty,
                "characters": characters,
                "initial_dialogue": initial_dialogue,
                "ai_dialogues": ai_dialogues,
                "evaluation_criteria": scenario_data["evaluation_criteria"],
                "estimated_duration": self._estimate_duration(scenario),
                "learning_objectives": self._get_learning_objectives(scenario),
                "created_at": datetime.now().isoformat()
            }
            
            logger.info(f"Generated roleplay scenario: {scenario}")
            return roleplay_data
            
        except Exception as e:
            logger.error(f"Error generating roleplay: {str(e)}")
            raise
    
    async def generate_realtime_response(
        self, 
        user_input: str, 
        conversation_history: List[Dict],
        character_profile: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Generate AI response in real-time conversation
        
        Args:
            user_input: Latest user input
            conversation_history: Previous conversation turns
            character_profile: AI character definition
            
        Returns:
            Response data with text and metadata
        """
        try:
            # Format conversation context
            context = self._format_conversation_context(conversation_history)
            
            # Generate response using LLM
            response_text = await self._generate_llm_response(
                context=context,
                user_input=user_input,
                character=character_profile,
                response_type="realtime"
            )
            
            # Analyze response for feedback
            response_analysis = await self._analyze_response_quality(
                user_input, 
                response_text, 
                character_profile
            )
            
            return {
                "text": response_text,
                "character_id": character_profile.get("id"),
                "analysis": response_analysis,
                "timestamp": datetime.now().isoformat(),
                "type": "realtime_response"
            }
            
        except Exception as e:
            logger.error(f"Error generating realtime response: {str(e)}")
            # Fallback response
            return {
                "text": "That's interesting. Can you tell me more about that?",
                "character_id": character_profile.get("id"),
                "analysis": {"confidence": 0.5, "engagement": "medium"},
                "timestamp": datetime.now().isoformat(),
                "type": "fallback_response"
            }
    
    async def generate_speech_feedback(self, analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate comprehensive speech feedback based on analysis
        
        Args:
            analysis_data: Speech analysis results
            
        Returns:
            Structured feedback with suggestions
        """
        try:
            overall_score = analysis_data.get("overall_score", 0)
            issues = analysis_data.get("issues", [])
            
            # Generate personalized feedback
            feedback = {
                "overall_assessment": self._generate_overall_assessment(overall_score),
                "strengths": self._identify_strengths(analysis_data),
                "areas_for_improvement": self._identify_improvement_areas(issues),
                "specific_suggestions": self._generate_specific_suggestions(issues),
                "practice_recommendations": self._generate_practice_recommendations(overall_score, issues),
                "next_steps": self._generate_next_steps(overall_score),
                "encouragement": self._generate_encouragement(overall_score),
                "timestamp": datetime.now().isoformat()
            }
            
            return feedback
            
        except Exception as e:
            logger.error(f"Error generating speech feedback: {str(e)}")
            return {
                "overall_assessment": "Good effort! Keep practicing to improve.",
                "strengths": ["Clear pronunciation"],
                "areas_for_improvement": ["Practice more complex sentences"],
                "specific_suggestions": ["Focus on fluency exercises"],
                "practice_recommendations": ["Daily speaking practice"],
                "next_steps": ["Continue with intermediate level exercises"],
                "encouragement": "You're making great progress!"
            }
    
    async def generate_lesson(
        self, 
        topic: str, 
        level: str = "intermediate", 
        duration: int = 30
    ) -> Dict[str, Any]:
        """
        Generate dynamic lesson content
        
        Args:
            topic: Lesson topic (e.g., "bank job English", "restaurant conversation")
            level: CEFR level (A1, A2, B1, B2, C1, C2)
            duration: Lesson duration in minutes
            
        Returns:
            Complete lesson structure with content
        """
        try:
            # Generate lesson structure
            lesson_structure = await self._generate_lesson_structure(topic, level, duration)
            
            # Create content for each section
            sections = []
            for section in lesson_structure["sections"]:
                content = await self._generate_section_content(
                    section, 
                    topic, 
                    level
                )
                sections.append(content)
            
            lesson_data = {
                "id": f"lesson_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                "title": f"{topic.title()} - {level} Level",
                "topic": topic,
                "level": level,
                "duration": duration,
                "objectives": lesson_structure["objectives"],
                "sections": sections,
                "assessments": await self._generate_assessments(topic, level),
                "resources": await self._generate_resources(topic, level),
                "created_at": datetime.now().isoformat()
            }
            
            logger.info(f"Generated lesson: {topic} ({level})")
            return lesson_data
            
        except Exception as e:
            logger.error(f"Error generating lesson: {str(e)}")
            raise
    
    async def _generate_initial_dialogue(
        self, 
        scenario_data: Dict, 
        difficulty: str
    ) -> List[Dict[str, str]]:
        """Generate initial dialogue for roleplay"""
        try:
            if not self.client:
                # Mock implementation
                return [
                    {
                        "speaker": "interviewer",
                        "text": "Good morning! Thank you for coming in today. Please have a seat and make yourself comfortable.",
                        "type": "greeting"
                    },
                    {
                        "speaker": "student",
                        "text": "",
                        "type": "response_needed",
                        "prompt": "Respond to the greeting and introduce yourself."
                    }
                ]
            
            # Real implementation would use OpenAI
            prompt = f"""
            Generate the opening dialogue for a {scenario_data['name']} scenario at {difficulty} level.
            Context: {scenario_data['context']}
            
            Format: JSON array with speaker, text, and type for each turn.
            Include one turn for the AI character and one response prompt for the student.
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=500,
                temperature=0.7
            )
            
            # Parse response (placeholder)
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            logger.error(f"Error generating initial dialogue: {str(e)}")
            return [
                {
                    "speaker": "ai_character",
                    "text": "Hello! How are you today?",
                    "type": "greeting"
                }
            ]
    
    async def _generate_character_dialogue(
        self, 
        character: Dict, 
        initial_dialogue: List[Dict], 
        difficulty: str
    ) -> List[str]:
        """Generate dialogue variations for AI character"""
        # Mock implementation
        personality = character.get("personality", "friendly")
        responses = []
        
        if "professional" in personality:
            responses = [
                "That's a good point. Can you elaborate on that?",
                "I understand. How do you think this applies in practice?",
                "Excellent! What experience do you have with this?"
            ]
        elif "friendly" in personality:
            responses = [
                "That's wonderful! Tell me more about that.",
                "I appreciate you sharing that with me.",
                "That sounds great! How did that make you feel?"
            ]
        else:
            responses = [
                "Interesting. What do you think about this?",
                "Can you explain that in more detail?",
                "That's good to know. What's your opinion on this?"
            ]
        
        return responses
    
    def _estimate_duration(self, scenario: str) -> int:
        """Estimate scenario duration in minutes"""
        durations = {
            "job_interview": 15,
            "visa_interview": 10,
            "customer_support": 12,
            "hospital_conversation": 8,
            "restaurant_order": 5
        }
        return durations.get(scenario, 10)
    
    def _get_learning_objectives(self, scenario: str) -> List[str]:
        """Get learning objectives for scenario"""
        objectives = {
            "job_interview": [
                "Practice professional communication",
                "Learn interview etiquette",
                "Develop confidence in formal settings",
                "Improve technical discussion skills"
            ],
            "visa_interview": [
                "Practice formal English usage",
                "Learn to explain personal circumstances clearly",
                "Develop persuasive communication skills",
                "Practice answering challenging questions calmly"
            ],
            "customer_support": [
                "Practice empathetic communication",
                "Learn problem-resolution techniques",
                "Develop patience under pressure",
                "Practice de-escalation strategies"
            ]
        }
        return objectives.get(scenario, ["Improve communication skills"])
    
    def _format_conversation_context(self, history: List[Dict]) -> str:
        """Format conversation history for LLM"""
        context_lines = []
        for turn in history[-5:]:  # Last 5 turns
            speaker = turn.get("speaker", "Unknown")
            text = turn.get("text", "")
            context_lines.append(f"{speaker}: {text}")
        
        return "\n".join(context_lines)
    
    async def _generate_llm_response(
        self, 
        context: str, 
        user_input: str, 
        character: Dict, 
        response_type: str = "conversation"
    ) -> str:
        """Generate LLM response"""
        try:
            if not self.client:
                # Mock response based on character personality
                personality = character.get("personality", "friendly")
                
                if "professional" in personality:
                    responses = [
                        "That's an excellent point. How do you think we can implement this?",
                        "I appreciate your perspective. Can you provide more details?",
                        "That's very insightful. What challenges do you foresee?"
                    ]
                elif "friendly" in personality:
                    responses = [
                        "That's wonderful! Tell me more about your experience.",
                        "I'm really interested in hearing more about that.",
                        "That sounds great! How did you get started with this?"
                    ]
                else:
                    responses = [
                        "That's interesting. What made you think of that?",
                        "Can you elaborate on that point?",
                        "I'd like to understand that better. Could you explain?"
                    ]
                
                return random.choice(responses)
            
            # Real implementation
            prompt = f"""
            You are {character.get('name', 'an AI assistant')} with personality: {character.get('personality', 'friendly')}.
            
            Conversation context:
            {context}
            
            Student just said: "{user_input}"
            
            Respond as this character in a {response_type} manner. Keep response natural and engaging, 1-2 sentences.
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=150,
                temperature=0.8
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            logger.error(f"Error generating LLM response: {str(e)}")
            return "That's interesting. Can you tell me more?"
    
    def _generate_overall_assessment(self, score: float) -> str:
        """Generate overall assessment based on score"""
        if score >= 90:
            return "Outstanding! Your communication skills are excellent. You're ready for advanced conversations."
        elif score >= 80:
            return "Very good! You demonstrate strong communication skills with minor areas for improvement."
        elif score >= 70:
            return "Good progress! You're communicating well, but there's room for improvement in some areas."
        elif score >= 60:
            return "Fair performance. You can make yourself understood, but practice will help you communicate more effectively."
        else:
            return "Keep practicing! Focus on the basics and gradually build your confidence."
    
    def _identify_strengths(self, analysis_data: Dict) -> List[str]:
        """Identify user strengths from analysis"""
        strengths = []
        
        scores = {
            "pronunciation_score": "Clear pronunciation",
            "fluency_score": "Good fluency", 
            "prosody_score": "Natural intonation",
            "grammar_score": "Solid grammar foundation",
            "naturalness_score": "Natural speaking style"
        }
        
        for key, strength in scores.items():
            if analysis_data.get(key, 0) >= 75:
                strengths.append(strength)
        
        return strengths if strengths else ["Willingness to practice"]
    
    def _identify_improvement_areas(self, issues: List[Dict]) -> List[str]:
        """Identify areas that need improvement"""
        areas = []
        for issue in issues:
            if issue.get("severity") in ["high", "medium"]:
                if issue["type"] == "volume":
                    areas.append("Voice projection and volume control")
                elif issue["type"] == "speed":
                    areas.append("Speaking pace and rhythm")
                elif issue["type"] == "pauses":
                    areas.append("Speech flow and reducing unnecessary pauses")
        
        return areas if areas else ["Continue practicing for refinement"]
    
    def _generate_specific_suggestions(self, issues: List[Dict]) -> List[str]:
        """Generate specific improvement suggestions"""
        suggestions = []
        for issue in issues:
            if issue.get("recommendation"):
                suggestions.append(issue["recommendation"])
        
        return suggestions if suggestions else ["Keep practicing regularly"]
    
    def _generate_practice_recommendations(self, score: float, issues: List[Dict]) -> List[str]:
        """Generate practice recommendations"""
        recommendations = [
            "Practice speaking aloud for at least 15 minutes daily",
            "Record yourself and listen back to identify patterns"
        ]
        
        if score < 70:
            recommendations.extend([
                "Start with simple sentences and gradually increase complexity",
                "Practice with native speaker audio for pronunciation reference"
            ])
        
        if score >= 80:
            recommendations.extend([
                "Engage in more challenging conversations",
                "Focus on natural expression and idiomatic language"
            ])
        
        return recommendations
    
    def _generate_next_steps(self, score: float) -> List[str]:
        """Generate next steps for learning"""
        if score >= 90:
            return [
                "Move to advanced conversation scenarios",
                "Practice with native speakers or advanced learners",
                "Focus on specialized vocabulary for your field"
            ]
        elif score >= 70:
            return [
                "Continue with intermediate level exercises",
                "Practice roleplay scenarios regularly",
                "Work on confidence building activities"
            ]
        else:
            return [
                "Focus on pronunciation drills",
                "Practice basic conversation patterns",
                "Build vocabulary through structured lessons"
            ]
    
    def _generate_encouragement(self, score: float) -> str:
        """Generate encouraging message"""
        if score >= 90:
            return "Fantastic work! You're communicating like a native speaker!"
        elif score >= 80:
            return "Excellent progress! You're really improving your communication skills."
        elif score >= 70:
            return "Great job! You're making steady improvement with each practice session."
        elif score >= 60:
            return "Good effort! Keep practicing and you'll see continued improvement."
        else:
            return "Don't give up! Every practice session makes you better. Keep going!"
    
    async def _generate_lesson_structure(
        self, 
        topic: str, 
        level: str, 
        duration: int
    ) -> Dict[str, Any]:
        """Generate lesson structure"""
        # Mock implementation
        sections_count = max(3, duration // 10)  # At least 3 sections, 10 min each
        
        return {
            "objectives": [
                f"Learn vocabulary related to {topic}",
                f"Practice {level} level conversations",
                "Improve pronunciation and fluency"
            ],
            "sections": [{"id": i, "title": f"Section {i}", "duration": duration // sections_count} 
                        for i in range(1, sections_count + 1)]
        }
    
    async def _generate_section_content(self, section: Dict, topic: str, level: str) -> Dict:
        """Generate content for lesson section"""
        return {
            "id": section["id"],
            "title": section["title"],
            "content": f"Content for {topic} - {level} level",
            "audio_text": f"Let's practice {topic} at {level} level.",
            "activities": ["Listening practice", "Speaking exercises", "Roleplay"],
            "duration": section["duration"]
        }
    
    async def _generate_assessments(self, topic: str, level: str) -> List[Dict]:
        """Generate assessment questions"""
        return [
            {
                "type": "pronunciation",
                "question": f"Practice saying these {topic} terms clearly",
                "options": ["Excellent", "Good", "Needs work"]
            }
        ]
    
    async def _generate_resources(self, topic: str, level: str) -> List[Dict]:
        """Generate additional resources"""
        return [
            {"type": "vocabulary", "title": f"{topic} Vocabulary List"},
            {"type": "audio", "title": f"{topic} Audio Examples"},
            {"type": "reference", "title": f"{topic} Grammar Reference"}
        ]


# Initialize service instance
llm_service = LLMService()
