# Voice-First Language Learning App - Deployment Guide

## Table of Contents
1. [Overview](#overview)
2. [Prerequisites](#prerequisites)
3. [Quick Start](#quick-start)
4. [Production Deployment](#production-deployment)
5. [Cloud Deployment Options](#cloud-deployment-options)
6. [Configuration](#configuration)
7. [Monitoring & Logging](#monitoring--logging)
8. [Scaling](#scaling)
9. [Security](#security)
10. [Troubleshooting](#troubleshooting)

---

## Overview

This guide provides comprehensive instructions for deploying the Voice-First Language Learning App in various environments, from local development to production cloud deployments.

### Architecture Overview
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │    Mobile       │    │     Web         │
│   (React)       │    │   (React        │    │   (Static)      │
│   Port: 3000    │    │    Native)      │    │   Port: 80/443  │
└─────────┬───────┘    └─────────┬───────┘    └─────────┬───────┘
          │                      │                      │
          └──────────────┬───────────────────┬─────────┘
                         │                   │
              ┌─────────────────┐  ┌─────────────────┐
              │   Load Balancer │  │   CDN/WAF       │
              │   (Nginx)       │  │   (CloudFlare)  │
              └─────────┬───────┘  └─────────┬───────┘
                        │                    │
              ┌─────────────────┐  ┌─────────────────┐
              │   Backend API   │  │  WebSocket      │
              │   (FastAPI)     │  │  (Real-time)    │
              │   Port: 8000    │  │  Port: 8080     │
              └─────────┬───────┘  └─────────┬───────┘
                        │                    │
              ┌─────────────────┐  ┌─────────────────┐
              │   AI Services   │  │  Background     │
              │   (VibeVoice,   │  │  Tasks          │
              │    Whisper,     │  │  (Celery)       │
              │    GPT-4)       │  │                 │
              └─────────────────┘  └─────────────────┘
                        │
              ┌─────────────────┐  ┌─────────────────┐
              │   Database      │  │   Cache         │
              │   (PostgreSQL)  │  │   (Redis)       │
              │   Port: 5432    │  │   Port: 6379    │
              └─────────────────┘  └─────────────────┘
```

---

## Prerequisites

### System Requirements
- **CPU**: 4+ cores (8+ recommended for production)
- **RAM**: 8GB minimum (16GB+ recommended)
- **Storage**: 100GB+ SSD (500GB+ for production with audio storage)
- **Network**: 1Gbps+ bandwidth
- **OS**: Linux (Ubuntu 20.04+ / CentOS 8+) or macOS

### Required Software
- **Docker**: 20.10+ with Docker Compose v2+
- **Git**: Latest version
- **curl/wget**: For downloading dependencies
- **SSL Certificate**: For HTTPS (Let's Encrypt recommended)

### API Keys & Services
- **OpenAI API Key**: For GPT-4 conversations
- **Azure Speech Services**: For speech recognition
- **AWS S3**: For audio file storage (or MinIO for self-hosted)
- **VibeVoice Models**: Microsoft VibeVoice pre-trained models

---

## Quick Start

### 1. Clone Repository
```bash
git clone https://github.com/your-org/voice-language-learning-app.git
cd voice-language-learning-app
```

### 2. Run Setup Script
```bash
chmod +x scripts/setup.sh
./scripts/setup.sh install
```

This will:
- Check system requirements
- Install dependencies
- Set up environment configuration
- Download AI models
- Build and start all services

### 3. Access Application
- **Web App**: http://localhost:3000
- **API Docs**: http://localhost:8000/docs
- **Mobile API**: http://localhost:8080

---

## Production Deployment

### 1. Environment Setup

#### Create Production Environment File
```bash
cp .env.example .env.production
```

#### Configure Production Settings
```env
# Security
SECRET_KEY=your-super-secure-production-secret-key-256-bits
DEBUG=false
ALLOWED_HOSTS=yourdomain.com,api.yourdomain.com

# Database
DATABASE_URL=postgresql://voice_user:secure_password@postgres:5432/voice_learning_production

# Redis
REDIS_PASSWORD=redis-super-secure-password-2025

# OpenAI
OPENAI_API_KEY=sk-your-openai-api-key
OPENAI_ORG_ID=org-your-organization-id

# Azure Speech
AZURE_SPEECH_KEY=your-azure-speech-key
AZURE_SPEECH_REGION=eastus

# AWS S3
AWS_ACCESS_KEY_ID=your-aws-access-key
AWS_SECRET_ACCESS_KEY=your-aws-secret-key
AWS_S3_BUCKET=voice-learning-production-audio
AWS_REGION=us-east-1

# SSL
SSL_CERT_PATH=/etc/ssl/certs/yourdomain.crt
SSL_KEY_PATH=/etc/ssl/private/yourdomain.key

# Monitoring
SENTRY_DSN=https://your-sentry-dsn@sentry.io/project-id
PROMETHEUS_ENABLED=true
```

### 2. SSL Certificate Setup

#### Using Let's Encrypt (Recommended)
```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx

# Obtain certificate
sudo certbot --nginx -d yourdomain.com -d api.yourdomain.com

# Auto-renewal
sudo crontab -e
# Add: 0 12 * * * /usr/bin/certbot renew --quiet
```

#### Manual SSL Setup
```bash
# Generate self-signed certificate (development only)
mkdir -p infrastructure/docker/ssl
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout infrastructure/docker/ssl/yourdomain.key \
  -out infrastructure/docker/ssl/yourdomain.crt \
  -subj "/C=US/ST=State/L=City/O=Organization/CN=yourdomain.com"
```

### 3. Production Deployment

#### Using Docker Compose
```bash
# Load production environment
export $(cat .env.production | xargs)

# Build and start services
docker-compose -f infrastructure/docker/docker-compose.yml --env-file .env.production up -d

# Check service health
./scripts/setup.sh health
```

#### Using Docker Swarm
```bash
# Initialize swarm
docker swarm init

# Deploy stack
docker stack deploy -c infrastructure/docker/docker-compose.yml voice-learning

# Scale services
docker service scale voice-learning_backend=3
docker service scale voice-learning_celery-worker=2
```

### 4. Nginx Configuration

#### Production Nginx Config (`infrastructure/docker/nginx.conf`)
```nginx
events {
    worker_connections 1024;
}

http {
    upstream backend {
        server backend:8000;
        server backend:8001;
        server backend:8002;
    }

    upstream mobile_api {
        server mobile-proxy:80;
    }

    # Rate limiting
    limit_req_zone $binary_remote_addr zone=api:10m rate=10r/s;
    limit_req_zone $binary_remote_addr zone=auth:10m rate=5r/s;

    # SSL configuration
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512;
    ssl_prefer_server_ciphers off;
    ssl_session_cache shared:SSL:10m;
    ssl_session_timeout 10m;

    # Security headers
    add_header X-Frame-Options DENY;
    add_header X-Content-Type-Options nosniff;
    add_header X-XSS-Protection "1; mode=block";
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;

    # Gzip compression
    gzip on;
    gzip_vary on;
    gzip_min_length 1024;
    gzip_types text/plain text/css application/json application/javascript text/xml application/xml application/xml+rss text/javascript;

    # Main server block
    server {
        listen 80;
        server_name yourdomain.com;
        return 301 https://$server_name$request_uri;
    }

    server {
        listen 443 ssl http2;
        server_name yourdomain.com;

        ssl_certificate /etc/nginx/ssl/yourdomain.crt;
        ssl_certificate_key /etc/nginx/ssl/yourdomain.key;

        # Frontend (React app)
        location / {
            proxy_pass http://frontend:80;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }

        # Backend API
        location /api/ {
            limit_req zone=api burst=20 nodelay;
            proxy_pass http://backend;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            
            # WebSocket support
            proxy_http_version 1.1;
            proxy_set_header Upgrade $http_upgrade;
            proxy_set_header Connection "upgrade";
        }

        # Authentication endpoints (stricter rate limiting)
        location /auth/ {
            limit_req zone=auth burst=10 nodelay;
            proxy_pass http://backend;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }

        # WebSocket connections
        location /ws/ {
            proxy_pass http://backend;
            proxy_http_version 1.1;
            proxy_set_header Upgrade $http_upgrade;
            proxy_set_header Connection "upgrade";
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }

        # API documentation
        location /docs {
            proxy_pass http://backend;
            proxy_set_header Host $host;
        }

        # Health check
        location /health {
            access_log off;
            return 200 "healthy\n";
            add_header Content-Type text/plain;
        }
    }

    # Mobile API subdomain
    server {
        listen 443 ssl http2;
        server_name api.yourdomain.com;

        ssl_certificate /etc/nginx/ssl/yourdomain.crt;
        ssl_certificate_key /etc/nginx/ssl/yourdomain.key;

        location / {
            limit_req zone=api burst=20 nodelay;
            proxy_pass http://mobile_api;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }
    }
}
```

---

## Cloud Deployment Options

### AWS Deployment

#### Using ECS with Fargate
```bash
# Create ECS cluster
aws ecs create-cluster --cluster-name voice-learning-prod

# Build and push images
docker build -t voice-learning-backend ./backend
docker tag voice-learning-backend:latest 123456789.dkr.ecr.us-east-1.amazonaws.com/voice-learning-backend:latest
docker push 123456789.dkr.ecr.us-east-1.amazonaws.com/voice-learning-backend:latest

# Create task definition
aws ecs register-task-definition --cli-input-json file://infrastructure/aws/task-definition.json

# Create service
aws ecs create-service \
  --cluster voice-learning-prod \
  --service-name voice-learning-api \
  --task-definition voice-learning-backend:1 \
  --desired-count 3 \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[subnet-12345],securityGroups=[sg-12345],assignPublicIp=ENABLED}"
```

#### Using EKS
```bash
# Create EKS cluster
eksctl create cluster \
  --name voice-learning-prod \
  --version 1.28 \
  --region us-east-1 \
  --nodegroup-name standard-workers \
  --node-type t3.large \
  --nodes 3 \
  --nodes-min 2 \
  --nodes-max 10 \
  --managed

# Deploy with Helm
helm repo add voice-learning https://charts.voicelearning.com
helm install voice-learning voice-learning/voice-learning-app \
  --namespace voice-learning \
  --create-namespace \
  --values infrastructure/aws/values-production.yaml
```

### Google Cloud Platform (GCP)

#### Using Cloud Run
```bash
# Build and deploy backend
gcloud run deploy voice-learning-api \
  --image gcr.io/your-project/voice-learning-backend \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --port 8000 \
  --memory 2Gi \
  --cpu 2 \
  --set-env-vars "DATABASE_URL=postgresql://..." \
  --set-secrets "OPENAI_API_KEY=openai-key:latest"

# Build and deploy frontend
gcloud run deploy voice-learning-frontend \
  --image gcr.io/your-project/voice-learning-frontend \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --port 80 \
  --memory 1Gi \
  --cpu 1
```

### Azure Deployment

#### Using Container Instances
```bash
# Create resource group
az group create --name voice-learning-rg --location eastus

# Create container group
az container create \
  --resource-group voice-learning-rg \
  --name voice-learning-app \
  --image your-registry.azurecr.io/voice-learning:latest \
  --cpu 2 \
  --memory 4 \
  --ports 80 8000 \
  --environment-variables \
    DATABASE_URL="postgresql://..." \
    REDIS_PASSWORD="..." \
    SECRET_KEY="..." \
  --secure-environment-variables \
    OPENAI_API_KEY="sk-..." \
    AZURE_SPEECH_KEY="..."
```

---

## Configuration

### Environment Variables

#### Required Variables
```env
# Core Application
SECRET_KEY=your-secret-key
DEBUG=false
ALLOWED_HOSTS=yourdomain.com

# Database
DATABASE_URL=postgresql://user:password@host:port/database

# Redis
REDIS_URL=redis://:password@host:port/db
REDIS_PASSWORD=redis-password

# AI Services
OPENAI_API_KEY=sk-your-key
OPENAI_ORG_ID=org-your-id
AZURE_SPEECH_KEY=your-azure-key
AZURE_SPEECH_REGION=eastus

# Storage
AWS_ACCESS_KEY_ID=your-access-key
AWS_SECRET_ACCESS_KEY=your-secret-key
AWS_S3_BUCKET=your-bucket
AWS_REGION=us-east-1
```

#### Optional Variables
```env
# Monitoring
SENTRY_DSN=https://your-sentry-dsn
PROMETHEUS_ENABLED=true
GRAFANA_PASSWORD=admin123

# Email
SMTP_HOST=smtp.your-provider.com
SMTP_PORT=587
SMTP_USER=your-email@domain.com
SMTP_PASSWORD=your-password
EMAILS_FROM_EMAIL=noreply@yourdomain.com

# Payment
STRIPE_PUBLISHABLE_KEY=pk_live_...
STRIPE_SECRET_KEY=sk_live_...
```

### Model Configuration

#### VibeVoice Setup
```bash
# Download models
mkdir -p infrastructure/docker/models
wget -O infrastructure/docker/models/vibevoice_realtime_0.5b.pt \
    "https://huggingface.co/microsoft/VibeVoice-Realtime-0.5B/resolve/main/pytorch_model.bin"

# Download voice profiles
wget -O infrastructure/docker/models/voice_profiles.json \
    "https://huggingface.co/microsoft/VibeVoice-Realtime-0.5B/resolve/main/voice_profiles.json"
```

#### Whisper Model
```python
# The app automatically downloads the appropriate Whisper model based on settings
# Configuration in backend/core/config.py
WHISPER_MODEL_SIZE=large-v3  # tiny, base, small, medium, large, large-v2, large-v3
WHISPER_DEVICE=cuda  # cuda, cpu
```

---

## Monitoring & Logging

### Prometheus Configuration

#### Prometheus Setup (`infrastructure/docker/prometheus.yml`)
```yaml
global:
  scrape_interval: 15s
  evaluation_interval: 15s

rule_files:
  - "alert_rules.yml"

alerting:
  alertmanagers:
    - static_configs:
        - targets:
          - alertmanager:9093

scrape_configs:
  - job_name: 'voice-learning-api'
    static_configs:
      - targets: ['backend:8000']
    metrics_path: '/metrics'
    scrape_interval: 10s

  - job_name: 'redis'
    static_configs:
      - targets: ['redis:6379']

  - job_name: 'postgres'
    static_configs:
      - targets: ['postgres:5432']

  - job_name: 'nginx'
    static_configs:
      - targets: ['nginx:80']
```

#### Alert Rules (`alert_rules.yml`)
```yaml
groups:
- name: voice-learning-alerts
  rules:
  - alert: HighErrorRate
    expr: rate(http_requests_total{status=~"5.."}[5m]) > 0.1
    for: 5m
    labels:
      severity: critical
    annotations:
      summary: "High error rate detected"

  - alert: DatabaseConnectionsHigh
    expr: pg_stat_database_numbackends > 80
    for: 5m
    labels:
      severity: warning
    annotations:
      summary: "High database connection count"

  - alert: RedisMemoryHigh
    expr: redis_memory_used_bytes / redis_memory_max_bytes > 0.9
    for: 5m
    labels:
      severity: warning
    annotations:
      summary: "Redis memory usage is high"
```

### Grafana Dashboards

#### Dashboard JSON
```json
{
  "dashboard": {
    "title": "Voice Learning App",
    "panels": [
      {
        "title": "API Response Time",
        "type": "graph",
        "targets": [
          {
            "expr": "histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m]))",
            "legendFormat": "95th percentile"
          }
        ]
      },
      {
        "title": "Active Users",
        "type": "stat",
        "targets": [
          {
            "expr": "sum(active_users)",
            "legendFormat": "Active Users"
          }
        ]
      }
    ]
  }
}
```

### ELK Stack for Logging

#### Logstash Configuration (`logstash.conf`)
```ruby
input {
  beats {
    port => 5044
  }
}

filter {
  if [fields][service] == "voice-learning-api" {
    grok {
      match => { "message" => "%{TIMESTAMP_ISO8601:timestamp} %{LOGLEVEL:level} %{DATA:logger} - %{GREEDYDATA:message}" }
    }
    
    date {
      match => [ "timestamp", "ISO8601" ]
    }
    
    mutate {
      add_field => { "service" => "api" }
    }
  }
}

output {
  elasticsearch {
    hosts => ["elasticsearch:9200"]
    index => "voice-learning-%{+YYYY.MM.dd}"
  }
}
```

---

## Scaling

### Horizontal Scaling

#### Load Balancer Configuration
```nginx
upstream backend_servers {
    server backend1:8000 weight=1 max_fails=3 fail_timeout=30s;
    server backend2:8000 weight=1 max_fails=3 fail_timeout=30s;
    server backend3:8000 weight=1 max_fails=3 fail_timeout=30s;
}

server {
    listen 80;
    location / {
        proxy_pass http://backend_servers;
        proxy_next_upstream error timeout invalid_header http_500 http_502 http_503;
        proxy_connect_timeout 5s;
        proxy_send_timeout 10s;
        proxy_read_timeout 10s;
    }
}
```

#### Auto-scaling with Docker Swarm
```bash
# Scale based on CPU usage
docker service update --replicas-max-per-node 2 --replicas 6 voice-learning_backend

# Set update configuration
docker service update \
  --update-parallelism 2 \
  --update-delay 30s \
  --update-failure-action rollback \
  voice-learning_backend
```

### Database Scaling

#### Read Replica Setup
```yaml
# PostgreSQL replica configuration
postgresql_replica:
  image: postgres:15-alpine
  environment:
    POSTGRES_MASTER_SERVICE: postgres
    POSTGRES_REPLICA_MODE: slave
  volumes:
    - postgres_replica_data:/var/lib/postgresql/data
  depends_on:
    - postgres
```

#### Connection Pooling
```python
# backend/core/database.py
from sqlalchemy.pool import QueuePool

engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=20,
    max_overflow=30,
    pool_pre_ping=True,
    pool_recycle=3600
)
```

### Caching Strategy

#### Redis Configuration
```conf
# redis.conf
maxmemory 2gb
maxmemory-policy allkeys-lru
save 900 1
save 300 10
save 60 10000
```

#### Application-level Caching
```python
# Cache frequently accessed data
@cache.memoize(timeout=3600)
def get_user_progress(user_id: str):
    return progress_service.get_user_stats(user_id)

# Cache AI model responses
@cache.memoize(timeout=1800)
def generate_roleplay_response(scenario: str, context: str):
    return llm_service.generate_response(scenario, context)
```

---

## Security

### SSL/TLS Configuration

#### Strong SSL Configuration
```nginx
ssl_protocols TLSv1.2 TLSv1.3;
ssl_ciphers ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384;
ssl_prefer_server_ciphers off;
ssl_session_cache shared:SSL:10m;
ssl_session_timeout 10m;
ssl_stapling on;
ssl_stapling_verify on;
```

### API Security

#### Rate Limiting
```python
# backend/core/security.py
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)

@app.post("/api/roleplay/generate")
@limiter.limit("5/hour")
async def generate_roleplay(request: Request, ...):
    # Implementation
```

#### Input Validation
```python
# Pydantic models for validation
from pydantic import BaseModel, validator

class RoleplayRequest(BaseModel):
    scenario: str
    difficulty: str
    
    @validator('scenario')
    def validate_scenario(cls, v):
        valid_scenarios = ['job_interview', 'visa_interview', 'customer_support']
        if v not in valid_scenarios:
            raise ValueError(f'Scenario must be one of: {valid_scenarios}')
        return v
```

### Database Security

#### Connection Security
```python
# Encrypt database connections
DATABASE_URL = "postgresql://user:password@host:5432/db?sslmode=require"

# Use connection pooling with encryption
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    connect_args={"sslmode": "require"}
)
```

#### Backup Encryption
```bash
# Encrypted database backup
pg_dump -h localhost -U voice_user voice_learning | \
gzip | \
gpg --cipher-algo AES256 --compress-algo 1 --s2k-mode 3 \
    --s2k-digest-algo SHA512 --s2k-count 65536 \
    --force-mdc --quiet --no-greeting -c \
    --symmetric --output backup_$(date +%Y%m%d_%H%M%S).sql.gz.gpg
```

### Container Security

#### Dockerfile Security
```dockerfile
# Use non-root user
RUN groupadd -r voiceapp && useradd -r -g voiceapp voiceapp

# Set proper permissions
RUN chown -R voiceapp:voiceapp /app
USER voiceapp

# Security scanning
RUN pip install safety bandit
RUN safety check --json
RUN bandit -r . -f json -o security_report.json
```

#### Docker Compose Security
```yaml
services:
  backend:
    security_opt:
      - no-new-privileges:true
    read_only: true
    tmpfs:
      - /tmp:noexec,nosuid,size=100m
    cap_drop:
      - ALL
    cap_add:
      - NET_BIND_SERVICE
```

---

## Troubleshooting

### Common Issues

#### Service Won't Start
```bash
# Check logs
docker-compose logs backend
docker-compose logs postgres
docker-compose logs redis

# Check port conflicts
netstat -tulpn | grep :8000

# Check disk space
df -h

# Check memory usage
free -h
```

#### Database Connection Issues
```bash
# Test database connection
docker-compose exec postgres psql -U voice_user -d voice_learning -c "SELECT version();"

# Check connection limits
docker-compose exec postgres psql -U voice_user -d voice_learning -c "
  SELECT count(*) FROM pg_stat_activity;
"

# Reset connections if needed
docker-compose restart postgres
```

#### AI Model Loading Issues
```bash
# Check model files
ls -la infrastructure/docker/models/

# Verify model permissions
chmod 644 infrastructure/docker/models/*.pt

# Check available memory
free -h

# Download models if missing
./scripts/download_models.sh
```

#### Audio Processing Issues
```bash
# Check audio file permissions
ls -la audio_storage/

# Test audio conversion
docker-compose exec backend python -c "
  import librosa
  import soundfile as sf
  audio, sr = librosa.load('test.wav')
  sf.write('output.wav', audio, sr)
"

# Check FFmpeg installation
docker-compose exec backend ffmpeg -version
```

### Performance Issues

#### High CPU Usage
```bash
# Check CPU usage by process
top -p $(pgrep -f "voice-learning")

# Check AI model inference time
curl -X POST http://localhost:8000/api/roleplay/generate \
  -H "Content-Type: application/json" \
  -d '{"scenario": "job_interview", "difficulty": "beginner"}' \
  --max-time 30

# Scale AI services
docker service scale voice-learning_ai-worker=2
```

#### High Memory Usage
```bash
# Check memory usage
docker stats

# Clear Redis cache if needed
docker-compose exec redis redis-cli FLUSHALL

# Restart services to clear memory leaks
docker-compose restart backend celery-worker
```

#### Slow Database Queries
```bash
# Enable slow query log
docker-compose exec postgres psql -U voice_user -d voice_learning -c "
  ALTER SYSTEM SET log_min_duration_statement = 1000;
  ALTER SYSTEM SET log_statement = 'all';
  SELECT pg_reload_conf();
"

# Check active queries
docker-compose exec postgres psql -U voice_user -d voice_learning -c "
  SELECT pid, now() - pg_stat_activity.query_start AS duration, query 
  FROM pg_stat_activity 
  WHERE (now() - pg_stat_activity.query_start) > interval '5 minutes';
"
```

### Monitoring and Alerts

#### Health Check Script
```bash
#!/bin/bash
# health_check.sh

# Check if services are responding
check_service() {
    local service=$1
    local url=$2
    
    if curl -f -s "$url" > /dev/null; then
        echo "✓ $service is healthy"
        return 0
    else
        echo "✗ $service is down"
        return 1
    fi
}

# Check all services
errors=0

check_service "Backend API" "http://localhost:8000/health" || errors=$((errors + 1Frontend" "http://localhost:3000" || errors=$((errors + 1))
check_service "Database" "nc -))
check_service "z localhost 543=$((errors + 1))
check_service "Redis" "nc -z localhost 6379" || errors=$((errors +  $errors -eq 0 ]; then
    echo "All services are healthy"
    exit 0
else
    echo "$errors2" || errors1))

if [ service(s) are 1
fi down"
    exit
```

#### Alert Script
```bash
#!/bin/bash
# alert.sh

# Send alert to Slack/Email/PagerDuty
send_alert()="$1"
    local severity="$2"
    
    # Slack webhook
    curl -X POST -H 'Content-type: application/json' \
        --data "{\"text\":\"$severity: $message {
    local message\"}" \
        "$SLACK_WEBHOOK_URL Email alert"
    
    #
    echo "$message" | mail -s "Voice Learning App Alert" "$ALERT_EMAIL"
}

# Check disk space
df -h | awk '$5 > 80 {print is " $5 " on " $1; send "Disk usageHigh disk usage: " $5, "WARNING")}'

# Check memory usage
free | awk 'NR==2{printf "Memory Usage: %.2f%%\n", $3*100/$2}' | awk '{if ($2 > 80) send_alert($1, "WARNING")}'

# Check service health
./health_check.sh || send_alert("Service health check failed",_alert(" "CRITICAL")
```

### Recovery Recovery
```bash
# Stop services
docker-compose down

# Restore from backup
gpg --decrypt backup_20251209_120000.sql.gz.gpg | gunzip | \
docker-compose exec Procedures

#### Databaseql -U voice -T postgres ps
docker-compose up -d
```

#### Full System Recovery
```bash
# Pull latest changes
git pull origin main

# Rebuild images
docker-compose build --no-cache



# Start services_user voice_learning data from backup
./scripts/restore.sh backup_20251209_120000.tar.gz

# Start up -d

# Verify recovery
./scripts/setup.sh health
```

---

## Support and Maintenance

### Regular Maintenance Tasks

#### Daily
- Monitor service health
- Check error logs
- Verify backup completion
- Review performance metrics

#### Weekly
- Update security patches
- Analyze usage patterns
- Clean up old services
docker-compose# Restore certificate expiration

#### Monthly
- Update dependencies
- Performance optimization
- Security audit
- Capacity SSL Getting Help

- ** logs
- Reviewearning.com
- **GitDocumentation**: https://://github.com/your-org/voice-language-learning-app/issues
- **Community**: https://community.voicelearning.com
- **Support Email**: support@voicelearning.com
- **Status Page**: https://status.voicelearning.com

---

*Last planning review

###Hub Issues**: https Updated: December docs.voicel5*
*Version: 1.0.0*
