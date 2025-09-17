# Anker Solix Energy Monitor

A comprehensive web application for monitoring your Anker Solix F3800 units and Smart Home Panel. This app captures data from your Anker devices using a third-party API and presents it with beautiful visualizations and real-time updates.

## Features

- 🔐 **Secure Authentication**: Register with your Anker account credentials (stored encrypted)
- 📊 **Real-time Dashboard**: Live power flow visualization with WebSocket updates
- 📈 **Historical Data**: Import up to 365 days of historical data
- 📅 **Daily & Monthly Views**: Detailed energy statistics and trends
- 🔄 **Automatic Data Collection**: Polls data every 30 minutes
- 🌓 **Modern Dark UI**: Beautiful, responsive interface with Material-UI
- 💾 **Local Database**: SQLite database for efficient local storage
- 🔌 **Multi-device Support**: Monitor multiple Anker devices

## Screenshots

### Dashboard
- Real-time power flow from grid, battery, solar, and home consumption
- 24-hour power trend charts
- Battery state of charge visualization
- Power source distribution pie chart

### Energy History
- Daily energy production and consumption bar charts
- Monthly trends with self-sufficiency rates
- Battery charge statistics
- Export/import analysis

## Tech Stack

### Backend
- FastAPI (Python)
- SQLAlchemy with SQLite
- WebSockets for real-time updates
- APScheduler for automated data collection
- Cryptography for secure credential storage

### Frontend
- React with TypeScript
- Material-UI for components
- Recharts for data visualization
- WebSocket client for live updates

## Installation

### Prerequisites
- Python 3.9 or higher
- Node.js 16 or higher (if available)
- Git

### Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd anker-solix-monitor/backend
   ```

2. Create a virtual environment (recommended):
   ```bash
   python -m venv venv
   
   # On Windows:
   venv\Scripts\activate
   
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Run the backend server:
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
   ```

The backend API will be available at http://localhost:8001

### Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd anker-solix-monitor/frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Start the development server:
   ```bash
   npm start
   ```

The frontend will be available at http://localhost:3000

## Usage

1. **Register**: Create an account using your Anker credentials
   - Username: Choose a unique username for this app
   - Anker Email: Your Anker account email
   - Anker Password: Your Anker account password (stored encrypted)
   - Country: Your Anker account country

2. **Dashboard**: View real-time energy data
   - Monitor power flow between grid, battery, solar, and home
   - See current battery state of charge
   - Track 24-hour trends

3. **Energy History**: Analyze historical data
   - Switch between daily and monthly views
   - View energy production, consumption, and self-sufficiency rates
   - Analyze battery performance over time

## API Documentation

Once the backend is running, visit:
- http://localhost:8001/docs - Swagger UI
- http://localhost:8001/redoc - ReDoc

## Data Collection

- The app automatically collects data every 30 minutes
- Historical data (up to 365 days) is imported when you first register
- All data is stored locally in an SQLite database
- Real-time updates are pushed via WebSocket when available

## Security

- Anker credentials are encrypted using Fernet encryption
- Authentication tokens expire after 30 days
- All sensitive data is stored locally
- No data is sent to external servers (except Anker's API)

## Future Enhancements

- Cost calculations based on electricity rates
- Energy usage predictions
- Automated energy optimization suggestions
- Mobile app version
- Export data to CSV/Excel
- Email notifications for specific events

## Troubleshooting

### Backend Issues
- Ensure Python 3.9+ is installed
- Check that all dependencies are installed
- Verify the Anker Solix API repository is cloned in the backend directory

### Frontend Issues
- Clear browser cache and cookies
- Check console for errors (F12)
- Ensure backend is running before starting frontend

### Data Collection Issues
- Verify your Anker credentials are correct
- Check internet connection
- Look at backend logs for API errors

## Credits

This project uses the [Anker Solix API](https://github.com/thomluther/anker-solix-api) by thomluther.

## License

This project is for personal use. Please respect Anker's terms of service when using their API.
