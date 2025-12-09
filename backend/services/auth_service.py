"""
Authentication service
"""
from datetime import datetime, timedelta
from typing import Optional, Union
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from sqlalchemy import and_

from ..core.config import settings
from ..models.database import User, Institute
from ..schemas.auth import UserLogin, UserRegister

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class AuthService:
    """Authentication service for user management"""
    
    def __init__(self):
        self.secret_key = settings.SECRET_KEY
        self.algorithm = "HS256"
        self.access_token_expire_minutes = settings.ACCESS_TOKEN_EXPIRE_MINUTES
    
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verify password against hash"""
        return pwd_context.verify(plain_password, hashed_password)
    
    def get_password_hash(self, password: str) -> str:
        """Generate password hash"""
        return pwd_context.hash(password)
    
    def create_access_token(self, user_id: str, expires_delta: Optional[timedelta] = None) -> str:
        """Create JWT access token"""
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=self.access_token_expire_minutes)
        
        to_encode = {
            "exp": expire,
            "sub": str(user_id),
            "type": "access"
        }
        
        encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
        return encoded_jwt
    
    def verify_token(self, token: str) -> Optional[str]:
        """Verify and decode JWT token"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            user_id: str = payload.get("sub")
            token_type: str = payload.get("type")
            
            if user_id is None or token_type != "access":
                return None
            
            return user_id
        except JWTError:
            return None
    
    async def register_user(self, user_data: UserRegister, db: Session) -> User:
        """Register new user"""
        # Check if user already exists
        existing_user = db.query(User).filter(User.email == user_data.email).first()
        if existing_user:
            raise ValueError("User with this email already exists")
        
        # Create new user
        hashed_password = self.get_password_hash(user_data.password)
        user = User(
            email=user_data.email,
            full_name=user_data.full_name,
            hashed_password=hashed_password,
            role=user_data.role,
            subscription_tier=user_data.subscription_tier,
            created_at=datetime.utcnow()
        )
        
        db.add(user)
        db.commit()
        db.refresh(user)
        
        return user
    
    async def authenticate_user(self, email: str, password: str, db: Session) -> Optional[User]:
        """Authenticate user credentials"""
        user = db.query(User).filter(User.email == email).first()
        
        if not user or not self.verify_password(password, user.hashed_password):
            return None
        
        # Update last login
        user.last_login = datetime.utcnow()
        db.commit()
        
        return user
    
    async def request_password_reset(self, email: str, db: Session) -> bool:
        """Request password reset"""
        user = db.query(User).filter(User.email == email).first()
        
        if not user:
            return False
        
        # Generate reset token (in production, send via email)
        reset_token = self.create_access_token(
            user.id, 
            expires_delta=timedelta(hours=1)
        )
        
        # Store reset token (you might want to store this in a separate table)
        # For now, we'll just return the token
        return True
    
    async def reset_password(self, token: str, new_password: str, db: Session) -> bool:
        """Reset password using reset token"""
        user_id = self.verify_token(token)
        
        if not user_id:
            return False
        
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return False
        
        # Update password
        user.hashed_password = self.get_password_hash(new_password)
        db.commit()
        
        return True
    
    async def revoke_token(self, token: str) -> bool:
        """Revoke access token (for logout)"""
        # In production, you might want to store revoked tokens in Redis
        # For now, we'll just return success
        return True