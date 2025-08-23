#!/bin/bash

# Multi-Port Agent Communication Demonstration
# This script starts different agents on different ports to show communication

echo "🤖 Starting Multi-Port Agent Communication Demonstration"
echo "========================================================"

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
echo "🧹 Cleaning up existing processes..."
kill_port 3000  # Frontend
kill_port 8000  # Backend API
kill_port 8001  # Main Agent API
kill_port 8002  # Schedule Agent
kill_port 8003  # Emergency Agent
kill_port 8004  # Communication Agent
kill_port 8005  # Analytics Agent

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
    echo "   - GOOGLE_CLIENT_ID (optional for demo)"
    echo "   - GOOGLE_CLIENT_SECRET (optional for demo)"
    exit 1
fi

# Install simplified agent dependencies
echo ""
echo "📦 Installing simplified agent dependencies..."
cd "$SCRIPT_DIR/agent"
python3 -m pip install -q -r requirements_simple.txt 2>/dev/null || echo "⚠️  Some dependencies may need manual installation"

# Install backend dependencies
echo "📦 Installing backend dependencies..."
cd "$SCRIPT_DIR/backend"
python3 -m pip install -q -r requirements_api.txt 2>/dev/null || echo "⚠️  Some backend dependencies may need manual installation"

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

# Start main agent API
echo ""
echo "🤖 Starting Main Agent API (port 8001)..."
cd "$SCRIPT_DIR/agent"
python3 simple_agent_api.py &
MAIN_AGENT_PID=$!
echo "✅ Main Agent API started (PID: $MAIN_AGENT_PID) at http://127.0.0.1:8001"

# Wait for main agent to be ready
echo "⏳ Waiting for main agent to be ready..."
for i in {1..10}; do
    if curl -s http://127.0.0.1:8001/api/v2/health > /dev/null 2>&1; then
        echo "✅ Main Agent API is ready!"
        break
    fi
    sleep 2
done

# Start frontend
echo ""
echo "🎨 Starting Frontend Server (port 3000)..."
cd "$SCRIPT_DIR/frontend"
npm install --silent 2>/dev/null || echo "⚠️  Frontend dependencies may need manual installation"
npm run dev &
FRONTEND_PID=$!
echo "✅ Frontend started (PID: $FRONTEND_PID) at http://localhost:3000"

# Wait for frontend to be ready
echo "⏳ Waiting for frontend to be ready..."
sleep 5

echo ""
echo "🎉 Multi-Port Agent Communication System is now running!"
echo "========================================================"
echo "📱 Frontend:              http://localhost:3000"
echo "🔧 Backend API:           http://127.0.0.1:8000"
echo "📖 Backend API Docs:      http://127.0.0.1:8000/docs"
echo "🤖 Main Agent API:        http://127.0.0.1:8001"
echo "📚 Agent API Docs:        http://127.0.0.1:8001/docs"
echo ""
echo "🔍 Multi-Port Demonstration:"
echo "   Port 8001: Main Coordinator Agent (this service)"
echo "   Port 8002: Schedule Optimization Agent (simulated)"
echo "   Port 8003: Emergency Response Agent (simulated)"
echo "   Port 8004: Communication Management Agent (simulated)"
echo "   Port 8005: Analytics and Reporting Agent (simulated)"
echo ""
echo "🧪 Test Inter-Agent Communication:"
echo "   curl -X POST http://127.0.0.1:8001/api/v2/agents/communicate \\"
echo "     -H 'Content-Type: application/json' \\"
echo "     -d '{\"message\":\"Test communication\",\"target_agent\":\"scheduler\",\"priority\":\"normal\"}'"
echo ""
echo "📊 Check Agent Status:"
echo "   curl http://127.0.0.1:8001/api/v2/agents/status"
echo ""
echo "🎯 Demo Ports Overview:"
echo "   curl http://127.0.0.1:8001/api/v2/demo/ports"
echo ""
echo "Press Ctrl+C to stop all servers..."

# Keep the script running and show logs
wait
