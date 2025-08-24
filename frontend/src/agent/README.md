# Multi-Agent Family Coordination System

A sophisticated AI-powered family coordination system that integrates with the existing Calypso calendar application. This system uses specialized agents for each family member, intelligent task assignment, and real-time notifications to optimize family logistics.

## System Architecture

```
├── agents/                 # Individual family member agents
│   ├── base/              # Base agent functionality
│   ├── parents/           # Parent agents (Mom & Dad)
│   └── children/          # Child agents (Emma & Alex)
├── orchestrator/          # Central coordination intelligence
│   └── prompts/          # Gemini AI prompts
├── notifications/         # Real-time notification system
│   └── templates/        # Notification templates
├── integration/          # Calypso integration bridge
├── analytics/            # Family metrics and insights
├── types/               # TypeScript type definitions
└── test/               # Demo and testing system
```

## Key Features

### 🤖 Intelligent Agent System
- **MomAgent (Sarah)**: Morning routines, educational support, medical coordination
- **DadAgent (Mike)**: Transportation, technical tasks, evening activities
- **EmmaAgent (12)**: Academic excellence, creative projects, helping siblings
- **AlexAgent (8)**: Simple chores, pet care, gamified tasks

### 🧠 FamilyFlow Orchestrator
- Enhanced Gemini AI integration for decision-making
- Real-time conflict resolution
- Historical pattern learning
- Emergency response protocols

### 🔔 Smart Notification System
- Multi-channel delivery (app, email)
- Quiet hours and priority filtering
- Automatic reminders and escalation
- Parent approval workflows

### 🎮 Gamification for Children
- Points, badges, and level system
- Age-appropriate challenges
- Reward redemption system
- Progress tracking and celebrations

### 📊 Analytics Dashboard
- Task distribution metrics
- Workload balance monitoring
- Response time analysis
- Family efficiency insights

## Quick Start

### 1. Initialize the Agent System

```typescript
import { AgentSystem } from './agent/AgentSystem';
import { CalypsoIntegration } from './agent/integration/CalypsoIntegration';
import { FAMILY_MEMBERS } from './constants';

// Create agent system
const agentSystem = new AgentSystem({
  enableNotifications: true,
  enableGamification: true,
  debugMode: false,
  integrationMode: 'calypso'
});

// Create integration bridge
const integration = new CalypsoIntegration(agentSystem);

// Initialize with your family members
await integration.initialize(FAMILY_MEMBERS);
```

### 2. Assign Tasks

```typescript
// Simple task assignment
const decision = await agentSystem.assignTask({
  title: 'Pick up Alex from soccer practice',
  description: 'Practice ends at 4:30 PM',
  type: 'pickup',
  priority: 'high',
  dueDate: new Date('2025-01-20T16:30:00'),
  location: 'Memorial Park Soccer Fields'
});

console.log(`Task assigned to: ${decision.primaryAssignee}`);
console.log(`Reasoning: ${decision.reasoning}`);
```

### 3. Handle Emergencies

```typescript
// Emergency response
const emergencyResponse = await agentSystem.handleEmergency({
  title: 'Child fell at school - immediate pickup needed',
  description: 'School nurse called, not serious but needs to go home',
  type: 'emergency',
  location: 'Roosevelt Elementary School'
});

// System automatically assigns to best available parent
```

### 4. Process Chat Messages

```typescript
// Enhanced chat integration
const response = await integration.processChatMessage(
  'Who can help Emma with her math homework tonight?',
  familyCalendars,
  new Date()
);

// Returns structured response with agent assignments
```

### 5. Monitor Family Analytics

```typescript
// Get comprehensive family metrics
const analytics = agentSystem.getFamilyAnalytics();

console.log(`Task completion rate: ${analytics.completedTasks}/${analytics.totalTasks}`);
console.log(`Family efficiency score: ${analytics.efficiencyScore}/10`);
console.log(`Workload distribution:`, analytics.workloadDistribution);
```

## Agent Specializations

### Sarah (Mom Agent)
- **Strengths**: Educational support, morning routines, medical appointments
- **Preferred Times**: 7 AM - 10 AM (mornings), educational tasks anytime
- **Voice Commands**: "Hey Sarah, can you help with homework?"
- **Decision Logic**: Prioritizes educational tasks, delegates evening pickups to Mike

### Mike (Dad Agent)  
- **Strengths**: Transportation, technical issues, evening activities, sports
- **Preferred Times**: 3 PM - 9 PM (evenings), technical tasks anytime
- **Voice Commands**: "Hey Mike, we need a pickup at 6 PM"
- **Decision Logic**: Handles transportation efficiently, fixes technical problems immediately

### Emma (12-year-old Agent)
- **Capabilities**: Academic tasks, creative projects, helping Alex
- **Gamification**: Points for completed tasks, badges for achievements
- **Learning**: Can handle age-appropriate responsibilities
- **UI**: Child-friendly notifications with emojis and encouragement

### Alex (8-year-old Agent)
- **Capabilities**: Simple chores, pet care, toy organization
- **Gamification**: Frequent rewards, visual progress tracking
- **Supervision**: Requires adult approval for complex tasks
- **UI**: Very simple interface with large buttons and fun graphics

## Integration with Calypso

The agent system seamlessly integrates with existing Calypso components:

### Chat Integration
```typescript
// Existing chat messages are enhanced with agent intelligence
integration.onChatMessage((message) => {
  // Handle agent responses in existing chat UI
  addMessageToChat(message);
});
```

### Calendar Integration
```typescript
// Agent decisions automatically update calendars
integration.onCalendarEvent((event, action) => {
  if (action === 'create') {
    addEventToCalendar(event);
  }
});
```

### Notification Integration
```typescript
// Agent notifications appear as native app notifications
integration.onNotificationReceived((notification) => {
  showNotificationPopup(notification);
});
```

## Testing and Demo

### Run Complete Demo
```typescript
import { AgentSystemDemo } from './agent/test/AgentSystemDemo';

const demo = new AgentSystemDemo();
await demo.runDemo();

// Runs all scenarios and shows detailed analytics
```

### Run Specific Scenarios
```typescript
// Test individual scenarios
await demo.runSpecificScenario('pickup');     // Transportation coordination
await demo.runSpecificScenario('homework');   // Educational support
await demo.runSpecificScenario('emergency');  // Emergency response
await demo.runSpecificScenario('chores');     // Weekend chore distribution
```

### Browser Console Testing
Open browser console and run:
```javascript
// Create demo instance
const demo = window.createAgentDemo();

// Run full demo
await demo.runDemo();

// Get current family status
console.log(demo.getFamilyStatus());
```

## Configuration Options

### Agent System Config
```typescript
const config = {
  enableNotifications: true,    // Real-time notifications
  enableGamification: true,     // Points/badges for children
  debugMode: false,            // Detailed logging
  integrationMode: 'calypso'   // Integration type
};
```

### Integration Config
```typescript
const integrationConfig = {
  enableChatIntegration: true,      // Enhance chat with agents
  enableCalendarIntegration: true,  // Sync with calendar events
  enableNotificationPopups: true,   // Show UI notifications
  debugMode: false                  // Debug integration
};
```

## Advanced Features

### Custom Task Types
```typescript
// Define custom task types for your family
await agentSystem.assignTask({
  title: 'Weekly family meeting preparation',
  type: 'family_coordination',
  priority: 'medium',
  requirements: [
    { type: 'skill', value: 'organization', required: true },
    { type: 'time', value: '30 minutes', required: true }
  ]
});
```

### Family Rules
```typescript
// Add custom family rules that influence decisions
const customRule = {
  id: 'bedtime_protection',
  name: 'Bedtime Protection',
  condition: 'after 8 PM on school nights',
  action: 'do not assign tasks to children',
  priority: 9,
  active: true
};
```

### Historical Learning
The system learns from past decisions and improves assignment accuracy over time.

### Conflict Resolution
Automatically detects and resolves scheduling conflicts using AI optimization.

### Emergency Protocols
Specialized handling for urgent situations with immediate parent notification.

## Troubleshooting

### Common Issues

1. **Agent not responding to tasks**
   - Check agent availability status
   - Verify notification preferences
   - Check for quiet hours settings

2. **Tasks not being assigned optimally**
   - Review family rules configuration
   - Check agent skill definitions
   - Verify historical pattern data

3. **Notifications not being delivered**
   - Confirm notification channels are enabled
   - Check quiet hours settings
   - Verify agent preferences

### Debug Mode
Enable debug mode for detailed logging:
```typescript
const agentSystem = new AgentSystem({ debugMode: true });
```

## Performance Metrics

The system tracks comprehensive metrics:
- Task completion rates by family member
- Average response times
- Workload distribution balance
- Conflict resolution success rate
- Family satisfaction scores
- Gamification engagement levels

## Future Enhancements

Planned features for future releases:
- Voice integration (currently disabled per user request)
- Weather and traffic integration for scheduling
- School district integration for automatic event sync
- Extended family member support
- Machine learning optimization
- Mobile app companion

## Support

For issues or questions:
1. Check the demo system for examples
2. Review debug logs in console
3. Examine agent states and metrics
4. Test with simplified scenarios first

---

**Built with ❤️ for the Johnson Family**
*Making family coordination intelligent, efficient, and fun!*