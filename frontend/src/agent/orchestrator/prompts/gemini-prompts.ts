/**
 * Enhanced Gemini prompts for FamilyFlow Orchestrator
 * Based on CrewAI best practices and family coordination requirements
 */

import { 
  DecisionContext, 
  Agent, 
  FamilyRule, 
  HistoricalPattern,
  Task,
  TaskType 
} from '../../types/AgentTypes';

export class GeminiPrompts {
  
  /**
   * Main decision prompt template for task assignment
   */
  static createDecisionPrompt(context: DecisionContext): string {
    const {
      task,
      availableAgents,
      currentSchedules,
      familyRules,
      historicalPatterns,
      emergencyContacts,
      currentDateTime
    } = context;

    return `You are the FamilyFlow Orchestrator, an intelligent family coordinator managing the Johnson household with members: Sarah (Mom), Mike (Dad), Emma (12), and Alex (8).

CURRENT CONTEXT:
- Date/Time: ${currentDateTime.toISOString()}
- Task Request: "${task.title}" - ${task.description}
- Priority: ${task.priority}
- Estimated Duration: ${task.estimatedDuration} minutes
- Type: ${task.type}
- Required by: ${task.dueDate?.toISOString() || 'ASAP'}

FAMILY MEMBER STATUS:
${this.formatAgentStatus(availableAgents, currentSchedules)}

FAMILY RULES:
${this.formatFamilyRules(familyRules)}

HISTORICAL PATTERNS:
${this.formatHistoricalPatterns(historicalPatterns, task.type)}

DECISION CRITERIA (in order of importance):
1. **Safety & Age Appropriateness**: Never assign inappropriate tasks (e.g., driving to children)
2. **Availability**: Who is physically available at the required time?
3. **Expertise**: Who has the best skills for this task type?
4. **Workload Balance**: Distribute tasks fairly (aim for equal workload scores)
5. **Proximity**: Who is closest to the location?
6. **Historical Success**: Consider who usually handles similar tasks effectively
7. **Emergency Priority**: Urgent tasks override normal distribution rules
8. **Child Development**: Assign age-appropriate responsibilities to build skills

TASK-SPECIFIC CONSIDERATIONS:
${this.getTaskSpecificGuidance(task)}

FAMILY PREFERENCES:
- Sarah (Mom) excels at: Educational support, morning routines, medical appointments
- Mike (Dad) specializes in: Transportation, technical issues, evening activities, sports
- Emma (12) enjoys: Academic tasks, creative projects, helping with Alex
- Alex (8) can handle: Simple chores, pet care, toy organization (with supervision)

OUTPUT REQUIREMENTS:
Return ONLY a JSON object with this exact format:
{
  "decision": "assign" | "delegate" | "reschedule" | "split" | "reject",
  "primaryAssignee": "Sarah" | "Mike" | "Emma" | "Alex" | null,
  "backupAssignee": "Sarah" | "Mike" | "Emma" | "Alex" | null,
  "reasoning": "Detailed explanation of decision logic and why this person/approach is optimal",
  "confidence": 0.0-1.0,
  "scheduledTime": "ISO timestamp" | null,
  "estimatedCompletion": "ISO timestamp" | null,
  "notifications": [
    {
      "recipient": "Sarah" | "Mike" | "Emma" | "Alex",
      "message": "Notification text with context and options",
      "actionRequired": "approve" | "acknowledge" | "complete_task" | "delegate",
      "priority": "${task.priority}",
      "deadline": "ISO timestamp"
    }
  ],
  "calendarUpdates": [
    {
      "action": "create" | "update" | "delete",
      "agentId": "sarah" | "mike" | "emma" | "alex",
      "eventData": {
        "title": "Event title",
        "start": "ISO timestamp",
        "end": "ISO timestamp",
        "type": "family task type"
      }
    }
  ],
  "followUpTasks": [
    {
      "task": "Follow-up task description",
      "assignee": "Agent name",
      "dueTime": "ISO timestamp",
      "priority": "high" | "medium" | "low"
    }
  ]
}

IMPORTANT CONSTRAINTS:
- Never assign driving/transportation tasks to Emma or Alex
- Medical emergencies always go to parents first
- School pickup/dropoff requires adult supervision
- Tasks requiring money/purchasing need parent approval
- Bedtime is 8 PM for Alex, 9 PM for Emma on school nights
- Work meetings for parents cannot be interrupted except for true emergencies
- Consider school schedules: Monday-Friday 8 AM - 3 PM for children`;
  }

  /**
   * Conflict resolution prompt for scheduling conflicts
   */
  static createConflictResolutionPrompt(
    conflictingTasks: Task[], 
    agents: Agent[], 
    currentTime: Date
  ): string {
    return `FAMILY SCHEDULING CONFLICT RESOLUTION

Current Time: ${currentTime.toISOString()}

CONFLICTING TASKS:
${conflictingTasks.map(task => 
  `- ${task.title} (${task.priority} priority) - Due: ${task.dueDate?.toISOString() || 'ASAP'} - Assigned to: ${task.assignedTo}`
).join('\n')}

AVAILABLE FAMILY MEMBERS:
${agents.map(agent => 
  `- ${agent.name}: Workload ${agent.workload}/10, Available: ${agent.isAvailable ? 'Yes' : 'No'}`
).join('\n')}

RESOLUTION OPTIONS:
1. **Reschedule**: Move non-urgent tasks to better times
2. **Redistribute**: Reassign tasks to less busy family members  
3. **Split**: Break large tasks into smaller parts for multiple people
4. **Prioritize**: Complete highest priority tasks first, defer others
5. **Get Help**: Identify external help options (neighbors, services)

Provide a JSON response with:
{
  "resolution": "reschedule" | "redistribute" | "split" | "prioritize" | "get_help",
  "actions": [
    {
      "taskId": "task identifier",
      "newAssignee": "agent name" | null,
      "newTime": "ISO timestamp" | null,
      "action": "keep" | "move" | "split" | "defer" | "external"
    }
  ],
  "reasoning": "Why this resolution works best for the family",
  "notifications": ["List of people to notify about changes"]
}`;
  }

  /**
   * Educational support prompt for homework help
   */
  static createEducationalSupportPrompt(
    studentName: string,
    subject: string,
    topic: string,
    difficulty: string,
    availableHelpers: Agent[]
  ): string {
    return `EDUCATIONAL SUPPORT REQUEST

Student: ${studentName}
Subject: ${subject}
Topic: ${topic}
Difficulty Level: ${difficulty}

AVAILABLE HELPERS:
${availableHelpers.map(agent => 
  `- ${agent.name}: ${agent.skills.includes('educational_support') ? 'Educational skills ✓' : 'General help'}`
).join('\n')}

SUPPORT OPTIONS:
1. **Parent Tutoring**: Direct help from Mom/Dad
2. **Sibling Help**: Emma helping Alex with simpler topics
3. **AI Assistant**: Gemini-powered study assistance
4. **Study Group**: Connect with classmates
5. **Online Resources**: Curated educational content
6. **Professional Tutor**: For ongoing challenges

Consider:
- Time of day and schedules
- Subject expertise of helpers
- Learning style preferences
- Urgency of the assignment

Provide support recommendation in JSON format:
{
  "recommendedHelper": "helper name or service",
  "supportType": "tutoring" | "explanation" | "practice" | "resource",
  "timeNeeded": "estimated minutes",
  "schedule": "when to provide help",
  "backupOptions": ["alternative helpers"],
  "resources": ["helpful materials or websites"],
  "reasoning": "why this approach works best"
}`;
  }

  /**
   * Format agent status for prompt
   */
  private static formatAgentStatus(agents: Agent[], schedules: any[][]): string {
    return agents.map((agent, index) => {
      const schedule = schedules[index] || [];
      const upcomingEvents = schedule.filter(event => 
        new Date(event.start) > new Date()
      ).slice(0, 3);

      return `${agent.name} (${agent.role}):
  - Workload: ${agent.workload}/10
  - Available: ${agent.isAvailable ? 'Yes' : 'No'}
  - Skills: ${agent.skills.slice(0, 3).join(', ')}
  - Next 3 events: ${upcomingEvents.length > 0 
    ? upcomingEvents.map(e => `${e.title} at ${new Date(e.start).toLocaleTimeString()}`).join('; ')
    : 'None scheduled'}`;
    }).join('\n\n');
  }

  /**
   * Format family rules for prompt
   */
  private static formatFamilyRules(rules: FamilyRule[]): string {
    if (!rules.length) return 'No specific family rules configured.';
    
    return rules
      .filter(rule => rule.active)
      .sort((a, b) => b.priority - a.priority)
      .map(rule => `- ${rule.name}: ${rule.condition} → ${rule.action}`)
      .join('\n');
  }

  /**
   * Format historical patterns for task type
   */
  private static formatHistoricalPatterns(patterns: HistoricalPattern[], taskType: TaskType): string {
    const relevantPatterns = patterns.filter(p => p.taskType === taskType);
    
    if (!relevantPatterns.length) {
      return `No historical data for ${taskType} tasks. Use best judgment based on skills and availability.`;
    }

    return relevantPatterns
      .sort((a, b) => b.successRate - a.successRate)
      .map(pattern => 
        `- ${pattern.preferredAgent}: ${(pattern.successRate * 100).toFixed(0)}% success rate, ` +
        `avg ${pattern.avgCompletionTime} min, best times: ${pattern.timeOfDay.join(', ')}`
      )
      .join('\n');
  }

  /**
   * Get task-specific guidance based on task type
   */
  private static getTaskSpecificGuidance(task: Task): string {
    const guidance: Record<TaskType, string> = {
      'pickup': 'Only adults can drive. Consider traffic, location proximity, and schedule conflicts.',
      'dropoff': 'Only adults can drive. Plan buffer time and confirm pickup arrangements.',
      'transport': 'Adult supervision required. Optimize routes and consider weather conditions.',
      'homework': 'Sarah has educational expertise. Emma can help Alex with simple topics.',
      'study': 'Quiet environment needed. Consider focus time and energy levels.',
      'tutoring': 'Match expertise to subject. Sarah best for academic support.',
      'chore': 'Age-appropriate distribution. Emma and Alex can earn gamification points.',
      'cleaning': 'Can be split among family members. Make it fun for children.',
      'maintenance': 'Mike has technical skills. Some tasks may need adult supervision.',
      'appointment': 'Parent required for medical/official appointments. Check insurance/permissions.',
      'meeting': 'Adults only for important meetings. Children need supervision.',
      'call': 'Consider quiet environment and professional requirements.',
      'shopping': 'Parent supervision for money handling. Can be educational for children.',
      'errands': 'Combine multiple errands for efficiency. Adult supervision as needed.',
      'entertainment': 'Great family bonding opportunity. Consider everyone\'s interests.',
      'activity': 'Match to interests and energy levels. Mike handles sports well.',
      'emergency': 'Safety first. Adults respond immediately. Clear communication essential.',
      'urgent': 'Drop normal priorities. Focus on immediate needs and safety.',
      'task': 'General task assignment. Consider skills, availability, and workload balance.',
      'preparation': 'Planning and setup tasks. Can often be delegated or split among family members.',
      'childcare': 'Child supervision and care. Age-appropriate activities and safety first.',
      'coordination': 'Family organization and planning. Good for developing responsibility in older children.'
    };

    return guidance[task.type] || 'No specific guidance for this task type. Use general family coordination principles.';
  }

  /**
   * Chore distribution prompt for fair assignment
   */
  static createChoreDistributionPrompt(
    availableChores: Task[],
    familyMembers: Agent[],
    currentDate: Date
  ): string {
    const isWeekend = currentDate.getDay() === 0 || currentDate.getDay() === 6;

    return `WEEKLY CHORE DISTRIBUTION - ${isWeekend ? 'Weekend' : 'Weekday'} Schedule

Date: ${currentDate.toLocaleDateString()}

AVAILABLE CHORES:
${availableChores.map(chore => 
  `- ${chore.title}: ${chore.estimatedDuration} min, difficulty: ${chore.priority}`
).join('\n')}

FAMILY WORKLOAD STATUS:
${familyMembers.map(member => 
  `- ${member.name}: Current load ${member.workload}/10, ${member.isAvailable ? 'Available' : 'Busy'}`
).join('\n')}

DISTRIBUTION PRINCIPLES:
1. **Age Appropriateness**: Match chore difficulty to age/ability
2. **Skill Development**: Give children growth opportunities
3. **Fair Balance**: Distribute effort evenly across family
4. **Timing**: Consider school/work schedules
5. **Motivation**: Use gamification for Emma and Alex

CHORE CAPABILITIES:
- Sarah: All chores, specializes in organization and detailed cleaning
- Mike: Heavy lifting, technical tasks, outdoor work
- Emma: Room organization, creative decorating, helping with meal prep
- Alex: Toy pickup, simple sorting, pet feeding (supervised)

Return JSON assignment:
{
  "assignments": [
    {
      "choreName": "chore title",
      "assignedTo": "family member name",
      "scheduledTime": "preferred time",
      "pointsReward": "points for children",
      "helpNeeded": "if supervision required",
      "estimatedDuration": "minutes"
    }
  ],
  "balanceScore": "0-10 rating of fairness",
  "motivationTips": ["ways to make chores more engaging"],
  "reasoning": "why this distribution works for the family"
}`;
  }

  /**
   * Emergency response prompt for urgent situations
   */
  static createEmergencyResponsePrompt(
    emergency: Task,
    availableAdults: Agent[],
    children: Agent[],
    emergencyContacts: any[]
  ): string {
    return `🚨 EMERGENCY RESPONSE COORDINATION 🚨

EMERGENCY: ${emergency.title}
Description: ${emergency.description}
Location: ${emergency.location || 'Not specified'}
Time: ${new Date().toISOString()}

AVAILABLE ADULTS:
${availableAdults.map(adult => 
  `- ${adult.name}: ${adult.isAvailable ? 'Available' : `Busy (load: ${adult.workload}/10)`}`
).join('\n')}

CHILDREN STATUS:
${children.map(child => 
  `- ${child.name}: Needs supervision, current location: ${child.schedule.length ? 'Scheduled activity' : 'Home'}`
).join('\n')}

EMERGENCY CONTACTS:
${emergencyContacts.map(contact => 
  `- ${contact.name} (${contact.relationship}): ${contact.phone}`
).join('\n')}

EMERGENCY PRIORITIES:
1. **Ensure Safety**: Everyone's wellbeing comes first
2. **Adult Response**: Parents handle the emergency directly
3. **Child Care**: Ensure children are supervised and informed appropriately
4. **Communication**: Keep family members and emergency contacts informed
5. **Resource Coordination**: Arrange transportation, medical care, etc.

RESPONSE ACTIONS NEEDED:
- Immediate responder assignment
- Child supervision arrangement
- Communication plan
- Resource mobilization
- Follow-up coordination

Provide immediate response plan:
{
  "primaryResponder": "adult name",
  "backupResponder": "adult name",
  "childSupervision": {
    "supervisor": "who watches children",
    "location": "where children should be",
    "communication": "what to tell children"
  },
  "communications": [
    {
      "recipient": "who to notify",
      "message": "what to say",
      "urgency": "immediate" | "soon" | "update"
    }
  ],
  "resourcesNeeded": ["transportation", "medical", "other services"],
  "timeline": "expected duration and next steps",
  "reasoning": "why this response plan is optimal"
}`;
  }
}