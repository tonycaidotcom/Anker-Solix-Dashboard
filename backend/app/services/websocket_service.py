from typing import Dict, Set
from fastapi import WebSocket
import json
import asyncio

class WebSocketManager:
    def __init__(self):
        self.active_connections: Dict[int, Set[WebSocket]] = {}
        self._lock = asyncio.Lock()
    
    async def connect(self, websocket: WebSocket, user_id: int):
        """Accept WebSocket connection and add to active connections"""
        await websocket.accept()
        async with self._lock:
            if user_id not in self.active_connections:
                self.active_connections[user_id] = set()
            self.active_connections[user_id].add(websocket)
    
    async def disconnect(self, websocket: WebSocket, user_id: int):
        """Remove WebSocket from active connections"""
        async with self._lock:
            if user_id in self.active_connections:
                self.active_connections[user_id].discard(websocket)
                if not self.active_connections[user_id]:
                    del self.active_connections[user_id]
    
    async def send_personal_message(self, message: str, websocket: WebSocket):
        """Send message to specific WebSocket"""
        try:
            await websocket.send_text(message)
        except:
            pass
    
    async def send_user_update(self, user_id: int, data: dict):
        """Send update to all connections for a specific user"""
        if user_id in self.active_connections:
            message = json.dumps({
                "type": "data_update",
                "data": data,
                "timestamp": data.get("timestamp", "")
            })
            
            # Send to all connections for this user
            disconnected = []
            for connection in self.active_connections[user_id]:
                try:
                    await connection.send_text(message)
                except:
                    disconnected.append(connection)
            
            # Clean up disconnected connections
            async with self._lock:
                for conn in disconnected:
                    self.active_connections[user_id].discard(conn)
    
    async def broadcast_to_user(self, user_id: int, message: dict):
        """Broadcast message to all connections for a user"""
        if user_id in self.active_connections:
            message_text = json.dumps(message)
            disconnected = []
            
            for connection in self.active_connections[user_id]:
                try:
                    await connection.send_text(message_text)
                except:
                    disconnected.append(connection)
            
            # Clean up disconnected connections
            async with self._lock:
                for conn in disconnected:
                    self.active_connections[user_id].discard(conn)

# Global WebSocket manager instance
ws_manager = WebSocketManager()
