#!/bin/bash

# Calypso Family Coordination System - Agent Startup Script

echo "🚀 Starting Calypso Family Coordination System..."
echo "================================================"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check Python version
echo -e "${YELLOW}Checking Python version...${NC}"
python_version=$(python3 --version 2>&1 | grep -Po '(?<=Python )\d+\.\d+')
required_version="3.9"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" = "$required_version" ]; then 
    echo -e "${GREEN}✓ Python $python_version is installed${NC}"
else
    echo -e "${RED}✗ Python $required_version or higher is required${NC}"
    exit 1
fi

# Create virtual environment if it doesn't exist
if [ ! -d "agent/venv" ]; then
    echo -e "${YELLOW}Creating virtual environment...${NC}"
    cd agent
    python3 -m venv venv
    cd ..
fi

# Activate virtual environment
echo -e "${YELLOW}Activating virtual environment...${NC}"
source agent/venv/bin/activate

# Install dependencies
echo -e "${YELLOW}Installing agent dependencies...${NC}"
pip install -q -r agent/requirements_agents.txt 2>/dev/null

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}Creating .env file from template...${NC}"
    if [ -f "backend/.env.example" ]; then
        cp backend/.env.example .env
        echo -e "${RED}⚠️  Please edit .env file with your API keys${NC}"
        echo "   - GEMINI_API_KEY: Get from https://makersuite.google.com/app/apikey"
        echo "   - GOOGLE_CLIENT_ID/SECRET: Get from Google Cloud Console"
        exit 1
    fi
fi

# Export environment variables
export PYTHONPATH="${PYTHONPATH}:$(pwd)/agent"

# Start services based on argument
case "$1" in
    "api")
        echo -e "${GREEN}Starting Family Coordination API...${NC}"
        echo "API will be available at: http://127.0.0.1:8001"
        echo "API Documentation: http://127.0.0.1:8001/docs"
        cd agent
        python3 family_coordination_api.py
        ;;
    
    "demo")
        echo -e "${GREEN}Starting Interactive Demo...${NC}"
        cd agent
        python3 demo_runner.py
        ;;
    
    "demo-all")
        echo -e "${GREEN}Running All Demo Scenarios...${NC}"
        cd agent
        python3 demo_runner.py --all
        ;;
    
    "test")
        echo -e "${GREEN}Running System Tests...${NC}"
        cd agent
        python3 -c "
from family_agents import FamilyAgents
from scenario_handlers import ScenarioHandler, ScenarioType
from communication_protocol import CommunicationProtocol
from family_state_manager import FamilyStateManager

print('Testing agent initialization...')
agents = FamilyAgents()
agents.create_all_agents()
print('✓ Agents created successfully')

print('Testing state manager...')
state = FamilyStateManager()
print('✓ State manager initialized')

print('Testing communication protocol...')
comm = CommunicationProtocol()
print('✓ Communication system ready')

print('Testing scenario handler...')
handler = ScenarioHandler(agents)
print('✓ Scenario handler ready')

print('\n✅ All systems operational!')
"
        ;;
    
    "full")
        echo -e "${GREEN}Starting Full System (API + Frontend)...${NC}"
        
        # Start API in background
        echo "Starting Family Coordination API..."
        cd agent
        python3 family_coordination_api.py &
        API_PID=$!
        cd ..
        
        # Wait for API to start
        sleep 3
        
        # Start main backend API
        echo "Starting Main Backend API..."
        cd backend
        python3 api.py &
        BACKEND_PID=$!
        cd ..
        
        # Wait for backend to start
        sleep 3
        
        # Start frontend
        echo "Starting Frontend..."
        cd frontend
        npm run dev &
        FRONTEND_PID=$!
        cd ..
        
        echo -e "${GREEN}System is running!${NC}"
        echo "📍 Main Frontend: http://localhost:3000"
        echo "📍 Agent API: http://127.0.0.1:8001/docs"
        echo "📍 Backend API: http://127.0.0.1:8000/docs"
        echo ""
        echo "Press Ctrl+C to stop all services"
        
        # Wait for interrupt
        trap "kill $API_PID $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit" INT
        wait
        ;;
    
    *)
        echo "Calypso Family Coordination System"
        echo "==================================="
        echo ""
        echo "Usage: ./start_agents.sh [command]"
        echo ""
        echo "Commands:"
        echo "  api       - Start the Family Coordination API"
        echo "  demo      - Run interactive demo"
        echo "  demo-all  - Run all demo scenarios"
        echo "  test      - Test system components"
        echo "  full      - Start full system (API + Frontend)"
        echo ""
        echo "Examples:"
        echo "  ./start_agents.sh demo     # Interactive demo"
        echo "  ./start_agents.sh api      # Start API server"
        echo "  ./start_agents.sh full     # Full system"
        ;;
esac