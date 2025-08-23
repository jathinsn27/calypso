# 🤖 Calypso-Agent Integration Guide

This guide explains the seamless integration between the Calypso backend APIs and the FamilyFlow agent system, creating an intelligent family coordination platform.

## 🏗️ Architecture Overview

### System Components

```
┌─────────────────────────────────────────────────────────────────┐
│                    CALYPSO INTEGRATED SYSTEM                    │
├─────────────────────┬───────────────────────┬───────────────────┤
│    FRONTEND         │     BACKEND APIs      │   AGENT SYSTEM    │
│                     │                       │                   │
│  React + Vite       │  • Google Calendar    │  • FamilyFlow     │
│  Port: 3000         │  • Checklist Gen      │  • Gemini Agents  │
│                     │  • FastAPI            │  • Coordination   │
│                     │  Port: 8000           │  • Communication  │
│                     │                       │  Enhanced API     │
│                     │                       │  Port: 8001       │
└─────────────────────┴───────────────────────┴───────────────────┘
                                │
                    ┌───────────┴───────────┐
                    │   INTEGRATION BRIDGE  │
                    │                       │
                    │  • CalypsoAgentBridge │
                    │  • Seamless Workflows │
                    │  • Intelligent Logic  │
                    └───────────────────────┘
```

### Integration Flow

1. **Frontend** → Sends requests to both v1 and v2 APIs
2. **Backend APIs (v1)** → Handles calendar and checklist operations
3. **Agent System** → Provides intelligent coordination and communication
4. **Integration Bridge** → Seamlessly connects backend tools with agent workflows
5. **Enhanced API (v2)** → Exposes agent-powered intelligent endpoints

## 🚀 Quick Start

### 1. Environment Setup

Create `backend/.env` with your API credentials:
```env
GEMINI_API_KEY=your_gemini_api_key
GOOGLE_CLIENT_ID=your_google_client_id
GOOGLE_CLIENT_SECRET=your_google_client_secret
GOOGLE_PROJECT_ID=your_google_project_id
```

### 2. Start the Integrated System

```bash
# Start all components together
./start_integrated.sh

# Or start individually:
# Backend API (port 8000)
cd backend && python api.py

# Enhanced Agent API (port 8001) 
cd agent && python enhanced_api.py

# Frontend (port 3000)
cd frontend && npm run dev
```

### 3. Test the Integration

```bash
cd agent
python test_integration.py
```

## 🎯 Key Integration Features

### 1. Natural Language Processing
Process family member communications intelligently:

```python
# Example: Child says "Soccer got cancelled, need pickup"
POST /api/v2/natural-language
{
  "message": "Soccer got cancelled, need pickup",
  "sender_name": "Alice",
  "sender_role": "child"
}

# Response: Intelligent coordination with calendar updates
{
  "status": "success",
  "coordination": {
    "assigned_parent": "Mom",
    "pickup_time": "2024-01-15T15:30:00",
    "calendar_event_created": true
  }
}
```

### 2. Intelligent Calendar Integration
Seamlessly connects Google Calendar with agent decision-making:

```python
# Calendar events trigger agent coordination
POST /api/v2/calendar/intelligent-change
{
  "event_id": "event123",
  "change_type": "cancellation", 
  "reason": "Weather cancellation"
}

# Agents analyze situation and coordinate response
# - Check parent availability
# - Generate pickup arrangements  
# - Create new calendar events
# - Send family notifications
# - Generate coordination checklists
```

### 3. Emergency Coordination
Rapid response system with agent intelligence:

```python
POST /api/v2/emergency
{
  "emergency_type": "activity_cancellation",
  "child_name": "Alice",
  "location": "Soccer Field",
  "urgency_level": 95
}

# Immediate agent response:
# - Emergency protocols activated
# - Parent availability checked
# - Fastest pickup arranged
# - All family members notified
# - Backup options identified
```

### 4. Intelligent Task Assignment
Enhanced task assignment using both calendar data and agent reasoning:

```python
POST /api/v2/tasks/intelligent-assignment  
{
  "prompt": "Pick up groceries for tonight's dinner",
  "current_date": "2024-01-15T14:00:00Z",
  "family_calendars": [...]
}

# Agent analyzes:
# - Family schedules from Google Calendar
# - Parent availability and preferences
# - Travel time and logistics
# - Family patterns and history
# - Creates calendar event and checklist
```

## 🔧 Integration Components

### CalypsoAgentBridge (`agent/calypso_integration.py`)

The main integration bridge that connects backend APIs with agent intelligence:

```python
class CalypsoAgentBridge:
    def __init__(self, credentials, family_config):
        # Initialize backend components
        self.calendar_api = GoogleCalendarAPI(credentials)
        self.checklist_generator = ChecklistGenerator()
        
        # Initialize agent components  
        self.coordinator = FamilyFlowCoordinator(family_config)
        self.agents = self.agent_factory.create_complete_family_crew()
        
    async def handle_calendar_event_change(self, event_change):
        # 1. Convert calendar event to agent-understandable format
        # 2. Use Gemini to analyze the situation
        # 3. Coordinate through agent system
        # 4. Generate intelligent communications
        # 5. Create calendar events and checklists
        
    async def process_natural_language_request(self, message, sender):
        # 1. Parse natural language with Gemini
        # 2. Determine required actions
        # 3. Coordinate through agent system
        # 4. Execute calendar and checklist operations
```

### Enhanced API (`agent/enhanced_api.py`)

Exposes agent-powered endpoints alongside original backend APIs:

- **v2 Endpoints**: Agent-powered intelligent operations
- **v1 Compatibility**: Original backend endpoints still available
- **Seamless Integration**: Both APIs work together

### Agent System Components

1. **Gemini Agents** (`gemini_agents.py`): AI-powered family coordination agents
2. **Communication Protocol** (`communication.py`): Inter-agent messaging system  
3. **Coordinator** (`coordinator.py`): Main orchestration logic
4. **Gemini Tools** (`gemini_tools.py`): Specialized AI analysis tools

## 📊 API Endpoints

### Enhanced Agent Endpoints (v2)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v2/natural-language` | POST | Process natural language from family |
| `/api/v2/emergency` | POST | Handle emergency coordination |
| `/api/v2/calendar/intelligent-change` | POST | Smart calendar change handling |
| `/api/v2/tasks/intelligent-assignment` | POST | AI-powered task assignment |
| `/api/v2/schedule/optimize` | POST | Schedule optimization |
| `/api/v2/agents/status` | GET | Agent system status |
| `/api/v2/family/configure` | POST | Configure family settings |

### Original Backend Endpoints (v1)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/calendar/events/today` | GET | Get today's calendar events |
| `/api/calendar/events/week` | GET | Get this week's events |
| `/api/checklist/generate` | POST | Generate meeting checklists |
| `/api/ai/task-assignment` | POST | Basic task assignment |

## 🧪 Testing

### Integration Tests

```bash
cd agent
python test_integration.py
```

Tests cover:
- Natural language processing
- Calendar integration  
- Checklist generation
- Emergency coordination
- Intelligent task assignment
- Schedule optimization

### Manual Testing

1. **Natural Language**: Send messages to `/api/v2/natural-language`
2. **Calendar Changes**: Test event modifications with `/api/v2/calendar/intelligent-change`
3. **Emergency**: Simulate emergencies with `/api/v2/emergency`
4. **Task Assignment**: Test intelligent assignment with `/api/v2/tasks/intelligent-assignment`

## 🔄 Workflow Examples

### Scenario 1: Activity Cancellation

1. **Input**: "Soccer practice cancelled due to rain"
2. **Processing**: 
   - Natural language parsing identifies cancellation
   - Agent system analyzes family schedules
   - Coordinates pickup arrangements
   - Generates communications
3. **Output**:
   - Parent assigned for pickup
   - Calendar event created
   - Family notified
   - Checklist generated

### Scenario 2: Emergency Pickup

1. **Input**: Emergency API call with child location
2. **Processing**:
   - Emergency protocols activated
   - All parents queried simultaneously  
   - Fastest response identified
   - Backup options prepared
3. **Output**:
   - Immediate pickup arranged
   - Emergency notifications sent
   - ETA calculated and shared

### Scenario 3: Schedule Optimization

1. **Input**: Request to optimize weekly schedule
2. **Processing**:
   - Current schedule analyzed
   - Travel patterns identified
   - Carpooling opportunities found
   - Efficiency improvements suggested
3. **Output**:
   - Optimized schedule proposed
   - Time savings calculated
   - Implementation steps provided

## 🚀 Deployment

### Development
```bash
./start_integrated.sh
```

### Production
1. Set up environment variables
2. Configure family settings
3. Deploy backend APIs (ports 8000, 8001)
4. Deploy frontend (port 3000)
5. Set up monitoring and logging

## 🤝 Contributing

1. **Backend Changes**: Modify `backend/` components
2. **Agent Changes**: Update `agent/` system  
3. **Integration**: Edit `agent/calypso_integration.py`
4. **API**: Enhance `agent/enhanced_api.py`
5. **Testing**: Update `agent/test_integration.py`

## 📚 Documentation

- **Backend APIs**: http://127.0.0.1:8000/docs
- **Enhanced APIs**: http://127.0.0.1:8001/docs  
- **Agent System**: `agent/README.md`
- **Family Configuration**: `agent/familyflow/README.md`

---

**🎉 The integrated Calypso-Agent system provides intelligent family coordination with seamless backend integration!**
