# 🤖 Calypso Multi-Agent Family Coordination System

## Overview

The Calypso Agent System is a sophisticated multi-agent AI framework that simulates and manages real-world family coordination scenarios. Using CrewAI and Google's Gemini AI, it creates individual agents for each family member (Mom, Dad, Child1, Child2) plus an orchestrator that coordinates between them.

## 🌟 Key Features

### Individual Family Member Agents
- **Mom Agent (Sarah)**: Manages health, education, and daily logistics
- **Dad Agent (John)**: Handles transportation, activities, and technical support  
- **Child1 Agent (Emma)**: 16-year-old with busy academic/sports schedule
- **Child2 Agent (Max)**: 13-year-old with various activities and needs reminders

### Orchestrator Agent
Central coordination system that:
- Resolves scheduling conflicts
- Optimizes transportation logistics  
- Manages emergency situations
- Ensures smooth family operations

### Scenario Handling
Comprehensive handlers for real-world situations:
- ⚽ Activity cancellations
- 👥 Double booking conflicts
- 🤒 Emergency pickups (sick child)
- 🚗 Transportation issues (car breakdown)
- 👕 Forgotten items (sports uniforms, homework)
- ⛈️ Weather disruptions
- 📅 Work-family conflicts
- 🚙 Carpool arrangements

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- Google Gemini API key
- Node.js 18+ (for frontend visualization)

### Installation

1. **Clone the repository**
```bash
git clone <your-repo>
cd calypso
```

2. **Set up environment**
```bash
# Create and activate virtual environment
cd agent
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements_agents.txt
```

3. **Configure API keys**
```bash
# Copy environment template
cp backend/.env.example .env

# Edit .env and add your keys:
GEMINI_API_KEY=your_gemini_api_key_here
```

### Running the System

#### Option 1: Interactive Demo
```bash
./start_agents.sh demo
```
This launches an interactive terminal interface where you can:
- Select different scenarios
- Watch agents coordinate in real-time
- See communication flows between family members

#### Option 2: API Server
```bash
./start_agents.sh api
```
Starts the FastAPI server at http://127.0.0.1:8001
- API Documentation: http://127.0.0.1:8001/docs
- WebSocket support for real-time updates

#### Option 3: Full System
```bash
./start_agents.sh full
```
Launches complete system with:
- Agent coordination API
- Main backend API
- React frontend

## 📊 Demo Scenarios

### 1. Soccer Practice Cancelled
**Scenario**: Max's 4 PM soccer practice is cancelled due to rain
**Agent Actions**:
- Orchestrator notifies all family members
- Mom checks if she can leave work early
- Dad evaluates alternative activities
- System arranges early pickup

### 2. Double Pickup Conflict
**Scenario**: Emma needs pickup at 3:30 PM (volleyball), Max at 3:45 PM (piano)
**Agent Actions**:
- Orchestrator analyzes location distances
- Parents negotiate based on work schedules
- Solution: Mom takes Emma, Dad handles Max
- Backup: Grandma on standby

### 3. Sick Child Emergency
**Scenario**: School nurse calls - Max has 101°F fever
**Agent Actions**:
- Emergency broadcast to all agents
- Parents evaluate who can respond fastest
- Pediatrician appointment scheduled
- Other child's schedule adjusted

### 4. Car Breakdown
**Scenario**: Dad's car won't start, has two pickups scheduled
**Agent Actions**:
- Immediate alternative transport search
- Mom adjusts schedule for Emma's pickup
- Carpool arranged for Max
- Rental car considered for next day

### 5. Forgotten Volleyball Uniform
**Scenario**: Emma forgot championship game uniform
**Agent Actions**:
- Urgency assessment (game at 2 PM)
- Parent availability check
- Fastest route calculation
- Delivery coordination

## 🏗️ Architecture

### Core Components

```
agent/
├── family_agents.py           # Individual agent definitions
├── scenario_handlers.py       # Scenario-specific logic
├── communication_protocol.py  # Inter-agent messaging
├── family_state_manager.py    # State and memory management
├── family_coordination_api.py # FastAPI endpoints
└── demo_runner.py             # Interactive demo interface
```

### Agent Communication Flow

```mermaid
graph TD
    O[Orchestrator] --> M[Mom Agent]
    O --> D[Dad Agent]
    O --> C1[Child1 Agent]
    O --> C2[Child2 Agent]
    M <--> D
    M --> C1
    M --> C2
    D --> C1
    D --> C2
```

### State Management

The system maintains:
- Current location and status of each family member
- Activity schedules and conflicts
- Communication history
- Decision logs
- Emergency contacts

## 🔌 API Endpoints

### Agent Management
- `GET /api/agents/list` - List all agents and status
- `GET /api/agents/{agent_id}/status` - Get specific agent status

### Scenario Execution
- `POST /api/scenarios/execute` - Run a scenario
- `GET /api/scenarios/types` - List available scenarios
- `POST /api/demo/run-scenario/{name}` - Run demo scenario

### Activity Management
- `POST /api/activities/create` - Create new activity
- `GET /api/activities/schedule/{date}` - Get family schedule
- `GET /api/activities/conflicts` - View conflicts
- `POST /api/activities/resolve-conflict` - Resolve conflict

### Communication
- `POST /api/messages/send` - Send inter-agent message
- `GET /api/messages/history` - View message history
- `GET /api/messages/pending` - Get pending responses

### State Management
- `POST /api/state/update` - Update member state
- `GET /api/state/summary` - Get system summary
- `GET /api/state/availability/{member_id}` - Check availability

## 🧪 Testing

Run system tests:
```bash
./start_agents.sh test
```

This validates:
- Agent initialization
- State manager functionality
- Communication protocols
- Scenario handlers

## 🎨 Customization

### Adding New Scenarios

1. Define scenario type in `scenario_handlers.py`:
```python
class ScenarioType(Enum):
    YOUR_SCENARIO = "your_scenario"
```

2. Create handler method:
```python
def handle_your_scenario(self, scenario_data: Dict[str, Any]):
    # Create tasks for agents
    # Run crew coordination
    # Return resolution
```

3. Register in API:
```python
demo_scenarios["your_scenario"] = {
    "type": ScenarioType.YOUR_SCENARIO,
    "data": {...}
}
```

### Modifying Agent Personalities

Edit personality traits in `family_agents.py`:
```python
AgentPersonality.MOM = {
    "name": "Sarah",
    "traits": ["organized", "caring", ...],
    "responsibilities": [...],
    "work_schedule": "9 AM - 5 PM",
    # Customize as needed
}
```

## 🔐 Security

- API keys stored in environment variables
- Communication encryption for sensitive data
- Role-based access control for agents
- Audit logging for all decisions

## 📈 Performance

- Async processing for concurrent agent operations
- Message queuing for high-volume scenarios
- State caching for quick access
- WebSocket support for real-time updates

## 🤝 Integration

The agent system integrates with:
- Main Calypso calendar system
- Google Calendar API
- Google Gemini AI
- React frontend for visualization

## 🐛 Troubleshooting

### Common Issues

1. **Import errors**: Ensure all dependencies installed
```bash
pip install -r requirements_agents.txt
```

2. **API key errors**: Verify .env file configuration
```bash
cat .env | grep GEMINI
```

3. **Port conflicts**: Check if ports 8001/8000 are in use
```bash
lsof -i :8001
```

## 📚 Resources

- [CrewAI Documentation](https://docs.crewai.io)
- [Google Gemini API](https://ai.google.dev)
- [FastAPI Documentation](https://fastapi.tiangolo.com)

## 🚦 Development Roadmap

- [ ] Voice interface for agent interactions
- [ ] Mobile app integration
- [ ] Machine learning for pattern recognition
- [ ] Multi-family coordination support
- [ ] Integration with smart home devices

## 📄 License

MIT License - See LICENSE file for details

## 👥 Contributing

Contributions welcome! Please read CONTRIBUTING.md for guidelines.

---

**Built with ❤️ by the Calypso Team**  
*Making family coordination intelligent and effortless*