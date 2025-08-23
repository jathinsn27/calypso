# 🏠 Calypso Family Coordination System - Complete Documentation

## Overview

The Calypso Family Coordination System is a comprehensive, production-ready multi-agent AI platform designed to revolutionize family coordination and management. Built with CrewAI and powered by Google's Gemini, it demonstrates how AI agents can work together to solve complex family scheduling and coordination challenges.

## 🌟 Key Features

### Multi-Agent Architecture
- **5 Specialized Agents**: Mom, Dad, Child1 (Emma, 16), Child2 (Max, 13), and Orchestrator
- **Autonomous Decision Making**: Each agent has unique personalities, responsibilities, and decision-making capabilities
- **Real-time Coordination**: Agents communicate and collaborate to resolve conflicts and optimize schedules

### Scenario Handling
1. **Emergency Pick-up Coordination**: Last-minute activity cancellations and schedule changes
2. **Task Delegation & Chore Assignment**: Fair, automated distribution of household tasks
3. **Educational Support**: AI-powered homework help and tutoring coordination
4. **Double Booking Resolution**: Managing conflicting events for multiple family members
5. **Sick Child Management**: Emergency response and care coordination
6. **Meal Planning**: Weekly meal coordination with dietary preferences
7. **Transportation Issues**: Handling vehicle breakdowns and alternative arrangements
8. **Weather Disruptions**: Adapting to weather-related schedule changes

### Technical Capabilities
- **CrewAI Integration**: Professional-grade agent orchestration
- **Gemini LLM**: Advanced reasoning and natural language understanding
- **Convex Database**: Real-time state management and persistence
- **WebSocket Support**: Live updates and real-time communication
- **REST API**: Comprehensive endpoints for all functionality
- **Rich CLI Interface**: Beautiful terminal-based demo interface

## 📁 Project Structure

```
agent/
├── enhanced_family_agents.py       # Individual family member agents with tools
├── enhanced_scenario_handlers.py   # Comprehensive scenario handling logic
├── enhanced_communication_protocol.py # Multi-channel communication system
├── convex_integration.py          # Database and state management
├── enhanced_demo_runner.py        # Interactive demo application
├── enhanced_family_api.py         # FastAPI REST endpoints
└── requirements_agents.txt        # Python dependencies
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Google Gemini API Key
- (Optional) Convex deployment for persistence

### Installation

1. **Clone the repository**:
```bash
git clone https://github.com/yourusername/calypso.git
cd calypso
```

2. **Run the startup script**:
```bash
./start_family_system.sh
```

3. **Or manual setup**:
```bash
cd agent
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements_agents.txt
```

4. **Configure environment**:
Create a `.env` file:
```env
GEMINI_API_KEY=your_gemini_api_key_here
CONVEX_DEPLOYMENT_URL=https://your-app.convex.cloud  # Optional
CONVEX_DEPLOY_KEY=your_convex_key  # Optional
```

## 🎮 Running the System

### Interactive Demo Mode
Experience all scenarios with a rich terminal interface:
```bash
python enhanced_demo_runner.py
```

### API Server Mode
Run the REST API for integration:
```bash
uvicorn enhanced_family_api:app --host 0.0.0.0 --port 8000
```

Access:
- API: `http://localhost:8000`
- Documentation: `http://localhost:8000/docs`
- WebSocket: `ws://localhost:8000/ws/{client_id}`

## 📡 API Endpoints

### Family Management
- `GET /api/family` - Get family status
- `GET /api/family/members` - List all family members
- `POST /api/family/members/{id}/status` - Update member status

### Scenario Execution
- `GET /api/scenarios` - List available scenarios
- `POST /api/scenarios/execute` - Run a specific scenario
- `POST /api/scenarios/emergency` - Handle emergency situation
- `POST /api/scenarios/chores` - Assign chores
- `POST /api/scenarios/education` - Provide educational support

### Communication
- `POST /api/messages/send` - Send inter-agent message
- `GET /api/messages/history` - Get message history
- `GET /api/messages/metrics` - Communication metrics

### Calendar
- `POST /api/calendar/events` - Create event
- `GET /api/calendar/events` - List events

### Coordination
- `POST /api/coordination/request` - Request multi-agent coordination
- `GET /api/coordination/threads` - Get active coordination threads

## 🤖 Agent Profiles

### Sarah (Mom) - Family Manager
- **Traits**: Organized, caring, proactive, detail-oriented
- **Responsibilities**: Meal planning, medical appointments, school events
- **Tools**: Calendar checking, pickup coordination, conflict management

### John (Dad) - Support Coordinator
- **Traits**: Problem-solver, flexible, tech-savvy, reliable
- **Responsibilities**: Transportation, sports activities, homework help
- **Tools**: Activity status, emergency protocols, transportation checks

### Emma (Child1) - Teen Student
- **Age**: 16
- **Traits**: Independent, responsible, busy, social
- **Activities**: Volleyball, debate club, AP classes, part-time job
- **Tools**: Calendar access, notifications, homework status

### Max (Child2) - Middle Schooler
- **Age**: 13
- **Traits**: Energetic, creative, forgetful, enthusiastic
- **Activities**: Soccer, piano lessons, art club
- **Tools**: Calendar viewing, activity checks, notifications

### Orchestrator - AI Coordinator
- **Role**: Central coordination system
- **Capabilities**: Conflict resolution, schedule optimization, emergency response
- **Tools**: All family management tools, predictive analysis, multi-constraint optimization

## 🎯 Demo Scenarios

### Scenario 1: Emergency Pick-up
When soccer practice is cancelled, the system:
1. Receives notification from child agent
2. Analyzes the schedule change
3. Checks parent availability
4. Assigns optimal pickup parent
5. Notifies all family members

### Scenario 2: Chore Assignment
Saturday morning routine:
1. Reviews pending tasks
2. Checks family member schedules
3. Assigns age-appropriate chores
4. Sets deadlines and reminders
5. Monitors completion

### Scenario 3: Educational Support
When a child needs homework help:
1. AI tutor provides immediate assistance
2. Adapts explanation to learning style
3. Notifies parents of struggle
4. Searches for tutoring options
5. Schedules support sessions

## 🔧 Advanced Configuration

### Custom Agent Personalities
Modify `enhanced_family_agents.py` to customize:
- Agent names and ages
- Personality traits
- Schedules and activities
- Communication preferences

### Adding New Scenarios
1. Add scenario type to `ScenarioType` enum
2. Create handler method in `EnhancedScenarioHandler`
3. Define CrewAI tasks and workflow
4. Add API endpoint if needed

### Integration Options
- **Convex**: Real-time database synchronization
- **WebSocket**: Live updates to connected clients
- **External Services**: SMS, email, calendar APIs

## 📊 System Architecture

```
┌─────────────────────────────────────────┐
│           Frontend Clients              │
│  (Web App, Mobile, CLI, Voice)         │
└────────────┬────────────────────────────┘
             │
┌────────────▼────────────────────────────┐
│         FastAPI REST API                │
│    WebSocket | HTTP | Background Tasks  │
└────────────┬────────────────────────────┘
             │
┌────────────▼────────────────────────────┐
│     Enhanced Communication Protocol     │
│  Multi-channel | Priority | Threading   │
└────────────┬────────────────────────────┘
             │
┌────────────▼────────────────────────────┐
│        CrewAI Agent System              │
│   Mom | Dad | Kids | Orchestrator       │
└────────────┬────────────────────────────┘
             │
┌────────────▼────────────────────────────┐
│          State Management               │
│    Convex DB | Local Cache | Memory     │
└─────────────────────────────────────────┘
```

## 🧪 Testing

Run individual components:
```bash
# Test agents
python -c "from enhanced_family_agents import EnhancedFamilyAgents; agents = EnhancedFamilyAgents(); print(agents.get_family_summary())"

# Test scenarios
python -c "from enhanced_scenario_handlers import EnhancedScenarioHandler, ScenarioType; from enhanced_family_agents import EnhancedFamilyAgents; handler = EnhancedScenarioHandler(EnhancedFamilyAgents()); print('Ready')"

# Test API
curl http://localhost:8000/health
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Implement your changes
4. Add tests if applicable
5. Submit a pull request

## 📝 License

MIT License - See LICENSE file for details

## 🙏 Acknowledgments

- **CrewAI**: For the powerful agent orchestration framework
- **Google Gemini**: For advanced LLM capabilities
- **Convex**: For real-time database functionality
- **FastAPI**: For the robust API framework
- **Rich**: For beautiful terminal interfaces

## 💡 Future Enhancements

- [ ] Voice interface integration
- [ ] Mobile app development
- [ ] Machine learning for pattern recognition
- [ ] Integration with smart home devices
- [ ] Multi-family coordination
- [ ] Predictive scheduling optimization
- [ ] Natural disaster response protocols
- [ ] Financial planning integration

## 📞 Support

For questions, issues, or suggestions:
- GitHub Issues: [Create an issue](https://github.com/yourusername/calypso/issues)
- Documentation: This README and inline code documentation
- Demo: Run the interactive demo for hands-on experience

---

**Built with ❤️ for modern families by the Calypso Team**