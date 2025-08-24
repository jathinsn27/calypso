# Multi-Agent Family Coordination System

This document describes the new multi-agent family coordination features that have been added to the Calypso project, featuring Gemini 2.5 Flash for intelligent decision-making and native voice interactions.

## 🚀 New Features Overview

### 1. **Convex Backend Functions**
- **User Management**: Complete user profiles, authentication, and family member roles
- **Schedule Management**: Calendar events, conflicts detection, and family scheduling
- **Task Management**: Chores, homework, and task delegation with gamification
- **Notification System**: Real-time notifications with actionable buttons
- **Authentication**: JWT token management and secure access control

### 2. **Python Backend with Gemini Integration**
- **Voice Manager**: Real-time bidirectional audio streaming using Gemini LiveConnect
- **AI Orchestrator**: Intelligent decision-making for family coordination scenarios
- **WebSocket Support**: Real-time communication for voice and notifications
- **FastAPI Endpoints**: RESTful API for family coordination operations

### 3. **Frontend Components**
- **Voice Control**: Microphone input, audio streaming, and Gemini TTS playback
- **Notification Center**: Interactive notifications with Accept/Delegate/AI Decide options
- **Child Interface**: Gamified dashboard with chore management and timers
- **WebSocket Service**: Real-time communication layer

## 🏗️ System Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   React Frontend│    │  Python Backend │    │   Convex DB    │
│                 │    │                 │    │                 │
│ • VoiceControl  │◄──►│ • Gemini Voice  │◄──►│ • Users        │
│ • Notifications │    │ • Orchestrator  │    │ • Events       │
│ • Child Interface│   │ • WebSocket     │    │ • Tasks        │
│ • WebSocket     │    │ • FastAPI       │    │ • Notifications│
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 │
                    ┌─────────────────┐
                    │ Gemini 2.5 Flash│
                    │                 │
                    │ • Voice STT/TTS │
                    │ • AI Decisions  │
                    │ • Orchestration │
                    └─────────────────┘
```

## 🔧 Installation & Setup

### Prerequisites
- Node.js 18+ and npm
- Python 3.8+
- Google Gemini API key
- Convex account and project

### 1. Backend Setup
```bash
cd backend
pip install -r requirements_api.txt
export GOOGLE_GEMINI_API_KEY="your_api_key_here"
python api/main.py
```

### 2. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

### 3. Convex Setup
```bash
# Install Convex CLI
npm install -g convex

# Initialize Convex project
convex init

# Deploy schema and functions
convex deploy
```

## 🎯 Core Features

### **1. Emergency Pick-up Coordination**
- **Scenario**: Child needs immediate pickup from school
- **AI Decision**: Analyzes parent availability, proximity, and workload
- **Output**: Assigns primary and backup parents with reasoning
- **Notifications**: Real-time alerts with Accept/Delegate options

### **2. Task Delegation & Chore Assignment**
- **Scenario**: Weekly household chore distribution
- **AI Decision**: Considers workload balance, age-appropriateness, and fairness
- **Output**: Fair task distribution preventing burnout
- **Gamification**: Point system and progress tracking for children

### **3. Educational Support Management**
- **Scenario**: Child needs homework help
- **AI Decision**: Evaluates parent expertise, availability, and learning needs
- **Output**: Chooses between parent help, AI tutoring, or external tutor
- **Integration**: Seamless scheduling and resource allocation

## 🎤 Voice Integration

### **Gemini Voice Manager**
- **Real-time Audio**: Bidirectional audio streaming via WebSocket
- **Speech-to-Text**: Converts voice input to text for processing
- **Text-to-Speech**: Converts AI responses back to audio
- **Session Management**: Maintains voice sessions for each family member

### **Voice Control Component**
- **Microphone Input**: Captures audio from user's microphone
- **Audio Streaming**: Sends audio to backend in real-time
- **Response Playback**: Plays back Gemini's audio responses
- **Volume Control**: Adjustable audio output levels

## 🧠 AI Orchestrator

### **Decision-Making Framework**
The orchestrator considers these factors in order of importance:

1. **Availability & Proximity (25%)**
   - Who is free and closest?
   - Travel time with 15-minute buffer
   - Current location vs. destination

2. **Workload Balance (30%)**
   - **CRITICAL**: Prevent burnout through fair distribution
   - Current workload scores and recent history
   - Long-term family harmony

3. **Family Rules & Constraints (25%)**
   - Children cannot drive (safety rule)
   - Both parents must approve medical appointments
   - School emergencies override work commitments
   - Respect parent work/non-negotiable times

4. **Task Complexity & Skills (15%)**
   - Match requirements with capabilities
   - Learning opportunities for children
   - Experience and expertise factors

5. **Emergency Priority (5%)**
   - Critical situations get immediate attention
   - Health and safety override all considerations

### **Output Structure**
```json
{
  "decision": "ASSIGN_TO_MOM|ASSIGN_TO_DAD|RESCHEDULE|SPLIT_TASK",
  "primary_assignee": "user_id",
  "backup_assignee": "user_id_or_null",
  "reasoning": "Detailed explanation of decision logic",
  "notifications": [
    {
      "recipient_id": "user_id",
      "message": "Action message",
      "priority": "critical|high|medium|low",
      "buttons": [
        {"label": "Accept", "action": "accept"},
        {"label": "Delegate", "action": "delegate"}
      ]
    }
  ],
  "calendar_updates": [...],
  "follow_up_tasks": [...],
  "confidence_score": 0.95
}
```

## 🎮 Child Interface Features

### **Gamified Dashboard**
- **Points System**: Earn points for completed tasks
- **Level Progression**: Unlock new levels and achievements
- **Streak Tracking**: Daily completion streaks
- **Ranking System**: Family leaderboards and rankings

### **Interactive Chore Management**
- **Accept/Decline**: Children can accept or decline tasks
- **Progress Tracking**: Visual progress indicators
- **Timer Integration**: Built-in timers for task completion
- **Category Icons**: Visual task categorization

### **Real-time Updates**
- **Live Notifications**: Instant task assignments
- **Progress Sync**: Real-time status updates
- **Achievement Alerts**: Celebration of completed tasks

## 📱 Notification System

### **Smart Notifications**
- **Priority Levels**: Critical, High, Medium, Low
- **Actionable Buttons**: Accept, Delegate, AI Decide
- **Real-time Delivery**: Instant notification delivery
- **Status Tracking**: Read, unread, and responded states

### **Parent Controls**
- **Accept**: Take responsibility for the task
- **Delegate**: Assign to another family member
- **AI Decide**: Let the orchestrator make the decision
- **Review**: Examine task details before deciding

## 🔌 API Endpoints

### **WebSocket Endpoints**
- `GET /ws/{agent_id}` - Real-time voice communication

### **REST Endpoints**
- `POST /api/auth/login` - User authentication
- `GET /api/family/members` - Get family members
- `POST /api/orchestrator/emergency` - Handle emergency coordination
- `POST /api/orchestrator/chores` - Distribute weekly chores
- `POST /api/orchestrator/education` - Handle educational support
- `GET /api/voice/sessions` - Get active voice sessions
- `DELETE /api/voice/sessions/{session_id}` - Close voice session

## 🛠️ Development

### **Adding New Scenarios**
1. Extend the `Scenario` class in `orchestrator.py`
2. Add scenario-specific logic in the orchestrator
3. Update the Gemini system prompt
4. Create corresponding frontend components

### **Customizing Voice Behavior**
1. Modify `GeminiVoiceManager` in `gemini_voice.py`
2. Adjust audio encoding and sample rates
3. Customize WebSocket message handling
4. Update frontend audio processing

### **Extending Notifications**
1. Add new notification types in Convex schema
2. Update notification templates
3. Create new action buttons
4. Implement action handlers

## 🚨 Error Handling

### **Fallback Mechanisms**
- **AI Failures**: Fallback to rule-based decisions
- **Voice Issues**: Text-based communication fallback
- **Network Problems**: Offline mode with local caching
- **Service Unavailable**: Graceful degradation

### **Monitoring & Logging**
- **Comprehensive Logging**: All operations logged
- **Error Tracking**: Detailed error reporting
- **Performance Metrics**: Response time monitoring
- **Health Checks**: Service availability monitoring

## 🔒 Security Considerations

### **Authentication & Authorization**
- **JWT Tokens**: Secure token-based authentication
- **Role-based Access**: Parent vs. child permissions
- **Family Isolation**: Data separation between families
- **API Rate Limiting**: Prevent abuse and overload

### **Data Privacy**
- **Voice Encryption**: Secure audio transmission
- **Personal Data**: Minimal data collection
- **Family Control**: Parents control data sharing
- **GDPR Compliance**: Data deletion and export

## 🚀 Future Enhancements

### **Planned Features**
- **Machine Learning**: Improved decision accuracy over time
- **Voice Recognition**: Speaker identification
- **Predictive Analytics**: Anticipate family needs
- **Integration APIs**: Connect with external services
- **Mobile Apps**: Native iOS and Android applications

### **Scalability Improvements**
- **Microservices**: Break down into smaller services
- **Load Balancing**: Distribute traffic across instances
- **Caching**: Redis for improved performance
- **Database Sharding**: Handle larger family networks

## 📚 Additional Resources

- **Convex Documentation**: [https://docs.convex.dev](https://docs.convex.dev)
- **Gemini API**: [https://ai.google.dev/docs](https://ai.google.dev/docs)
- **FastAPI Documentation**: [https://fastapi.tiangolo.com](https://fastapi.tiangolo.com)
- **React WebSocket**: [https://github.com/robtaussig/react-use-websocket](https://github.com/robtaussig/react-use-websocket)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Implement your changes
4. Add tests and documentation
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

**Note**: This system is designed for family use and should be configured with appropriate privacy and security measures. Always test thoroughly in a development environment before deploying to production.
