#!/bin/bash

# Voice-First Language Learning App - Setup Script
# Complete installation and deployment script

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
APP_NAME="Voice Language Learning"
VERSION="1.0.0"
MIN_DOCKER_VERSION="20.10"
MIN_COMPOSE_VERSION="2.0"

# Functions
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

check_command() {
    if ! command -v $1 &> /dev/null; then
        log_error "$1 is required but not installed."
        exit 1
    fi
}

check_version() {
    local version=$1
    local min_version=$2
    local tool=$3
    
    if [ "$(printf '%s\n' "$min_version" "$version" | sort -V | head -n1)" != "$min_version" ]; then
        log_error "$tool version $version is too old. Minimum required version is $min_version"
        exit 1
    fi
}

check_system_requirements() {
    log_info "Checking system requirements..."
    
    # Check OS
    if [[ "$OSTYPE" != "linux-gnu"* && "$OSTYPE" != "darwin"* ]]; then
        log_error "This script supports Linux and macOS only"
        exit 1
    fi
    
    # Check Docker
    if command -v docker &> /dev/null; then
        local docker_version=$(docker --version | grep -oP '\d+\.\d+' | head -1)
        check_version "$docker_version" "$MIN_DOCKER_VERSION" "Docker"
        log_success "Docker $docker_version is installed"
    else
        log_error "Docker is not installed. Please install Docker first."
        exit 1
    fi
    
    # Check Docker Compose
    if command -v docker-compose &> /dev/null; then
        local compose_version=$(docker-compose --version | grep -oP '\d+\.\d+' | head -1)
        check_version "$compose_version" "$MIN_COMPOSE_VERSION" "Docker Compose"
        log_success "Docker Compose $compose_version is installed"
    else
        log_error "Docker Compose is not installed. Please install Docker Compose first."
        exit 1
    fi
    
    # Check available disk space (minimum 10GB)
    local available_space=$(df -BG . | awk 'NR==2 {print $4}' | sed 's/G//')
    if [ "$available_space" -lt 10 ]; then
        log_warning "Less than 10GB disk space available. You might need more space for models and audio files."
    fi
    
    # Check available memory (minimum 4GB)
    local available_memory=$(free -g | awk 'NR==2{print $2}')
    if [ "$available_memory" -lt 4 ]; then
        log_warning "Less than 4GB RAM available. Performance might be affected."
    fi
}

setup_environment() {
    log_info "Setting up environment configuration..."
    
    # Create environment file
    cat > .env << EOF
# Database Configuration
DB_PASSWORD=voice_learning_secure_2025

# Redis Configuration  
REDIS_PASSWORD=redis_secure_2025

# Security
SECRET_KEY=your-super-secret-key-change-in-production-$(date +%s)

# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_ORG_ID=your_openai_org_id_here

# Azure Speech Services
AZURE_SPEECH_KEY=your_azure_speech_key_here
AZURE_SPEECH_REGION=eastus

# AWS Configuration
AWS_ACCESS_KEY_ID=your_aws_access_key_here
AWS_SECRET_ACCESS_KEY=your_aws_secret_key_here
AWS_S3_BUCKET=voice-learning-audio
AWS_REGION=us-east-1

# MinIO Configuration
MINIO_ROOT_USER=minioadmin
MINIO_ROOT_PASSWORD=minioadmin123

# Grafana Configuration
GRAFANA_PASSWORD=admin123

# Application URLs
REACT_APP_API_URL=http://localhost:8000
REACT_APP_WS_URL=ws://localhost:8000

# Logging Level
LOG_LEVEL=INFO
EOF

    log_success "Environment file created: .env"
    log_warning "Please edit .env file with your actual API keys and configuration"
}

install_dependencies() {
    log_info "Installing system dependencies..."
    
    # Update package lists
    if command -v apt-get &> /dev/null; then
        sudo apt-get update -qq
        sudo apt-get install -y -qq curl wget git build-essential
    elif command -v yum &> /dev/null; then
        sudo yum update -y -q
        sudo yum install -y -q curl wget git gcc gcc-c++ make
    elif command -v brew &> /dev/null; then
        brew update
        brew install curl wget git
    fi
    
    log_success "System dependencies installed"
}

setup_vibevoice_models() {
    log_info "Setting up VibeVoice models..."
    
    # Create models directory
    mkdir -p infrastructure/docker/models
    
    # Download VibeVoice model (if available)
    if [ ! -f "infrastructure/docker/models/vibevoice_realtime_0.5b.pt" ]; then
        log_info "Downloading VibeVoice model..."
        # This would be the actual download command
        # wget -O infrastructure/docker/models/vibevoice_realtime_0.5b.pt \
        #     "https://huggingface.co/microsoft/VibeVoice-Realtime-0.5B/resolve/main/pytorch_model.bin"
        
        log_warning "Please manually download VibeVoice model to infrastructure/docker/models/"
    else
        log_success "VibeVoice model found"
    fi
}

build_and_start() {
    log_info "Building and starting services..."
    
    # Build images
    log_info "Building Docker images..."
    docker-compose -f infrastructure/docker/docker-compose.yml build --no-cache
    
    # Start services
    log_info "Starting services..."
    docker-compose -f infrastructure/docker/docker-compose.yml up -d
    
    # Wait for services to be ready
    log_info "Waiting for services to be ready..."
    sleep 30
    
    # Check service health
    check_service_health
}

check_service_health() {
    log_info "Checking service health..."
    
    local services=("postgres:5432" "redis:6379" "backend:8000" "frontend:80")
    local healthy_services=0
    
    for service in "${services[@]}"; do
        local name=$(echo $service | cut -d: -f1)
        local port=$(echo $service | cut -d: -f2)
        
        if nc -z localhost $port 2>/dev/null; then
            log_success "$name service is running on port $port"
            ((healthy_services++))
        else
            log_error "$name service is not responding on port $port"
        fi
    done
    
    if [ $healthy_services -eq ${#services[@]} ]; then
        log_success "All services are healthy!"
        show_access_info
    else
        log_warning "Some services may not be ready yet. Check logs with: docker-compose logs"
    fi
}

show_access_info() {
    echo ""
    echo "=========================================="
    echo -e "${GREEN}🎉 $APP_NAME is now running!${NC}"
    echo "=========================================="
    echo ""
    echo -e "${BLUE}Web Application:${NC} http://localhost:3000"
    echo -e "${BLUE}API Documentation:${NC} http://localhost:8000/docs"
    echo -e "${BLUE}Mobile API:${NC} http://localhost:8080"
    echo -e "${BLUE}Monitoring:${NC}"
    echo "  - Grafana: http://localhost:3001 (admin/admin123)"
    echo "  - Prometheus: http://localhost:9090"
    echo "  - Kibana: http://localhost:5601"
    echo ""
    echo -e "${YELLOW}Default Users:${NC}"
    echo "  - Student: student@example.com / password123"
    echo "  - Teacher: teacher@example.com / password123"
    echo "  - Institute Admin: admin@example.com / password123"
    echo ""
    echo -e "${YELLOW}Useful Commands:${NC}"
    echo "  - View logs: docker-compose logs -f"
    echo "  - Stop services: docker-compose down"
    echo "  - Restart: docker-compose restart"
    echo "  - Access shell: docker-compose exec backend bash"
    echo ""
    echo -e "${RED}⚠️  Don't forget to:${NC}"
    echo "  1. Update API keys in .env file"
    echo "  2. Configure SSL certificates for production"
    echo "  3. Set up proper backup strategy"
    echo "  4. Configure monitoring alerts"
    echo ""
}

setup_development() {
    log_info "Setting up development environment..."
    
    # Install Python dependencies
    if [ -f "backend/requirements.txt" ]; then
        log_info "Installing Python dependencies..."
        cd backend
        python3 -m pip install --user -r requirements.txt
        cd ..
    fi
    
    # Install Node.js dependencies
    if [ -f "frontend/package.json" ]; then
        log_info "Installing Node.js dependencies..."
        cd frontend
        npm install
        cd ..
    fi
    
    # Setup mobile app
    if [ -f "mobile/package.json" ]; then
        log_info "Installing React Native dependencies..."
        cd mobile
        npm install
        cd ..
    fi
    
    log_success "Development environment setup complete"
}

backup_data() {
    log_info "Creating backup of existing data..."
    
    local backup_dir="backups/$(date +%Y%m%d_%H%M%S)"
    mkdir -p $backup_dir
    
    # Backup database
    if docker-compose -f infrastructure/docker/docker-compose.yml exec -T postgres pg_dump -U voice_user voice_learning > $backup_dir/database.sql; then
        log_success "Database backed up"
    else
        log_warning "Database backup failed"
    fi
    
    # Backup audio files
    if [ -d "audio_storage" ]; then
        cp -r audio_storage $backup_dir/
        log_success "Audio files backed up"
    fi
    
    log_success "Backup created in $backup_dir"
}

restore_data() {
    local backup_file=$1
    
    if [ ! -f "$backup_file" ]; then
        log_error "Backup file not found: $backup_file"
        exit 1
    fi
    
    log_info "Restoring data from backup: $backup_file"
    
    # Stop services
    docker-compose -f infrastructure/docker/docker-compose.yml down
    
    # Restore database
    docker-compose -f infrastructure/docker/docker-compose.yml up -d postgres
    sleep 10
    
    docker-compose -f infrastructure/docker/docker-compose.yml exec -T postgres psql -U voice_user voice_learning < $backup_file
    
    # Start other services
    docker-compose -f infrastructure/docker/docker-compose.yml up -d
    
    log_success "Data restored successfully"
}

cleanup() {
    log_info "Cleaning up old containers and images..."
    
    # Remove stopped containers
    docker container prune -f
    
    # Remove unused images
    docker image prune -f
    
    # Remove unused volumes
    docker volume prune -f
    
    # Remove unused networks
    docker network prune -f
    
    log_success "Cleanup complete"
}

show_logs() {
    local service=$1
    
    if [ -n "$service" ]; then
        docker-compose -f infrastructure/docker/docker-compose.yml logs -f $service
    else
        docker-compose -f infrastructure/docker/docker-compose.yml logs -f
    fi
}

stop_services() {
    log_info "Stopping all services..."
    docker-compose -f infrastructure/docker/docker-compose.yml down
    log_success "All services stopped"
}

show_help() {
    echo "Voice-First Language Learning App Setup Script"
    echo ""
    echo "Usage: $0 [COMMAND]"
    echo ""
    echo "Commands:"
    echo "  install           Complete installation (recommended for first-time setup)"
    echo "  development       Setup development environment"
    echo "  start             Start all services"
    echo "  stop              Stop all services"
    echo "  restart           Restart all services"
    echo "  logs [service]    Show logs (optionally for specific service)"
    echo "  status            Show service status"
    echo "  backup            Create backup of current data"
    echo "  restore <file>    Restore from backup file"
    echo "  cleanup           Clean up Docker resources"
    echo "  health            Check service health"
    echo "  help              Show this help message"
    echo ""
    echo "Examples:"
    echo "  $0 install                    # Full installation"
    echo "  $0 development                # Development setup"
    echo "  $0 logs backend              # Show backend logs"
    echo "  $0 backup                    # Create backup"
    echo "  $0 restore backups/db.sql    # Restore from backup"
}

# Main script logic
case "${1:-install}" in
    "install")
        log_info "Starting complete installation of $APP_NAME v$VERSION"
        check_system_requirements
        install_dependencies
        setup_environment
        setup_vibevoice_models
        build_and_start
        log_success "Installation completed successfully!"
        ;;
    "development")
        check_system_requirements
        setup_environment
        setup_development
        log_success "Development environment ready!"
        ;;
    "start")
        docker-compose -f infrastructure/docker/docker-compose.yml up -d
        check_service_health
        ;;
    "stop")
        stop_services
        ;;
    "restart")
        docker-compose -f infrastructure/docker/docker-compose.yml restart
        check_service_health
        ;;
    "logs")
        show_logs $2
        ;;
    "status")
        docker-compose -f infrastructure/docker/docker-compose.yml ps
        ;;
    "backup")
        backup_data
        ;;
    "restore")
        if [ -z "$2" ]; then
            log_error "Please specify backup file"
            exit 1
        fi
        restore_data $2
        ;;
    "cleanup")
        cleanup
        ;;
    "health")
        check_service_health
        ;;
    "help"|"-h"|"--help")
        show_help
        ;;
    *)
        log_error "Unknown command: $1"
        show_help
        exit 1
        ;;
esac
