# Anker Solix Monitor Backend

FastAPI backend for monitoring Anker Solix energy systems.

## Setup

1. Install Python 3.9 or higher
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the server:
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
   ```

The API will be available at http://localhost:8001

## API Documentation

Once running, visit:
- http://localhost:8001/docs - Swagger UI
- http://localhost:8001/redoc - ReDoc

## Features

- User registration with Anker account authentication
- Automatic data collection every 30 minutes
- Historical data import (up to 365 days)
- Real-time WebSocket updates
- Daily and monthly energy statistics
- SQLite database for local storage
- Encrypted credential storage
