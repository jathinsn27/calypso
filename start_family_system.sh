#!/bin/bash

# Calypso Family Coordination System - Startup Script
echo "🚀 Starting Calypso Family Coordination System..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}Python 3 is not installed. Please install Python 3.8+ first.${NC}"
    exit 1
fi

# Check Python version
PYTHON_VERSION=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
echo -e "${BLUE}Python version: $PYTHON_VERSION${NC}"

# Navigate to agent directory
cd agent

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}Creating virtual environment...${NC}"
    python3 -m venv venv
fi

# Activate virtual environment
echo -e "${BLUE}Activating virtual environment...${NC}"
source venv/bin/activate

# Install dependencies
echo -e "${YELLOW}Installing/updating dependencies...${NC}"
pip install -q --upgrade pip
pip install -q -r requirements_agents.txt

# Check for .env file
if [ ! -f ".env" ] && [ ! -f "../.env" ]; then
    echo -e "${YELLOW}No .env file found. Creating from example...${NC}"
    if [ -f "../.env.example" ]; then
        cp ../.env.example ../.env
        echo -e "${GREEN}Created .env file. Please edit it with your API keys.${NC}"
    else
        echo -e "${RED}Warning: No .env file found. Some features may not work.${NC}"
        echo -e "${YELLOW}Please create a .env file with:${NC}"
        echo "GEMINI_API_KEY=your_gemini_api_key"
        echo "CONVEX_DEPLOYMENT_URL=your_convex_url (optional)"
        echo "CONVEX_DEPLOY_KEY=your_convex_key (optional)"
    fi
fi

# Menu
echo ""
echo -e "${GREEN}═══════════════════════════════════════════════${NC}"
echo -e "${GREEN}    🏠 Calypso Family Coordination System${NC}"
echo -e "${GREEN}═══════════════════════════════════════════════${NC}"
echo ""
echo "Select mode:"
echo "1) 🎮 Interactive Demo - Try all scenarios"
echo "2) 🌐 API Server - Run the REST API"
echo "3) 🚀 Full System - API + Demo"
echo "4) 📊 Status Check - System health"
echo "5) 🛑 Exit"
echo ""
read -p "Your choice (1-5): " choice

case $choice in
    1)
        echo -e "${GREEN}Starting Interactive Demo...${NC}"
        python3 enhanced_demo_runner.py
        ;;
    2)
        echo -e "${GREEN}Starting API Server...${NC}"
        echo -e "${YELLOW}API will be available at: http://localhost:8000${NC}"
        echo -e "${YELLOW}Documentation at: http://localhost:8000/docs${NC}"
        uvicorn enhanced_family_api:app --host 0.0.0.0 --port 8000 --reload
        ;;
    3)
        echo -e "${GREEN}Starting Full System...${NC}"
        # Start API in background
        uvicorn enhanced_family_api:app --host 0.0.0.0 --port 8000 --reload &
        API_PID=$!
        
        # Wait for API to start
        sleep 3
        
        # Start demo
        python3 enhanced_demo_runner.py
        
        # Kill API when demo exits
        kill $API_PID
        ;;
    4)
        echo -e "${GREEN}Checking System Status...${NC}"
        python3 -c "
from enhanced_family_agents import EnhancedFamilyAgents
from enhanced_communication_protocol import EnhancedCommunicationProtocol
import os

print('System Components:')
print('✓ Enhanced Family Agents: Available')
print('✓ Communication Protocol: Available')
print('✓ Scenario Handlers: Available')

if os.getenv('GEMINI_API_KEY'):
    print('✓ Gemini API: Configured')
else:
    print('✗ Gemini API: Not configured')

if os.getenv('CONVEX_DEPLOYMENT_URL'):
    print('✓ Convex Database: Configured')
else:
    print('✗ Convex Database: Not configured (using local mode)')

print('\nAgent Profiles Loaded:')
agents = EnhancedFamilyAgents()
for role, profile in agents.profiles.items():
    print(f'  • {profile.name} ({role})')
"
        ;;
    5)
        echo -e "${BLUE}Goodbye! 👋${NC}"
        exit 0
        ;;
    *)
        echo -e "${RED}Invalid choice. Please run again.${NC}"
        exit 1
        ;;
esac

# Deactivate virtual environment
deactivate