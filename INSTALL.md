# SmartExpense Installation Guide

This guide will help you install and run SmartExpense on your system.

## System Requirements

- **Python**: 3.8 or higher
- **Operating System**: Windows, macOS, or Linux
- **Browser**: Chrome, Firefox, Safari, Edge (any modern browser)
- **Disk Space**: ~100MB
- **RAM**: 512MB minimum

## Step-by-Step Installation

### 1. Prerequisites Check

First, verify you have Python installed:

```bash
python --version
# or
python3 --version
```

If Python is not installed, download it from [python.org](https://www.python.org/downloads/)

### 2. Install Python Dependencies

Navigate to the smartexpense directory and install backend requirements:

```bash
pip install -r backend/requirements.txt
```

**What gets installed:**
- Flask 2.3.3 (web framework)
- Flask-CORS 4.0.0 (cross-origin support)
- Werkzeug 2.3.7 (security utilities)
- pytest 7.4.2 (testing framework)
- python-dotenv 1.0.0 (environment management)

### 3. Start the Backend Server

```bash
cd backend
python app.py
```

You should see output like:
```
 * Running on http://0.0.0.0:5000
 * WARNING in app.run_simple() This is a development server
```

**⚠️ Important**: Keep this terminal window open. The backend must be running for the app to work.

### 4. Start the Frontend

Open a new terminal window and navigate to the frontend directory:

```bash
cd frontend
python -m http.server 8000
```

Or if you prefer a different port:
```bash
python -m http.server 3000
```

You should see:
```
Serving HTTP on 0.0.0.0 port 8000 (http://0.0.0.0:8000/) ...
```

### 5. Open in Browser

Open your web browser and go to:
```
http://localhost:8000
```

If you used a different port, adjust accordingly:
```
http://localhost:3000
```

## ✅ Verification

You should see:
1. SmartExpense login page with email/password fields
2. "Register" and "Login" tabs
3. Responsive design that looks good on your screen

If you don't see this, check:
- Both backend and frontend servers are running
- No error messages in the terminal
- You're using the correct URL with the correct port

## Troubleshooting

### "ModuleNotFoundError: No module named 'flask'"

**Solution**: You didn't install requirements
```bash
pip install -r backend/requirements.txt
```

### "Address already in use" error on port 5000

**Solution**: Change the port in backend/app.py or kill the process using port 5000

Windows:
```bash
netstat -ano | findstr :5000
taskkill /PID <PID> /F
```

macOS/Linux:
```bash
lsof -i :5000
kill -9 <PID>
```

### "Connection refused" when loading the app

**Solution**: Your backend server is not running. Make sure the backend terminal is still open and showing "Running on http://0.0.0.0:5000"

### CORS errors in browser console

**Solution**: Ensure the backend is running at `http://localhost:5000` and the frontend is making requests to that URL. Check `frontend/api.js` line 4 for the correct API_BASE_URL.

### Frontend shows blank page

**Solution**: Open browser developer console (F12) and check for errors. Common issues:
- API_BASE_URL is wrong
- Backend is not running
- JavaScript is disabled

## Running Tests

To run the test suite:

```bash
pip install pytest pytest-cov
python -m pytest tests/test_backend.py -v
```

You should see output showing all 30 tests passing:
```
============================= 30 passed in 2.12s ==============================
```

## File Permissions (macOS/Linux)

If you get permission denied errors:

```bash
chmod +x backend/app.py
chmod +x tests/test_backend.py
```

## Development Mode vs Production

### Development (Current Setup)
- ✅ Good for learning and testing
- ✅ Hot reload enabled
- ❌ Not suitable for serving many users
- ❌ Debug mode exposes sensitive info

### Production (Future Setup)
For production deployment, you would:

1. Use Gunicorn instead of Flask's built-in server
2. Configure proper logging
3. Use a production database
4. Enable HTTPS/SSL
5. Set environment variables for configuration
6. Use a reverse proxy (Nginx)

Example production startup:
```bash
gunicorn --workers 4 --bind 0.0.0.0:5000 backend:app
```

## Creating a Virtual Environment (Recommended)

For better dependency isolation, create a virtual environment:

### Windows
```bash
python -m venv venv
venv\Scripts\activate
pip install -r backend/requirements.txt
```

### macOS/Linux
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r backend/requirements.txt
```

To deactivate:
```bash
deactivate
```

## Environment Variables

Create a `.env` file in the backend directory for configuration:

```
SECRET_KEY=your_secret_key_here
DATABASE_PATH=smartexpense.db
FLASK_ENV=development
DEBUG=True
```

Then load it in app.py (already configured with python-dotenv):
```python
from dotenv import load_dotenv
load_dotenv()
```

## Database

The first time you run the app, it automatically creates `smartexpense.db` with:
- Users table
- Expenses table
- Categories table (pre-populated)

Database location: `backend/smartexpense.db`

**Important**: Don't commit this to Git. It's already in `.gitignore`

## Updating Dependencies

To update all packages to latest versions:

```bash
pip install --upgrade -r backend/requirements.txt
```

## Uninstallation

To remove SmartExpense:

```bash
# Remove Python packages
pip uninstall Flask Flask-CORS Werkzeug pytest python-dotenv

# Or remove entire virtual environment (if using venv)
rm -rf venv  # macOS/Linux
rmdir venv   # Windows
```

## Next Steps

After installation:
1. Create an account
2. Add your first subscription
3. Explore the dashboard
4. Check out analytics
5. Read README.md for more features

## Getting Help

If you encounter issues:
1. Check Troubleshooting section above
2. Verify all services are running
3. Check browser console for error messages (F12)
4. Check terminal windows for error output
5. Review README.md for feature documentation

## Quick Start Summary

```bash
# Terminal 1 - Backend
pip install -r backend/requirements.txt
cd backend
python app.py

# Terminal 2 - Frontend
cd frontend
python -m http.server 8000

# Browser
# Open http://localhost:8000
```

That's it! 🎉
