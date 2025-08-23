#!/bin/bash

# Enhanced CrewAI Multi-Port Agent Communication Demonstration
# This script starts the enhanced CrewAI system to show intelligent agent coordination

echo "🤖 Starting Enhanced CrewAI Multi-Port Agent Communication Demonstration"
echo "======================================================================"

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
kill_port 8001  # Enhanced CrewAI Agent API

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.10+ and try again."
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

# Activate virtual environment
echo "🐍 Activating Python virtual environment..."
source "$SCRIPT_DIR/venv/bin/activate"

# Verify CrewAI is installed
echo "🔍 Verifying CrewAI installation..."
python3 -c "import crewai; print(f'✅ CrewAI {crewai.__version__} is installed')" || {
    echo "❌ CrewAI is not installed. Installing now..."
    pip install crewai crewai-tools langchain langchain-google-genai google-generativeai
}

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

# Start enhanced CrewAI agent API
echo ""
echo "🤖 Starting Enhanced CrewAI Agent API (port 8001)..."
cd "$SCRIPT_DIR/agent"
python3 enhanced_crewai_api.py &
CREWAI_AGENT_PID=$!
echo "✅ Enhanced CrewAI Agent API started (PID: $CREWAI_AGENT_PID) at http://127.0.0.1:8001"

# Wait for CrewAI agent to be ready
echo "⏳ Waiting for CrewAI agent to be ready..."
for i in {1..15}; do
    if curl -s http://127.0.0.1:8001/api/v3/health > /dev/null 2>&1; then
        echo "✅ Enhanced CrewAI Agent API is ready!"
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
echo "🎉 Enhanced CrewAI Multi-Port Agent Communication System is now running!"
echo "======================================================================"
echo "📱 Frontend:                    http://localhost:3000"
echo "🔧 Backend API:                 http://127.0.0.1:8000"
echo "📖 Backend API Docs:            http://127.0.0.1:8000/docs"
echo "🤖 Enhanced CrewAI Agent API:   http://127.0.0.1:8001"
echo "📚 CrewAI Agent API Docs:       http://127.0.0.1:8001/docs"
echo ""
echo "🚀 CrewAI Features:"
echo "   - Intelligent agent coordination using CrewAI framework"
echo "   - Multi-agent task execution and delegation"
echo "   - Natural language processing with AI agents"
echo "   - Emergency response coordination"
echo "   - Schedule optimization with AI reasoning"
echo "   - Inter-agent communication protocols"
echo ""
echo "🔍 Multi-Port Demonstration:"
echo "   Port 8001: Main Coordinator Agent with CrewAI (this service)"
echo "   Port 8002: Schedule Optimization Agent (simulated)"
echo "   Port 8003: Emergency Response Agent (simulated)"
echo "   Port 8004: Communication Management Agent (simulated)"
echo "   Port 8005: Analytics and Reporting Agent (simulated)"
echo ""
echo "🧪 Test CrewAI Inter-Agent Communication:"
echo "   curl -X POST http://127.0.0.1:8001/api/v3/agents/communicate \\"
echo "     -H 'Content-Type: application/json' \\"
echo "     -d '{\"message\":\"Test CrewAI communication\",\"target_agent\":\"scheduler\",\"priority\":\"normal\"}'"
echo ""
echo "🎯 Execute Custom CrewAI Tasks:"
echo "   curl -X POST http://127.0.0.1:8001/api/v3/crewai/execute \\"
echo "     -H 'Content-Type: application/json' \\"
echo "     -d '{\"task_description\":\"Coordinate family pickup schedule\",\"crew_type\":\"coordination\",\"priority\":\"high\"}'"
echo ""
echo "📊 Check CrewAI Agent Status:"
echo "   curl http://127.0.0.1:8001/api/v3/agents/status"
echo ""
echo "🎯 Demo Ports Overview:"
echo "   curl http://127.0.0.1:8001/api/v3/demo/ports"
echo ""
echo "🔬 Test Natural Language Processing:"
echo "   curl -X POST http://127.0.0.1:8001/api/v3/natural-language \\"
echo "     -H 'Content-Type: application/json' \\"
echo "     -d '{\"message\":\"We have an emergency with Alice at school\",\"sender_name\":\"Mom\",\"sender_role\":\"parent\"}'"
echo ""
echo "Press Ctrl+C to stop all servers..."

# Keep the script running and show logs
wait
