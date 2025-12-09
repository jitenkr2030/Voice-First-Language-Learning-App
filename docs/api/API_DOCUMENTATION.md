# Voice-First Language Learning App - API Documentation

## Overview

The Voice-First Language Learning App API provides comprehensive endpoints for AI-powered language learning, including roleplay scenarios, speech analysis, progress tracking, and institute management.

**Base URL**: `http://localhost:8000`  
**Version**: `1.0.0`  
**Authentication**: Bearer Token (JWT)

---

## Authentication

### Register User
```http
POST /auth/register
Content-Type: application/json

{
  "email": "student@example.com",
  "username": "johndoe",
  "password": "securepassword123",
  "full_name": "John Doe",
  "user_type": "student",
  "native_language": "Hindi",
  "target_language": "English",
  "current_level": "A2"
}
```

**Response**:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user": {
    "id": "uuid",
    "email": "student@example.com",
    "username": "johndoe",
    "full_name": "John Doe",
    "user_type": "student",
    "created_at": "2025-12-09T15:21:26Z"
  }
}
```

### Login
```http
POST /auth/login
Content-Type: application/json

{
  "email": "student@example.com",
  "password": "securepassword123"
}
```

**Response**: Same as register endpoint

### Get Current User
```http
GET /auth/me
Authorization: Bearer {token}
```

**Response**:
```json
{
  "user": {
    "id": "uuid",
    "email": "student@example.com",
    "full_name": "John Doe",
    "user_type": "student",
    "subscription_tier": "pro",
    "current_level": "A2"
  },
  "profile": {
    "native_language": "Hindi",
    "target_language": "English",
    "learning_goals": ["fluency", "pronunciation"],
    "daily_goal_minutes": 30
  }
}
```

---

## Roleplay API

### Generate Roleplay Session
```http
POST /api/roleplay/generate
Authorization: Bearer {token}
Content-Type: application/json

{
  "scenario": "job_interview",
  "difficulty": "intermediate"
}
```

**Parameters**:
- `scenario` (string): Roleplay scenario type
  - `job_interview`: Professional job interviews
  - `visa_interview`: Visa application interviews
  - `customer_support`: Customer service scenarios
  - `hospital_conversation`: Medical consultations
  - `restaurant_order`: Food ordering situations
  - `hotel_booking`: Hotel service interactions

- `difficulty` (string): Difficulty level
  - `beginner`: Basic conversations
  - `intermediate`: Standard business scenarios
  - `advanced`: Complex professional discussions

**Response**:
```json
{
  "session_id": "uuid",
  "scenario": {
    "title": "Job Interview",
    "description": "Practice professional interviews",
    "characters": [
      {
        "id": "interviewer",
        "name": "HR Interviewer",
        "voice_id": "interviewer",
        "personality": "professional, probing, friendly"
      }
    ],
    "initial_dialogue": [
      {
        "speaker": "interviewer",
        "text": "Good morning! Thank you for coming in today...",
        "type": "greeting"
      }
    ]
  },
  "audio_files": [
    {
      "character": "interviewer",
      "audio_path": "/audio/roleplay_001_interviewer.wav",
      "dialogue": "Good morning! Thank you for coming in today..."
    }
  ],
  "status": "ready"
}
```

### Submit Speech Response
```http
POST /api/speech/analyze
Authorization: Bearer {token}
Content-Type: multipart/form-data

{
  "audio": <audio_file>,
  "session_id": "uuid"
}
```

**Response**:
```json
{
  "transcription": "Good morning, thank you for having me here today.",
  "analysis": {
    "overall_score": 85,
    "pronunciation_score": 88,
    "fluency_score": 82,
    "grammar_score": 85,
    "issues": [
      {
        "type": "pronunciation",
        "severity": "low",
        "description": "Minor pronunciation improvement needed",
        "recommendation": "Practice saying 'having' more clearly"
      }
    ]
  },
  "feedback": {
    "overall_assessment": "Very good! You demonstrate strong communication skills.",
    "strengths": ["Clear pronunciation", "Good fluency"],
    "areas_for_improvement": ["Practice complex sentence structures"],
    "recommendations": ["Continue with intermediate level exercises"]
  },
  "score": 85,
  "improvements": ["Focus on intonation variation"]
}
```

### Get Roleplay Sessions
```http
GET /api/roleplay/sessions?page=1&limit=10
Authorization: Bearer {token}
```

**Response**:
```json
{
  "sessions": [
    {
      "id": "uuid",
      "scenario": "job_interview",
      "status": "completed",
      "score": 85,
      "duration": 900,
      "created_at": "2025-12-09T15:21:26Z",
      "completed_at": "2025-12-09T15:36:26Z"
    }
  ],
  "total": 15,
  "page": 1,
  "limit": 10,
  "pages": 2
}
```

---

## Speech API

### Real-time Speech Recognition
```http
POST /api/speech/transcribe
Authorization: Bearer {token}
Content-Type: application/json

{
  "audio_data": "base64_encoded_audio",
  "format": "wav",
  "sample_rate": 16000
}
```

**Response**:
```json
{
  "text": "Hello, how are you today?",
  "confidence": 0.95,
  "language": "en",
  "duration": 2.5
}
```

### Speech Analysis
```http
POST /api/speech/analyze-detailed
Authorization: Bearer {token}
Content-Type: multipart/form-data

{
  "audio": <audio_file>,
  "expected_text": "Hello, how are you today?",
  "context": "greeting"
}
```

**Response**:
```json
{
  "pronunciation": {
    "score": 88,
    "phoneme_accuracy": {
      "h": 95,
      "e": 90,
      "l": 92,
      "o": 94
    },
    "improvements": ["Practice 'th' sound"]
  },
  "fluency": {
    "score": 85,
    "words_per_minute": 120,
    "pause_analysis": {
      "total_pauses": 2,
      "average_pause_duration": 0.3
    }
  },
  "prosody": {
    "score": 82,
    "intonation": "appropriate",
    "stress_patterns": "natural"
  },
  "grammar": {
    "score": 90,
    "errors": [],
    "suggestions": ["Consider using more varied sentence structures"]
  }
}
```

---

## Lessons API

### Generate Lesson
```http
POST /api/lessons/generate
Authorization: Bearer {token}
Content-Type: application/json

{
  "topic": "bank job interview",
  "level": "B1",
  "duration": 30,
  "objectives": ["professional vocabulary", "confidence building"]
}
```

**Response**:
```json
{
  "lesson_id": "uuid",
  "content": {
    "title": "Bank Job Interview - B1 Level",
    "topic": "bank job interview",
    "level": "B1",
    "objectives": [
      "Learn banking terminology",
      "Practice confident responses",
      "Master behavioral questions"
    ],
    "sections": [
      {
        "id": 1,
        "title": "Banking Fundamentals",
        "content": "Key concepts and vocabulary...",
        "audio_text": "Let's start with basic banking concepts...",
        "activities": ["vocabulary practice", "listening comprehension"]
      }
    ]
  },
  "audio_content": [
    {
      "section_id": 1,
      "title": "Banking Fundamentals",
      "audio_path": "/audio/lesson_001_section_1.wav",
      "duration": 300
    }
  ],
  "estimated_duration": 30
}
```

### Get Lesson Content
```http
GET /api/lessons/content/{lesson_id}
Authorization: Bearer {token}
```

### Complete Lesson
```http
POST /api/lessons/complete
Authorization: Bearer {token}
Content-Type: application/json

{
  "lesson_id": "uuid",
  "score": 85,
  "time_spent": 1800,
  "activities_completed": ["vocabulary", "listening", "speaking"]
}
```

---

## Progress API

### Get User Statistics
```http
GET /api/dashboard/stats/{user_id}?timeframe=30d
Authorization: Bearer {token}
```

**Response**:
```json
{
  "overview": {
    "total_sessions": 45,
    "total_minutes": 1350,
    "average_score": 82,
    "current_streak": 7,
    "level_progress": {
      "current": "B1",
      "target": "B2",
      "completion_percentage": 65
    }
  },
  "daily_activity": [
    {
      "date": "2025-12-09",
      "minutes": 30,
      "sessions": 2,
      "score": 85
    }
  ],
  "skill_progress": {
    "pronunciation": {
      "current": 88,
      "trend": "improving",
      "target": 90
    },
    "fluency": {
      "current": 82,
      "trend": "stable",
      "target": 85
    },
    "grammar": {
      "current": 78,
      "trend": "improving",
      "target": 85
    }
  },
  "achievements": [
    {
      "title": "7-Day Streak",
      "description": "Practiced for 7 consecutive days",
      "earned_at": "2025-12-09T12:00:00Z"
    }
  ]
}
```

### Get Progress Chart Data
```http
GET /api/progress/charts/{user_id}?type=weekly&metric=score
Authorization: Bearer {token}
```

**Response**:
```json
{
  "data": [
    {"date": "2025-12-03", "value": 78},
    {"date": "2025-12-04", "value": 82},
    {"date": "2025-12-05", "value": 85},
    {"date": "2025-12-06", "value": 83},
    {"date": "2025-12-07", "value": 88},
    {"date": "2025-12-08", "value": 86},
    {"date": "2025-12-09", "value": 90}
  ],
  "metrics": {
    "average": 84.6,
    "improvement": "+12%",
    "trend": "increasing"
  }
}
```

---

## Institute API

### Create Institute
```http
POST /institute/create
Authorization: Bearer {token}
Content-Type: application/json

{
  "name": "Elite English Academy",
  "description": "Premium English training institute",
  "website": "https://eliteenglish.com",
  "email": "admin@eliteenglish.com",
  "phone": "+91-9876543210",
  "subscription_tier": "enterprise"
}
```

### Create Batch
```http
POST /api/institute/create-batch
Authorization: Bearer {token}
Content-Type: application/json

{
  "name": "Morning Batch - Dec 2025",
  "description": "Beginner level English course",
  "level": "A2",
  "start_date": "2025-12-15",
  "end_date": "2026-03-15",
  "max_students": 25
}
```

**Response**:
```json
{
  "batch_id": "uuid",
  "status": "created",
  "join_code": "ELITE2025MORN",
  "enrollment_url": "https://app.voicelearning.com/join/ELITE2025MORN"
}
```

### Get Batch Students
```http
GET /api/institute/students/{batch_id}
Authorization: Bearer {token}
```

**Response**:
```json
{
  "students": [
    {
      "id": "uuid",
      "name": "Alice Johnson",
      "email": "alice@example.com",
      "current_level": "A1",
      "progress": {
        "lessons_completed": 8,
        "total_lessons": 20,
        "average_score": 82,
        "last_activity": "2025-12-09T14:30:00Z"
      }
    }
  ],
  "batch_stats": {
    "total_students": 20,
    "active_students": 18,
    "average_progress": 65,
    "class_average_score": 78
  }
}
```

### Assign Student to Batch
```http
POST /api/institute/assign
Authorization: Bearer {token}
Content-Type: application/json

{
  "student_id": "uuid",
  "batch_id": "uuid",
  "custom_goals": ["business English", "presentation skills"]
}
```

---

## WebSocket API

### Real-time Connection
```http
WS /ws/realtime/{user_id}
Authorization: Bearer {token}
```

**Message Format**:
```json
{
  "type": "audio",
  "content": "base64_encoded_audio_data",
  "format": "wav",
  "sample_rate": 16000
}
```

**Response**:
```json
{
  "type": "response",
  "transcription": "Hello, how can I help you?",
  "response": {
    "text": "Hello! I'd like to ask about your services.",
    "character_id": "customer_service",
    "analysis": {
      "confidence": 0.92,
      "clarity": "high"
    }
  },
  "audio_url": "/audio/response_001.wav"
}
```

### Ping/Pong
```json
// Client to Server
{
  "type": "ping"
}

// Server to Client
{
  "type": "pong",
  "timestamp": "2025-12-09T15:21:26Z"
}
```

---

## Error Handling

### Standard Error Response
```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid input parameters",
    "details": {
      "scenario": ["Scenario type is required"],
      "difficulty": ["Difficulty must be one of: beginner, intermediate, advanced"]
    }
  },
  "timestamp": "2025-12-09T15:21:26Z",
  "request_id": "uuid"
}
```

### Common Error Codes
- `AUTHENTICATION_REQUIRED` (401): Invalid or missing token
- `AUTHORIZATION_FAILED` (403): Insufficient permissions
- `VALIDATION_ERROR` (422): Invalid request data
- `RESOURCE_NOT_FOUND` (404): Requested resource doesn't exist
- `RATE_LIMIT_EXCEEDED` (429): Too many requests
- `INTERNAL_SERVER_ERROR` (500): Server error

---

## Rate Limiting

- **Authentication**: 10 requests per minute
- **Roleplay Generation**: 5 requests per hour
- **Speech Analysis**: 100 requests per hour
- **General API**: 1000 requests per hour

Rate limit headers are included in responses:
```
X-RateLimit-Limit: 1000
X-RateLimit-Remaining: 999
X-RateLimit-Reset: 1640995200
```

---

## SDK Examples

### Python SDK
```python
from voice_learning import VoiceLearningClient

client = VoiceLearningClient(
    base_url="https://api.voicelearning.com",
    api_key="your_api_key"
)

# Generate roleplay
roleplay = client.roleplay.generate(
    scenario="job_interview",
    difficulty="intermediate"
)

# Submit speech
result = client.speech.analyze(
    session_id=roleplay.session_id,
    audio_file="recording.wav"
)

print(f"Score: {result.score}")
print(f"Feedback: {result.feedback.overall_assessment}")
```

### JavaScript SDK
```javascript
import { VoiceLearningClient } from '@voicelearning/sdk';

const client = new VoiceLearningClient({
  baseURL: 'https://api.voicelearning.com',
  apiKey: 'your_api_key'
});

// Generate roleplay
const roleplay = await client.roleplay.generate({
  scenario: 'job_interview',
  difficulty: 'intermediate'
});

// Real-time speech
const ws = client.websocket.connect(userId);

ws.on('response', (data) => {
  console.log('AI Response:', data.response.text);
  console.log('Score:', data.analysis.overall_score);
});
```

---

## Webhook Support

### Webhook Registration
```http
POST /webhooks/register
Authorization: Bearer {token}
Content-Type: application/json

{
  "url": "https://your-app.com/webhook/voicelearning",
  "events": ["session.completed", "progress.updated", "certificate.issued"],
  "secret": "your_webhook_secret"
}
```

### Webhook Payload Example
```json
{
  "event": "session.completed",
  "timestamp": "2025-12-09T15:21:26Z",
  "data": {
    "session_id": "uuid",
    "user_id": "uuid",
    "score": 85,
    "duration": 900,
    "scenario": "job_interview"
  }
}
```

---

## Testing

### Sandbox Environment
- **Base URL**: `https://sandbox-api.voicelearning.com`
- **Features**: Full API functionality with mock AI responses
- **Rate Limits**: Relaxed for testing
- **Data**: Isolated test data

### API Testing
```bash
# Test roleplay generation
curl -X POST https://sandbox-api.voicelearning.com/api/roleplay/generate \
  -H "Authorization: Bearer test_token" \
  -H "Content-Type: application/json" \
  -d '{"scenario": "job_interview", "difficulty": "intermediate"}'
```

---

## Support

- **Documentation**: https://docs.voicelearning.com
- **API Status**: https://status.voicelearning.com
- **Support Email**: api-support@voicelearning.com
- **Community**: https://community.voicelearning.com

---

*Last Updated: December 9, 2025*
*API Version: 1.0.0*
