#!/bin/bash

# Integrated Calypso-Agent Startup Script
# This script starts both the backend API and the enhanced agent-powered API

echo "🤖 Starting Integrated Calypso-Agent System"
echo "=============================================="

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
kill_port 3000  # Frontend
kill_port 8000  # Backend API
kill_port 8001  # Enhanced Agent API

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

# Check for backend .env file
if [ ! -f "$SCRIPT_DIR/backend/.env" ]; then
    echo "❌ Backend .env file not found. Please create one with your API keys."
    echo "   Required variables:"
    echo "   - GEMINI_API_KEY"
    echo "   - GOOGLE_CLIENT_ID"
    echo "   - GOOGLE_CLIENT_SECRET"
    echo "   - GOOGLE_PROJECT_ID"
    exit 1
fi

# Install backend dependencies
echo ""
echo "📦 Installing backend dependencies..."
cd "$SCRIPT_DIR/backend"
python3 -m pip install -q -r requirements_api.txt 2>/dev/null || echo "⚠️  Some backend dependencies may need manual installation"

# Install agent system dependencies
echo "📦 Installing agent system dependencies..."
cd "$SCRIPT_DIR/agent"
if [ -f "requirements.txt" ]; then
    python3 -m pip install -q -r requirements.txt 2>/dev/null || echo "⚠️  Some agent dependencies may need manual installation"
fi

# Start original backend API
echo ""
echo "🚀 Starting Original Backend API (port 8000)..."
cd "$SCRIPT_DIR/backend"
python3 api.py &
BACKEND_PID=$!
echo "✅ Backend API started (PID: $BACKEND_PID) at http://127.0.0.1:8000"

# Wait for backend to be ready
echo "⏳ Waiting for backend to be ready..."
for i in {1..10}; do
    if curl -s http://127.0.0.1:8000/api/health > /dev/null 2>&1; then
        echo "✅ Backend API is ready!"
        break
    fi
    sleep 2
done

# Start enhanced agent-powered API
echo ""
echo "🤖 Starting Enhanced Agent API (port 8001)..."
cd "$SCRIPT_DIR/agent"
python3 enhanced_api.py &
AGENT_API_PID=$!
echo "✅ Enhanced Agent API started (PID: $AGENT_API_PID) at http://127.0.0.1:8001"

# Wait for agent API to be ready
echo "⏳ Waiting for agent API to be ready..."
for i in {1..10}; do
    if curl -s http://127.0.0.1:8001/api/v2/health > /dev/null 2>&1; then
        echo "✅ Enhanced Agent API is ready!"
        break
    fi
    sleep 2
done

# Start frontend server
echo ""
echo "🎨 Starting Frontend Server (port 3000)..."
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
    echo "🛑 Stopping all servers..."
    kill $BACKEND_PID 2>/dev/null
    kill $AGENT_API_PID 2>/dev/null
    kill $FRONTEND_PID 2>/dev/null
    # Also kill by port in case PIDs changed
    kill_port 3000
    kill_port 8000
    kill_port 8001
    echo "✅ All servers stopped"
    exit 0
}

# Set up trap for clean exit
trap cleanup INT TERM

echo ""
echo "🎉 Integrated Calypso-Agent System is now running!"
echo "=================================================="
echo "📱 Frontend:              http://localhost:3000"
echo "🔧 Backend API:           http://127.0.0.1:8000"
echo "📖 Backend API Docs:      http://127.0.0.1:8000/docs"
echo "🤖 Enhanced Agent API:    http://127.0.0.1:8001"
echo "📚 Agent API Docs:        http://127.0.0.1:8001/docs"
echo ""
echo "🧪 To run integration tests:"
echo "   cd agent && python test_integration.py"
echo ""
echo "🤖 Agent-powered endpoints (v2):"
echo "   POST /api/v2/natural-language     - Process natural language requests"
echo "   POST /api/v2/emergency            - Handle emergency coordination"
echo "   POST /api/v2/calendar/intelligent-change - Smart calendar changes"
echo "   POST /api/v2/tasks/intelligent-assignment - AI task assignment"
echo "   POST /api/v2/schedule/optimize    - Schedule optimization"
echo "   GET  /api/v2/agents/status        - Agent system status"
echo ""
echo "📊 Original endpoints (v1) still available for compatibility"
echo ""
echo "Press Ctrl+C to stop all servers..."
echo ""

# Keep script running
wait $BACKEND_PID $AGENT_API_PID $FRONTEND_PID
