from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime, timedelta
from jose import JWTError, jwt
from passlib.context import CryptContext

from app.database import get_db
from app.models.models import User, Device
from app.services.anker_service import AnkerService
from app.services.scheduler_service import scheduler_service

# Configuration
SECRET_KEY = "your-secret-key-here-change-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 43200  # 30 days

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Security
security = HTTPBearer()

# Router
router = APIRouter(prefix="/api/auth", tags=["authentication"])

# Pydantic models
class UserCreate(BaseModel):
    username: str
    anker_email: EmailStr
    anker_password: str
    anker_country: str

class UserLogin(BaseModel):
    username: str

class Token(BaseModel):
    access_token: str
    token_type: str
    user: dict

# Helper functions
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    user = db.query(User).filter(User.username == username).first()
    if user is None:
        raise credentials_exception
    return user

# Routes
@router.post("/register", response_model=Token)
async def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """Register a new user and authenticate with Anker API"""
    
    print(f"Registration attempt for username: {user_data.username}")
    
    # Check if username already exists
    existing_user = db.query(User).filter(User.username == user_data.username).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )
    
    # Initialize Anker service
    anker_service = AnkerService()
    
    print(f"Authenticating with Anker API for email: {user_data.anker_email}")
    
    # Authenticate with Anker API
    auth_result = await anker_service.authenticate_user(
        user_data.anker_email,
        user_data.anker_password,
        user_data.anker_country
    )
    
    print(f"Anker API auth result: {auth_result}")
    
    if not auth_result["success"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to authenticate with Anker API: {auth_result.get('error', 'Unknown error')}"
        )
    
    # Create user
    encrypted_password = anker_service.encrypt_password(user_data.anker_password)
    new_user = User(
        username=user_data.username,
        anker_email=user_data.anker_email,
        anker_password_encrypted=encrypted_password,
        anker_country=user_data.anker_country
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    # Add devices
    for device_info in auth_result["devices"]:
        device = Device(
            user_id=new_user.id,
            device_id=device_info["device_id"],
            device_name=device_info["device_name"],
            device_type=device_info["device_type"],
            device_model=device_info["device_model"],
            serial_number=device_info["serial_number"],
            site_id=device_info["site_id"],
            site_name=device_info["site_name"],
            device_info=device_info["device_info"]
        )
        db.add(device)
    
    db.commit()
    
    # Import historical data in background
    import asyncio
    asyncio.create_task(anker_service.import_historical_data(new_user, db, days_back=365))
    
    # Trigger immediate data collection
    asyncio.create_task(scheduler_service.trigger_immediate_collection(new_user.id))
    
    # Create access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": new_user.username}, expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": new_user.id,
            "username": new_user.username,
            "anker_email": new_user.anker_email,
            "anker_country": new_user.anker_country
        }
    }

@router.post("/login", response_model=Token)
async def login(user_data: UserLogin, db: Session = Depends(get_db)):
    """Login with username"""
    
    user = db.query(User).filter(User.username == user_data.username).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username"
        )
    
    # Create access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    
    # Get user devices
    devices = db.query(Device).filter(Device.user_id == user.id).all()
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "username": user.username,
            "anker_email": user.anker_email,
            "anker_country": user.anker_country,
            "devices": [
                {
                    "id": device.id,
                    "device_id": device.device_id,
                    "device_name": device.device_name,
                    "device_type": device.device_type,
                    "device_model": device.device_model,
                    "site_name": device.site_name
                }
                for device in devices
            ]
        }
    }
