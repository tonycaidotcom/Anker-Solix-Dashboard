from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import asyncio

from app.database import init_db
from app.api import auth, energy, websocket, devices
from app.services.scheduler_service import scheduler_service

# Lifespan context manager
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("Starting up...")
    
    # Initialize database
    init_db()
    print("Database initialized")
    
    # Start scheduler
    scheduler_service.start()
    print("Scheduler started")
    
    yield
    
    # Shutdown
    print("Shutting down...")
    scheduler_service.stop()

# Create FastAPI app
app = FastAPI(
    title="Anker Solix Monitor",
    description="Monitor and visualize your Anker Solix energy system",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173", "http://127.0.0.1:3000", "http://127.0.0.1:5173"],  # React dev servers
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(energy.router)
app.include_router(websocket.router)
app.include_router(devices.router)

# Root endpoint
@app.get("/")
async def root():
    return {
        "message": "Anker Solix Monitor API",
        "version": "1.0.0",
        "endpoints": {
            "auth": "/api/auth",
            "energy": "/api/energy",
            "websocket": "/api/ws"
        }
    }

# Health check
@app.get("/health")
async def health_check():
    return {"status": "healthy"}

# Debug endpoint
@app.post("/debug/test-register")
async def test_register(data: dict):
    print(f"Received registration data: {data}")
    return {"received": data, "status": "test"}
