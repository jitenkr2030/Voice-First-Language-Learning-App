"""
VibeVoice Service - Microsoft VibeVoice Integration
Handles multi-speaker TTS generation for the language learning app
"""

import asyncio
import torch
import torchaudio
from pathlib import Path
import logging
from typing import Dict, List, Any, Optional
import json
import aiofiles
from datetime import datetime

from transformers import AutoTokenizer, AutoModelForCausalLM
import soundfile as sf
import numpy as np

from core.config import settings
from utils.logger import setup_logger

logger = setup_logger(__name__)


class VibeVoiceService:
    """VibeVoice TTS Service for multi-speaker conversations"""
    
    def __init__(self):
        self.model = None
        self.tokenizer = None
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.voices = self._load_voices()
        self.sample_rate = settings.VIBEVOICE_SAMPLE_RATE
        
    def _load_voices(self) -> Dict[str, Dict]:
        """Load available voice profiles"""
        return {
            "default": {
                "voice_id": "default",
                "name": "Default Voice",
                "style": "neutral",
                "gender": "neutral",
                "age": "adult"
            },
            "teacher_male": {
                "voice_id": "teacher_male",
                "name": "Male Teacher",
                "style": "educational",
                "gender": "male",
                "age": "adult",
                "pace": "moderate"
            },
            "teacher_female": {
                "voice_id": "teacher_female", 
                "name": "Female Teacher",
                "style": "educational",
                "gender": "female",
                "age": "adult",
                "pace": "moderate"
            },
            "interviewer": {
                "voice_id": "interviewer",
                "name": "Professional Interviewer",
                "style": "professional",
                "gender": "neutral",
                "age": "adult",
                "pace": "formal"
            },
            "customer_service": {
                "voice_id": "customer_service",
                "name": "Customer Service Rep",
                "style": "friendly",
                "gender": "female",
                "age": "adult",
                "pace": "friendly"
            },
            "doctor": {
                "voice_id": "doctor",
                "name": "Doctor",
                "style": "professional",
                "gender": "male",
                "age": "adult",
                "pace": "calm"
            },
            "waiter": {
                "voice_id": "waiter",
                "name": "Restaurant Waiter",
                "style": "friendly",
                "gender": "male",
                "age": "young",
                "pace": "energetic"
            },
            "hotel_receptionist": {
                "voice_id": "hotel_receptionist",
                "name": "Hotel Receptionist",
                "style": "professional",
                "gender": "female",
                "age": "adult",
                "pace": "courteous"
            }
        }
    
    async def initialize_model(self):
        """Initialize VibeVoice model"""
        try:
            logger.info("Initializing VibeVoice model...")
            
            # Load model (placeholder - actual implementation would load Microsoft's VibeVoice)
            model_name = "microsoft/VibeVoice-Realtime-0.5B"
            
            self.tokenizer = AutoTokenizer.from_pretrained(model_name)
            self.model = AutoModelForCausalLM.from_pretrained(
                model_name,
                torch_dtype=torch.float16 if self.device.type == "cuda" else torch.float32,
                device_map="auto" if self.device.type == "cuda" else None
            )
            
            # Move to appropriate device
            if self.device.type != "cuda":
                self.model = self.model.to(self.device)
            
            logger.info("VibeVoice model loaded successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize VibeVoice model: {str(e)}")
            # Fallback to basic TTS for demo purposes
            self.model = None
    
    async def generate_speech(
        self, 
        text: str, 
        voice_id: str = "default",
        speaker_profile: Optional[Dict] = None,
        output_path: Optional[str] = None
    ) -> str:
        """
        Generate speech from text using VibeVoice
        
        Args:
            text: Text to synthesize
            voice_id: Voice profile to use
            speaker_profile: Additional speaker characteristics
            output_path: Path to save audio file
            
        Returns:
            Path to generated audio file
        """
        try:
            if not self.model:
                await self.initialize_model()
            
            if not output_path:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                output_path = f"/tmp/vibevoice_{timestamp}_{voice_id}.wav"
            
            # Get voice profile
            voice_profile = self.voices.get(voice_id, self.voices["default"])
            if speaker_profile:
                voice_profile.update(speaker_profile)
            
            # Prepare text with voice instructions
            enhanced_text = self._prepare_text_for_voice(text, voice_profile)
            
            # Generate audio (placeholder implementation)
            audio_data = await self._synthesize_audio(enhanced_text, voice_profile)
            
            # Save audio file
            await self._save_audio_file(audio_data, output_path)
            
            logger.info(f"Generated speech for voice {voice_id}: {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"Error generating speech: {str(e)}")
            # Fallback: return text (for demo purposes)
            return text
    
    def _prepare_text_for_voice(self, text: str, voice_profile: Dict) -> str:
        """Prepare text with voice-specific instructions"""
        # Add voice instructions for VibeVoice
        voice_instructions = f"<voice style='{voice_profile.get('style', 'neutral')}' "
        voice_instructions += f"gender='{voice_profile.get('gender', 'neutral')}' "
        voice_instructions += f"age='{voice_profile.get('age', 'adult')}'>"
        
        if voice_profile.get('pace'):
            voice_instructions += f"<pace value='{voice_profile['pace']}'>"
        
        enhanced_text = f"{voice_instructions}{text}</voice>"
        return enhanced_text
    
    async def _synthesize_audio(self, text: str, voice_profile: Dict) -> np.ndarray:
        """Synthesize audio from text (placeholder implementation)"""
        try:
            if not self.model or not self.tokenizer:
                # Fallback: generate silence for demo
                duration = len(text) * 0.1  # Rough estimate
                audio_length = int(duration * self.sample_rate)
                return np.zeros(audio_length)
            
            # Tokenize input
            inputs = self.tokenizer(text, return_tensors="pt", truncation=True)
            inputs = {k: v.to(self.device) for k, v in inputs.items()}
            
            # Generate audio (actual implementation would use VibeVoice's diffusion process)
            with torch.no_grad():
                # Placeholder - actual VibeVoice generation would happen here
                generated = self.model.generate(
                    **inputs,
                    max_length=inputs['input_ids'].shape[1] + 100,
                    temperature=0.7,
                    do_sample=True,
                    pad_token_id=self.tokenizer.eos_token_id
                )
            
            # Convert to audio (placeholder - actual implementation would decode acoustic tokens)
            audio_length = len(text) * self.sample_rate // 10  # Rough estimate
            audio_data = np.random.normal(0, 0.1, audio_length).astype(np.float32)
            
            return audio_data
            
        except Exception as e:
            logger.error(f"Error in audio synthesis: {str(e)}")
            # Return silence on error
            audio_length = len(text) * self.sample_rate // 10
            return np.zeros(audio_length)
    
    async def _save_audio_file(self, audio_data: np.ndarray, output_path: str):
        """Save audio data to file"""
        try:
            # Ensure output directory exists
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            
            # Convert to int16 for saving
            audio_int16 = (audio_data * 32767).astype(np.int16)
            
            # Save using soundfile
            sf.write(output_path, audio_int16, self.sample_rate)
            
        except Exception as e:
            logger.error(f"Error saving audio file: {str(e)}")
            raise
    
    async def generate_roleplay_audio(
        self, 
        characters: List[Dict[str, Any]], 
        dialogue_sequence: List[Dict],
        output_dir: str = "/tmp/roleplay_audio"
    ) -> List[Dict[str, str]]:
        """
        Generate audio for entire roleplay scenario
        
        Args:
            characters: List of character definitions
            dialogue_sequence: Ordered dialogue turns
            output_dir: Directory to save audio files
            
        Returns:
            List of audio file mappings
        """
        try:
            Path(output_dir).mkdir(parents=True, exist_ok=True)
            
            audio_files = []
            
            for i, turn in enumerate(dialogue_sequence):
                character_id = turn["character_id"]
                text = turn["text"]
                voice_id = characters[character_id].get("voice_id", "default")
                
                audio_path = await self.generate_speech(
                    text=text,
                    voice_id=voice_id,
                    speaker_profile=characters[character_id].get("speaker_profile"),
                    output_path=f"{output_dir}/turn_{i:03d}_{voice_id}.wav"
                )
                
                audio_files.append({
                    "turn_index": i,
                    "character_id": character_id,
                    "audio_path": audio_path,
                    "text": text
                })
            
            logger.info(f"Generated {len(audio_files)} audio files for roleplay")
            return audio_files
            
        except Exception as e:
            logger.error(f"Error generating roleplay audio: {str(e)}")
            raise
    
    async def generate_conversation_response(
        self, 
        conversation_context: List[Dict], 
        user_input: str,
        ai_character: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Generate AI response for conversation continuation
        
        Args:
            conversation_context: Previous conversation turns
            user_input: Latest user input
            ai_character: AI character definition
            
        Returns:
            Dictionary with response text and audio path
        """
        try:
            # Prepare conversation context for LLM
            context_text = self._format_conversation_context(conversation_context)
            
            # Generate response using LLM (placeholder)
            response_text = await self._generate_llm_response(
                context=context_text,
                user_input=user_input,
                character=ai_character
            )
            
            # Generate audio for response
            audio_path = await self.generate_speech(
                text=response_text,
                voice_id=ai_character.get("voice_id", "default"),
                speaker_profile=ai_character.get("speaker_profile")
            )
            
            return {
                "response_text": response_text,
                "audio_path": audio_path,
                "character_id": ai_character.get("id"),
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error generating conversation response: {str(e)}")
            raise
    
    def _format_conversation_context(self, conversation_context: List[Dict]) -> str:
        """Format conversation context for LLM processing"""
        context_lines = []
        for turn in conversation_context[-10:]:  # Last 10 turns
            speaker = turn.get("speaker", "Unknown")
            text = turn.get("text", "")
            context_lines.append(f"{speaker}: {text}")
        
        return "\n".join(context_lines)
    
    async def _generate_llm_response(self, context: str, user_input: str, character: Dict) -> str:
        """Generate LLM response for character (placeholder)"""
        # Placeholder implementation
        # In real implementation, this would call the LLM service
        character_name = character.get("name", "AI Assistant")
        response_templates = [
            f"{character_name}: That's an interesting point. Could you tell me more about your experience with that?",
            f"{character_name}: I understand. Let me ask you a follow-up question about that.",
            f"{character_name}: Thank you for sharing that. How do you think you would handle this situation?",
            f"{character_name}: That's good to know. What other challenges have you faced in this area?"
        ]
        
        import random
        return random.choice(response_templates)
    
    async def batch_generate_audio(
        self, 
        audio_requests: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Generate multiple audio files in batch
        
        Args:
            audio_requests: List of audio generation requests
            
        Returns:
            List of results with paths
        """
        try:
            tasks = []
            for request in audio_requests:
                task = self.generate_speech(**request)
                tasks.append(task)
            
            # Execute all tasks concurrently
            audio_paths = await asyncio.gather(*tasks, return_exceptions=True)
            
            results = []
            for i, (request, audio_path) in enumerate(zip(audio_requests, audio_paths)):
                if isinstance(audio_path, Exception):
                    logger.error(f"Failed to generate audio {i}: {audio_path}")
                    results.append({"success": False, "error": str(audio_path)})
                else:
                    results.append({
                        "success": True,
                        "audio_path": audio_path,
                        "request": request
                    })
            
            return results
            
        except Exception as e:
            logger.error(f"Error in batch audio generation: {str(e)}")
            raise
    
    def get_available_voices(self) -> Dict[str, Dict]:
        """Get all available voice profiles"""
        return self.voices
    
    def get_voice_info(self, voice_id: str) -> Optional[Dict]:
        """Get information about specific voice"""
        return self.voices.get(voice_id)


# Initialize service instance
vibevoice_service = VibeVoiceService()
