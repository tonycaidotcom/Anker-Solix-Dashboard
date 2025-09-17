# 🚀 Anker Solix Monitor - Quick Start Guide

## Prerequisites

### 1. Install Node.js (Required for Frontend)
Since Node.js is not installed on your system, you need to install it first:

1. Go to https://nodejs.org/
2. Download the LTS version (recommended)
3. Run the installer and follow the prompts
4. Restart your terminal after installation

### 2. Python (Already Installed ✅)
You already have Python 3.11 installed, which is perfect!

## Step-by-Step Setup

### Backend Setup (Already Done ✅)
The backend should now be running on http://localhost:8001

To verify:
1. Open your browser
2. Go to http://localhost:8001/docs
3. You should see the API documentation

### Frontend Setup

**After installing Node.js:**

1. Open a new PowerShell window
2. Navigate to the frontend directory:
   ```powershell
   cd "D:\Anker Solix\anker-solix-monitor\frontend"
   ```

3. Install dependencies:
   ```powershell
   npm install
   ```

4. Start the frontend:
   ```powershell
   npm start
   ```

The frontend will open automatically in your browser at http://localhost:3000

## 🎯 Using the Application

1. **First Time Setup:**
   - Click "Register" on the login page
   - Enter a username (your choice for this app)
   - Enter your Anker account email
   - Enter your Anker account password
   - Select your country
   - Click "Register & Connect"

2. **Dashboard:**
   - View real-time power flow
   - Monitor battery state
   - See solar generation
   - Track grid usage

3. **Energy History:**
   - Click "History" button
   - View daily/monthly statistics
   - Analyze trends

## 🛠️ Troubleshooting

### Backend Issues
If the backend stops, navigate to the backend folder and run:
```powershell
cd "D:\Anker Solix\anker-solix-monitor\backend"
.\venv\Scripts\Activate.ps1
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
```

### Frontend Issues
If the frontend stops, navigate to the frontend folder and run:
```powershell
cd "D:\Anker Solix\anker-solix-monitor\frontend"
npm start
```

### Can't see data?
- The app collects data every 30 minutes
- Historical data import happens in the background after registration
- Check the backend console for any errors

## 📝 Important URLs

- **Frontend**: http://localhost:3000
- **Backend API Docs**: http://localhost:8001/docs
- **Backend Health Check**: http://localhost:8001/health

## 🔄 Starting the App Later

### Option 1: Use the startup scripts
From the `anker-solix-monitor` folder:
- Backend: `.\start-backend.ps1`
- Frontend: Open new terminal and run `cd frontend && npm start`

### Option 2: Manual start
1. Start Backend (Terminal 1):
   ```powershell
   cd "D:\Anker Solix\anker-solix-monitor\backend"
   .\venv\Scripts\Activate.ps1
   python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
   ```

2. Start Frontend (Terminal 2):
   ```powershell
   cd "D:\Anker Solix\anker-solix-monitor\frontend"
   npm start
   ```

## Need Help?

If you encounter issues:
1. Check both terminal windows for error messages
2. Ensure both backend (port 8001) and frontend (port 3000) are running
3. Try refreshing the browser
4. Check that your Anker credentials are correct
