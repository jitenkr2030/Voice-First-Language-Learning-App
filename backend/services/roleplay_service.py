"""
Roleplay service
"""
from datetime import datetime
from typing import List, Dict, Optional, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_, desc

from ..core.config import settings
from ..models.database import User, Conversation, ConversationTurn, Scenario
from ..services.llm_service import LLMService
from ..services.vibevoice_service import VibeVoiceService
from ..schemas.roleplay import (
    ScenarioRequest, ScenarioResponse, ConversationResponse,
    TurnResponse, UserResponse as UserResponseSchema
)

class RoleplayService:
    """Service for roleplay functionality"""
    
    def __init__(self):
        self.llm_service = LLMService()
        self.vibevoice_service = VibeVoiceService()
    
    def verify_token(self, token: str) -> str:
        """Verify JWT token (simplified for demo)"""
        # In production, use proper JWT verification
        return "demo_user_id"
    
    async def generate_scenario(
        self, 
        user_id: str, 
        request: ScenarioRequest, 
        db: Session
    ) -> ScenarioResponse:
        """Generate a new roleplay scenario"""
        scenario_data = await self.llm_service.generate_scenario(
            topic=request.topic,
            difficulty=request.difficulty,
            scenario_type=request.scenario_type,
            speakers=request.speakers
        )
        
        # Save scenario to database
        scenario = Scenario(
            id=scenario_data["id"],
            topic=scenario_data["topic"],
            difficulty=scenario_data["difficulty"],
            scenario_type=scenario_data["scenario_type"],
            description=scenario_data["description"],
            speakers=scenario_data["speakers"],
            context=scenario_data["context"],
            objectives=scenario_data["objectives"],
            created_at=datetime.utcnow()
        )
        
        db.add(scenario)
        db.commit()
        db.refresh(scenario)
        
        return ScenarioResponse.from_orm(scenario)
    
    async def get_scenarios(
        self, 
        user_id: str, 
        difficulty: Optional[str] = None,
        topic: Optional[str] = None,
        limit: int = 10,
        db: Session = None
    ) -> List[ScenarioResponse]:
        """Get available scenarios"""
        query = db.query(Scenario)
        
        if difficulty:
            query = query.filter(Scenario.difficulty == difficulty)
        if topic:
            query = query.filter(Scenario.topic.contains(topic))
        
        scenarios = query.order_by(desc(Scenario.created_at)).limit(limit).all()
        
        return [ScenarioResponse.from_orm(scenario) for scenario in scenarios]
    
    async def start_conversation(
        self, 
        user_id: str, 
        scenario_id: str, 
        db: Session
    ) -> ConversationResponse:
        """Start a new conversation"""
        scenario = db.query(Scenario).filter(Scenario.id == scenario_id).first()
        if not scenario:
            raise ValueError("Scenario not found")
        
        # Create conversation
        conversation = Conversation(
            id=f"conv_{datetime.utcnow().timestamp()}",
            user_id=user_id,
            scenario_id=scenario_id,
            status="active",
            created_at=datetime.utcnow()
        )
        
        db.add(conversation)
        db.commit()
        db.refresh(conversation)
        
        # Generate initial AI responses
        initial_response = await self.llm_service.generate_initial_response(scenario)
        
        # Create first turn
        turn = ConversationTurn(
            id=f"turn_{datetime.utcnow().timestamp()}",
            conversation_id=conversation.id,
            speaker_type="ai",
            speaker_name=scenario.speakers[0]["name"],
            content=initial_response["content"],
            audio_url=initial_response.get("audio_url"),
            created_at=datetime.utcnow()
        )
        
        db.add(turn)
        db.commit()
        
        return ConversationResponse.from_orm(conversation)
    
    async def get_conversation(
        self, 
        user_id: str, 
        conversation_id: str, 
        db: Session
    ) -> Optional[ConversationResponse]:
        """Get conversation details"""
        conversation = db.query(Conversation).filter(
            and_(
                Conversation.id == conversation_id,
                Conversation.user_id == user_id
            )
        ).first()
        
        if not conversation:
            return None
        
        return ConversationResponse.from_orm(conversation)
    
    async def get_conversation_turns(
        self, 
        user_id: str, 
        conversation_id: str, 
        db: Session
    ) -> List[TurnResponse]:
        """Get all turns in a conversation"""
        # Verify conversation ownership
        conversation = db.query(Conversation).filter(
            and_(
                Conversation.id == conversation_id,
                Conversation.user_id == user_id
            )
        ).first()
        
        if not conversation:
            return []
        
        turns = db.query(ConversationTurn).filter(
            ConversationTurn.conversation_id == conversation_id
        ).order_by(ConversationTurn.created_at.asc()).all()
        
        return [TurnResponse.from_orm(turn) for turn in turns]
    
    async def process_user_response(
        self, 
        user_id: str, 
        conversation_id: str, 
        user_text: str, 
        db: Session
    ) -> Dict[str, Any]:
        """Process user response and generate AI reply"""
        # Verify conversation ownership
        conversation = db.query(Conversation).filter(
            and_(
                Conversation.id == conversation_id,
                Conversation.user_id == user_id
            )
        ).first()
        
        if not conversation:
            raise ValueError("Conversation not found")
        
        # Get conversation history
        turns = db.query(ConversationTurn).filter(
            ConversationTurn.conversation_id == conversation_id
        ).order_by(ConversationTurn.created_at.asc()).all()
        
        # Process user response
        conversation_history = [turn.content for turn in turns]
        ai_response = await self.llm_service.generate_response(
            user_text, conversation_history, conversation.scenario_id
        )
        
        # Create user turn
        user_turn = ConversationTurn(
            id=f"turn_{datetime.utcnow().timestamp()}",
            conversation_id=conversation_id,
            speaker_type="user",
            speaker_name="You",
            content=user_text,
            created_at=datetime.utcnow()
        )
        
        # Create AI turn
        ai_turn = ConversationTurn(
            id=f"turn_{datetime.utcnow().timestamp() + 1}",
            conversation_id=conversation_id,
            speaker_type="ai",
            speaker_name=ai_response["speaker_name"],
            content=ai_response["content"],
            audio_url=ai_response.get("audio_url"),
            created_at=datetime.utcnow()
        )
        
        db.add(user_turn)
        db.add(ai_turn)
        db.commit()
        
        return {
            "user_turn": TurnResponse.from_orm(user_turn),
            "ai_turn": TurnResponse.from_orm(ai_turn),
            "feedback": ai_response.get("feedback", {})
        }
    
    async def get_conversation_feedback(
        self, 
        user_id: str, 
        conversation_id: str, 
        db: Session
    ) -> Dict[str, Any]:
        """Get detailed feedback for a conversation"""
        # Verify conversation ownership
        conversation = db.query(Conversation).filter(
            and_(
                Conversation.id == conversation_id,
                Conversation.user_id == user_id
            )
        ).first()
        
        if not conversation:
            raise ValueError("Conversation not found")
        
        turns = db.query(ConversationTurn).filter(
            ConversationTurn.conversation_id == conversation_id
        ).order_by(ConversationTurn.created_at.asc()).all()
        
        user_turns = [turn for turn in turns if turn.speaker_type == "user"]
        
        # Generate comprehensive feedback
        feedback = await self.llm_service.generate_conversation_feedback(user_turns)
        
        return feedback
    
    async def end_conversation(
        self, 
        user_id: str, 
        conversation_id: str, 
        db: Session
    ) -> Dict[str, Any]:
        """End conversation and calculate final score"""
        # Verify conversation ownership
        conversation = db.query(Conversation).filter(
            and_(
                Conversation.id == conversation_id,
                Conversation.user_id == user_id
            )
        ).first()
        
        if not conversation:
            raise ValueError("Conversation not found")
        
        # Get conversation turns
        turns = db.query(ConversationTurn).filter(
            ConversationTurn.conversation_id == conversation_id
        ).all()
        
        # Calculate final score
        final_score = await self.llm_service.calculate_conversation_score(turns)
        
        # Update conversation status
        conversation.status = "completed"
        conversation.completed_at = datetime.utcnow()
        conversation.final_score = final_score["overall_score"]
        
        db.commit()
        
        return {
            "conversation_id": conversation_id,
            "final_score": final_score,
            "completed_at": datetime.utcnow().isoformat()
        }
    
    async def get_user_statistics(
        self, 
        user_id: str, 
        db: Session
    ) -> Dict[str, Any]:
        """Get user's roleplay statistics"""
        # Get completed conversations
        conversations = db.query(Conversation).filter(
            and_(
                Conversation.user_id == user_id,
                Conversation.status == "completed"
            )
        ).all()
        
        # Calculate statistics
        total_conversations = len(conversations)
        total_score = sum(conv.final_score or 0 for conv in conversations)
        average_score = total_score / total_conversations if total_conversations > 0 else 0
        
        # Get recent activity
        recent_conversations = db.query(Conversation).filter(
            and_(
                Conversation.user_id == user_id,
                Conversation.created_at >= datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
            )
        ).all()
        
        return {
            "total_conversations": total_conversations,
            "average_score": round(average_score, 2),
            "today_conversations": len(recent_conversations),
            "improvement_trend": "stable",  # Could be calculated from historical data
            "strengths": ["Vocabulary", "Fluency"],
            "areas_for_improvement": ["Pronunciation", "Grammar"]
        }