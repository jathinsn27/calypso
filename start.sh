#!/bin/bash

# Calypso Startup Script
# This script starts both the backend and frontend servers

echo "🌟 Starting Calypso + FamilyFlow Integrated System"
echo "🤖 AI-Powered Family Coordination & Calendar Platform"
echo "=================================================="

# Function to kill process on a specific port
kill_port() {
    local port=$1
    echo "🔍 Checking for processes on port $port..."
    local pid=$(lsof -ti:$port)
    if [ ! -z "$pid" ]; then
        echo "⚠️  Found process $pid on port $port, killing it..."
        kill -9 $pid 2>/dev/null
        sleep 1
    fi
}

# Kill any existing processes on our ports
kill_port 3000
kill_port 8000

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.9+ and try again."
    exit 1
fi

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed. Please install Node.js 18+ and try again."
    exit 1
fi

# Get the script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Start backend server
echo ""
echo "🚀 Starting Backend Server..."
cd "$SCRIPT_DIR/backend"

if [ ! -f ".env" ]; then
    echo "❌ Backend .env file not found. Please create one with your API keys."
    echo "   Required variables:"
    echo "   - GEMINI_API_KEY"
    echo "   - GOOGLE_CLIENT_ID"
    echo "   - GOOGLE_CLIENT_SECRET"
    exit 1
fi

# Check for Python dependencies
if [ -f "requirements_integrated.txt" ]; then
    echo "📦 Installing integrated backend dependencies..."
    python3 -m pip install -q -r requirements_integrated.txt
elif [ -f "requirements_api.txt" ]; then
    echo "📦 Installing backend dependencies..."
    python3 -m pip install -q -r requirements_api.txt
else
    echo "⚠️  No requirements file found, using existing environment"
fi

# Start integrated backend in background
if [ -f "api_integrated.py" ]; then
    echo "🚀 Starting integrated Calypso + FamilyFlow system..."
    python3 api_integrated.py &
else
    echo "🚀 Starting standard API..."
    python3 api.py &
fi
BACKEND_PID=$!
echo "✅ Backend started (PID: $BACKEND_PID) at http://127.0.0.1:8000"

# Wait for backend to be ready
echo "⏳ Waiting for backend to be ready..."
for i in {1..10}; do
    if curl -s http://127.0.0.1:8000/api/health > /dev/null 2>&1; then
        echo "✅ Backend is ready!"
        break
    fi
    sleep 1
done

# Start frontend server
echo ""
echo "🎨 Starting Frontend Server..."
cd "$SCRIPT_DIR/frontend"

# Install frontend dependencies if needed
if [ ! -d "node_modules" ]; then
    echo "📦 Installing frontend dependencies..."
    npm install
else
    echo "✅ Frontend dependencies already installed"
fi

# Start frontend in background
npm run dev &
FRONTEND_PID=$!
echo "✅ Frontend started (PID: $FRONTEND_PID) at http://localhost:3000"

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "🛑 Stopping servers..."
    kill $BACKEND_PID 2>/dev/null
    kill $FRONTEND_PID 2>/dev/null
    # Also kill by port in case PIDs changed
    kill_port 3000
    kill_port 8000
    echo "✅ Servers stopped"
    exit 0
}

# Set up trap for clean exit
trap cleanup INT TERM

echo ""
echo "🎉 Calypso + FamilyFlow Integrated System is now running!"
echo "=================================================="
echo "📱 Frontend: http://localhost:3000"
echo "🔧 Backend API: http://127.0.0.1:8000"
echo "📖 API Docs: http://127.0.0.1:8000/docs"
echo "🧠 Family AI: Enhanced with multi-agent coordination"
echo "📅 Calendar: Full family member & coordination support"
echo ""
echo "Press Ctrl+C to stop both servers..."
echo ""

# Keep script running
wait $BACKEND_PID $FRONTEND_PID