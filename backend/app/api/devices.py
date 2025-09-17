from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from pydantic import BaseModel

from app.database import get_db
from app.models.models import User, Device
from app.api.auth import get_current_user
from app.services.anker_service import AnkerService

router = APIRouter(prefix="/api/devices", tags=["devices"])

# Pydantic models
class DeviceResponse(BaseModel):
    id: int
    device_id: str
    device_name: str
    device_type: str
    device_model: str
    serial_number: str
    site_id: str
    site_name: str
    is_active: bool = True
    
    class Config:
        from_attributes = True

class DeviceInfo(BaseModel):
    device_id: str
    device_name: str
    device_type: str
    device_model: str
    serial_number: str
    site_id: str
    site_name: str
    device_info: dict

# Routes
@router.get("/", response_model=List[DeviceResponse])
async def get_user_devices(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all devices for the current user"""
    devices = db.query(Device).filter(Device.user_id == current_user.id).all()
    return devices

@router.post("/rediscover", response_model=List[DeviceInfo])
async def rediscover_devices(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Rediscover all devices from Anker API"""
    anker_service = AnkerService()
    
    # Decrypt password
    password = anker_service.decrypt_password(current_user.anker_password_encrypted)
    
    # Authenticate and get devices
    auth_result = await anker_service.authenticate_user(
        current_user.anker_email,
        password,
        current_user.anker_country
    )
    
    if not auth_result["success"]:
        raise HTTPException(
            status_code=400,
            detail=f"Failed to authenticate with Anker API: {auth_result.get('error', 'Unknown error')}"
        )
    
    # Get discovered devices
    discovered_devices = auth_result["devices"]
    
    # Update existing devices or add new ones
    existing_device_ids = {d.device_id for d in db.query(Device).filter(Device.user_id == current_user.id).all()}
    
    for device_info in discovered_devices:
        if device_info["device_id"] not in existing_device_ids:
            # Add new device
            device = Device(
                user_id=current_user.id,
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
        else:
            # Update existing device
            device = db.query(Device).filter(
                Device.user_id == current_user.id,
                Device.device_id == device_info["device_id"]
            ).first()
            if device:
                device.device_name = device_info["device_name"]
                device.device_type = device_info["device_type"]
                device.device_model = device_info["device_model"]
                device.site_name = device_info["site_name"]
                device.device_info = device_info["device_info"]
    
    db.commit()
    
    return [
        DeviceInfo(
            device_id=d["device_id"],
            device_name=d["device_name"],
            device_type=d["device_type"],
            device_model=d["device_model"],
            serial_number=d["serial_number"],
            site_id=d["site_id"],
            site_name=d["site_name"],
            device_info=d["device_info"]
        )
        for d in discovered_devices
    ]

@router.get("/{device_id}", response_model=DeviceResponse)
async def get_device_details(
    device_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get details for a specific device"""
    device = db.query(Device).filter(
        Device.user_id == current_user.id,
        Device.device_id == device_id
    ).first()
    
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    
    return device
