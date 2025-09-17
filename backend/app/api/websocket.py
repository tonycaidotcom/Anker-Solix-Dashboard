from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, Query
from sqlalchemy.orm import Session
from jose import jwt, JWTError
import json

from app.database import get_db
from app.models.models import User
from app.services.websocket_service import ws_manager
from app.api.auth import SECRET_KEY, ALGORITHM

router = APIRouter(prefix="/api", tags=["websocket"])

async def get_current_user_ws(token: str, db: Session) -> User:
    """Get current user from WebSocket token"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            return None
    except JWTError:
        return None
    
    user = db.query(User).filter(User.username == username).first()
    return user

@router.websocket("/ws")
async def websocket_endpoint(
    websocket: WebSocket,
    token: str = Query(...),
    db: Session = Depends(get_db)
):
    """WebSocket endpoint for real-time updates"""
    # Authenticate user
    user = await get_current_user_ws(token, db)
    if not user:
        await websocket.close(code=4001, reason="Unauthorized")
        return
    
    # Connect
    await ws_manager.connect(websocket, user.id)
    
    try:
        # Send initial connection success message
        await websocket.send_json({
            "type": "connection",
            "status": "connected",
            "message": f"Connected as {user.username}"
        })
        
        # Keep connection alive and handle messages
        while True:
            data = await websocket.receive_text()
            
            # Parse message
            try:
                message = json.loads(data)
                message_type = message.get("type")
                
                if message_type == "ping":
                    # Respond to ping
                    await websocket.send_json({"type": "pong"})
                
                elif message_type == "request_update":
                    # Client requesting immediate update
                    await websocket.send_json({
                        "type": "update_requested",
                        "message": "Update requested, will be sent when available"
                    })
                
            except json.JSONDecodeError:
                await websocket.send_json({
                    "type": "error",
                    "message": "Invalid message format"
                })
                
    except WebSocketDisconnect:
        await ws_manager.disconnect(websocket, user.id)
        print(f"WebSocket disconnected for user {user.username}")
    except Exception as e:
        print(f"WebSocket error: {str(e)}")
        await ws_manager.disconnect(websocket, user.id)
