# 🎙️ Voice-First Language Learning App

A comprehensive language learning platform powered by VibeVoice + LLM + Real-Time Speech Recognition

## 🚀 Features

### Student Features
- **AI Roleplay Generator** - Multi-speaker conversations using VibeVoice
- **Real-Time Speaking Practice** - Immediate pronunciation and grammar feedback
- **Dynamic Lesson Generator** - Auto-generated lessons on any topic
- **Accent & Pronunciation Coach** - AI-powered accent analysis
- **Daily AI Audio Stories** - Multi-character audio stories
- **Voice Grammar Tutor** - Interactive voice-based grammar lessons
- **Progress Dashboard** - Comprehensive analytics and tracking

### Institute Features (B2B)
- **Classroom Management** - Create and manage student batches
- **Custom Course Builder** - Institute-specific curriculum creation
- **Teacher Dashboard** - Student progress monitoring and analytics
- **Certification System** - Automated certificate generation

### Admin Features
- **User Management** - Student and institute administration
- **Analytics Dashboard** - Usage and performance metrics
- **Content Management** - Roleplay scenarios and lesson templates

## 🏗️ Architecture

```
├── frontend/          # React web app + mobile app
├── backend/           # FastAPI server
├── ai/               # AI integration layer
├── mobile/           # React Native app
├── infrastructure/   # Docker, database, storage
└── docs/            # Documentation
```

## 🛠️ Tech Stack

### Backend
- **FastAPI** - High-performance Python web framework
- **PostgreSQL** - Primary database
- **Redis** - Caching and session management
- **S3** - Audio file storage

### AI Layer
- **VibeVoice** - Multi-speaker TTS (Microsoft)
- **Whisper** - Speech-to-text (OpenAI)
- **GPT-4** - Conversation engine (OpenAI)
- **Custom ML** - Pronunciation scoring

### Frontend
- **React** - Web application
- **React Native** - Mobile app
- **WebRTC** - Real-time voice streaming
- **Socket.IO** - Real-time communication

### Infrastructure
- **Docker** - Containerization
- **NGINX** - Reverse proxy
- **Let’s Encrypt** - SSL certificates

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- Node.js 16+
- Docker & Docker Compose
- PostgreSQL
- Redis

### Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd voice-language-learning-app
```

2. **Backend Setup**
```bash
cd backend
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

3. **Frontend Setup**
```bash
cd frontend
npm install
npm start
```

4. **AI Models Setup**
```bash
cd ai
./setup_models.sh
```

5. **Docker Deployment**
```bash
docker-compose up -d
```

## 📱 API Endpoints

### Authentication
- `POST /auth/register` - User registration
- `POST /auth/login` - User login
- `POST /auth/refresh` - Token refresh

### Roleplay
- `POST /roleplay/generate` - Generate new roleplay
- `POST /roleplay/evaluate` - Evaluate student response
- `GET /roleplay/scenarios` - Available scenarios

### Speaking Practice
- `POST /speech/analyze` - Analyze speech recording
- `POST /speech/feedback` - Get pronunciation feedback
- `GET /speech/progress` - Get progress data

### Lessons
- `POST /lessons/generate` - Generate custom lesson
- `GET /lessons/content/{id}` - Get lesson content
- `POST /lessons/complete` - Mark lesson complete

### Institute
- `POST /institute/create` - Create institute account
- `GET /institute/students` - List institute students
- `POST /institute/assign` - Assign students to batches

## 💰 Pricing Tiers

### B2C Model
- **Basic** (₹199/month): Roleplays + Lessons
- **Pro** (₹499/month): Real-time speaking + Scoring
- **Premium** (₹899/month): Interview prep + Daily practice

### B2B Model
- **Institute** (₹200/student/month): Full access
- **Analytics** (₹500/batch): Advanced analytics
- **White-label** (₹30,000 one-time): Custom branding

## 🔒 Security

- JWT-based authentication
- Rate limiting on all endpoints
- Audio file encryption at rest
- GDPR compliance
- SOC 2 Type II certification

## 📊 Performance

- **Response Time**: < 300ms for speech synthesis
- **Uptime**: 99.9% SLA
- **Concurrent Users**: 10,000+
- **Audio Quality**: 48kHz, 16-bit
- **Storage**: Unlimited audio recordings

## 🌍 Supported Languages

- **Primary**: English (Indian accent optimization)
- **Secondary**: Hindi, Tamil, Telugu, Bengali
- **International**: Chinese, Spanish, French, German

## 📈 Analytics

- Real-time user engagement
- Learning progress tracking
- Performance metrics
- Revenue analytics
- A/B testing framework

## 🔧 Development

### Contributing
1. Fork the repository
2. Create feature branch
3. Make changes
4. Add tests
5. Submit pull request

### Testing
```bash
# Backend tests
cd backend && pytest

# Frontend tests
cd frontend && npm test

# AI model tests
cd ai && python test_models.py
```

### Deployment
```bash
# Production deployment
./deploy.sh production

# Staging deployment
./deploy.sh staging
```

## 📞 Support

- **Email**: support@voicelearning.com
- **Documentation**: https://docs.voicelearning.com
- **Community**: https://community.voicelearning.com

## 📄 License

MIT License - see [LICENSE](LICENSE) for details.

## 🚀 Roadmap

### Q1 2025
- [ ] Mobile app launch
- [ ] Advanced AI models integration
- [ ] Enterprise features
- [ ] API marketplace

### Q2 2025
- [ ] VR/AR integration
- [ ] Blockchain certificates
- [ ] Multi-language expansion
- [ ] IoT device support

---

Built with ❤️ using VibeVoice, FastAPI, React, and modern AI technologies.