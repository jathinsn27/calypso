/**
 * DadAgent (Mike) - Technical Problem Solver & Evening Activity Coordinator
 * Specializes in transportation, technical tasks, sports activities, and evening coordination
 */

import { BaseAgent } from '../base/BaseAgent';
import { 
  DecisionContext, 
  NotificationResponse, 
  TaskNotification,
  Task,
  TaskType
} from '../../types/AgentTypes';

export class DadAgent extends BaseAgent {
  
  protected initializeAgent(): void {
    // Mike's specific preferences and skills
    this.skills = [
      'transportation_logistics',
      'technical_problem_solving',
      'sports_activities_coordination',
      'evening_activities',
      'maintenance_tasks',
      'weekend_planning',
      'emergency_handling',
      'financial_planning'
    ];

    this.voiceEnabled = true;

    // Set default preferences for Mike
    this.preferences = {
      preferredMorningTasks: [
        'technical_fixes',
        'maintenance_tasks',
        'weekend_planning'
      ],
      preferredEveningTasks: [
        'pickup_duties',
        'sports_activities',
        'tech_support',
        'evening_activities',
        'bedtime_stories'
      ],
      workingHours: {
        start: '08:00',
        end: '21:00'
      },
      notificationSettings: {
        enabled: true,
        channels: ['app', 'voice', 'email'],
        quietHours: {
          start: '23:00',
          end: '06:00'
        },
        priority: ['emergency', 'high', 'medium'],
        reminderMinutes: [10, 30, 60]
      },
      voiceSettings: {
        enabled: true,
        language: 'en-US',
        voiceId: 'mike_voice',
        wakeWord: 'Hey Mike'
      },
      delegationRules: [
        {
          condition: 'morning school runs before 8am',
          delegateTo: 'mom',
          priority: 1
        },
        {
          condition: 'educational homework help',
          delegateTo: 'mom',
          priority: 2
        },
        {
          condition: 'high work meeting conflict',
          delegateTo: 'ai',
          priority: 3
        }
      ]
    };

    console.log(`[DadAgent] Mike initialized with ${this.skills.length} skills`);
  }

  /**
   * Mike's decision-making logic for task assignments
   */
  protected async makeDecision(context: DecisionContext): Promise<NotificationResponse> {
    const { task } = context;
    
    // Transportation tasks - high affinity
    if (this.isTransportationTask(task)) {
      if (this.isAvailableAt(task.dueDate || new Date(), 
          new Date((task.dueDate || new Date()).getTime() + task.estimatedDuration * 60000))) {
        return {
          action: 'accept',
          reasoning: 'Transportation task matches my expertise and I am available'
        };
      }
    }

    // Evening tasks - high preference
    if (this.isEveningTask(task)) {
      return {
        action: 'accept',
        reasoning: 'Evening task aligns with my preferred schedule'
      };
    }

    // Technical or maintenance tasks - always accept if available
    if (this.isTechnicalTask(task)) {
      return {
        action: 'accept',
        reasoning: 'Technical task matches my problem-solving skills'
      };
    }

    // Sports activities - high affinity
    if (this.isSportsTask(task)) {
      return {
        action: 'accept',
        reasoning: 'Sports activities are my specialty'
      };
    }

    // Morning educational tasks - delegate to Sarah
    if (this.isMorningEducationalTask(task)) {
      return {
        action: 'delegate',
        delegateTo: 'mom',
        reasoning: 'Morning educational tasks are better handled by Sarah'
      };
    }

    // High workload - let AI decide
    if (this.workload > 8) {
      return {
        action: 'ai_decide',
        reasoning: 'Current workload is high, letting AI optimize assignment'
      };
    }

    // Emergency situations - immediate acceptance
    if (task.priority === 'emergency') {
      return {
        action: 'accept',
        reasoning: 'Emergency situation requires immediate response'
      };
    }

    // Default fallback
    return {
      action: 'ai_decide',
      reasoning: 'Letting AI determine best assignment based on family optimization'
    };
  }

  /**
   * Enhanced auto-response for Mike
   */
  protected async generateAutoResponse(notification: TaskNotification): Promise<NotificationResponse> {
    // Emergency - immediate acceptance if available
    if (notification.priority === 'emergency') {
      return {
        action: 'accept',
        reasoning: 'Emergency situation requires immediate paternal response'
      };
    }

    // Evening hours - high acceptance rate
    if (this.isEveningHours()) {
      const taskType = this.extractTaskType(notification);
      
      if (['pickup', 'dropoff', 'transport'].includes(taskType as string)) {
        return {
          action: 'accept',
          reasoning: 'Evening transportation tasks are my responsibility'
        };
      }
    }

    // Weekend sports activities - always accept
    if (this.isWeekendSportsNotification(notification)) {
      return {
        action: 'accept',
        reasoning: 'Weekend sports coordination is my specialty'
      };
    }

    return await super.generateAutoResponse(notification);
  }

  /**
   * Check if task involves transportation
   */
  private isTransportationTask(task: Task): boolean {
    const transportTypes: TaskType[] = ['pickup', 'dropoff', 'transport'];
    const transportKeywords = ['pickup', 'drop off', 'drive', 'transport', 'car', 'school run'];
    
    return transportTypes.includes(task.type) ||
           transportKeywords.some(keyword => 
             task.title.toLowerCase().includes(keyword) ||
             task.description.toLowerCase().includes(keyword)
           );
  }

  /**
   * Check if task is evening-related
   */
  private isEveningTask(task: Task): boolean {
    const eveningKeywords = ['evening', 'after school', 'pickup', 'dinner', 'bedtime'];
    const taskTime = task.dueDate || new Date();
    const isEveningTime = taskTime.getHours() >= 15 && taskTime.getHours() <= 21;
    
    return isEveningTime || eveningKeywords.some(keyword =>
      task.title.toLowerCase().includes(keyword) ||
      task.description.toLowerCase().includes(keyword)
    );
  }

  /**
   * Check if task is technical/maintenance
   */
  private isTechnicalTask(task: Task): boolean {
    const techKeywords = [
      'fix', 'repair', 'technical', 'computer', 'wifi', 'setup', 
      'maintenance', 'install', 'troubleshoot', 'device', 'tech'
    ];
    
    return techKeywords.some(keyword =>
      task.title.toLowerCase().includes(keyword) ||
      task.description.toLowerCase().includes(keyword)
    );
  }

  /**
   * Check if task is sports-related
   */
  private isSportsTask(task: Task): boolean {
    const sportsKeywords = [
      'soccer', 'football', 'basketball', 'baseball', 'tennis', 
      'swimming', 'practice', 'game', 'match', 'tournament', 'sport'
    ];
    
    return sportsKeywords.some(keyword =>
      task.title.toLowerCase().includes(keyword) ||
      task.description.toLowerCase().includes(keyword)
    );
  }

  /**
   * Check if task is morning educational
   */
  private isMorningEducationalTask(task: Task): boolean {
    const taskTime = task.dueDate || new Date();
    const isMorning = taskTime.getHours() >= 6 && taskTime.getHours() <= 11;
    const isEducational = ['homework', 'study', 'school'].some(keyword =>
      task.title.toLowerCase().includes(keyword) ||
      task.description.toLowerCase().includes(keyword)
    );
    
    return isMorning && isEducational;
  }

  /**
   * Check if currently evening hours
   */
  private isEveningHours(): boolean {
    const now = new Date();
    return now.getHours() >= 15 && now.getHours() <= 21;
  }

  /**
   * Check if notification is for weekend sports
   */
  private isWeekendSportsNotification(notification: TaskNotification): boolean {
    const now = new Date();
    const isWeekend = now.getDay() === 0 || now.getDay() === 6;
    const isSports = this.extractTaskType(notification) === 'activity' ||
                    ['sport', 'game', 'practice', 'match'].some(keyword =>
                      notification.message.toLowerCase().includes(keyword)
                    );
    
    return isWeekend && isSports;
  }

  /**
   * Extract task type from notification
   */
  private extractTaskType(notification: TaskNotification): TaskType | null {
    const content = `${notification.title} ${notification.message}`.toLowerCase();
    
    if (content.includes('pickup') || content.includes('collect')) return 'pickup';
    if (content.includes('dropoff') || content.includes('drop off')) return 'dropoff';
    if (content.includes('transport') || content.includes('drive')) return 'transport';
    if (content.includes('fix') || content.includes('repair')) return 'maintenance';
    if (content.includes('sport') || content.includes('game')) return 'activity';
    
    return null;
  }

  /**
   * Get Mike's specialized task preferences
   */
  public getSpecializations(): string[] {
    return [
      'Transportation and logistics coordination',
      'Technical problem-solving and device troubleshooting',
      'Evening activity coordination (3-9 PM)',
      'Sports activities and weekend events',
      'Home maintenance and repair tasks',
      'Emergency response and crisis handling',
      'Financial planning and budgeting discussions',
      'Weekend family activity planning'
    ];
  }

  /**
   * Get Mike's current availability summary
   */
  public getAvailabilitySummary(): string {
    const workload = this.workload;
    const isEvening = this.isEveningHours();
    const availableSlots = this.getAvailabilityWindow(8);
    
    if (workload >= 8) {
      return `High workload (${workload}/10). ${availableSlots.length} slots available. Best for urgent transport only.`;
    } else if (isEvening) {
      return `${workload >= 5 ? 'Moderate' : 'Low'} workload (${workload}/10). Prime evening hours - excellent for pickups and activities.`;
    } else {
      return `${workload >= 5 ? 'Moderate' : 'Low'} workload (${workload}/10). Available for technical tasks and planning.`;
    }
  }

  /**
   * Handle voice commands specific to Mike
   */
  public async handleVoiceCommand(command: string): Promise<string> {
    const lowerCommand = command.toLowerCase();
    
    if (lowerCommand.includes('pickup') || lowerCommand.includes('transport')) {
      return "I'll handle the pickup! What time and location? I can optimize the route.";
    }
    
    if (lowerCommand.includes('fix') || lowerCommand.includes('repair') || lowerCommand.includes('tech')) {
      return "Technical issue? I'm on it! What exactly needs fixing?";
    }
    
    if (lowerCommand.includes('sport') || lowerCommand.includes('game') || lowerCommand.includes('practice')) {
      return "Sports activity coordination is my specialty! When and where is the event?";
    }
    
    if (lowerCommand.includes('evening') || lowerCommand.includes('after school')) {
      return "Evening coordination coming up! I'm most available after 3 PM for activities.";
    }
    
    if (lowerCommand.includes('emergency') || lowerCommand.includes('urgent')) {
      return "Emergency mode activated! I'm dropping everything to handle this immediately.";
    }
    
    return "I'm here to help with transportation, technical issues, sports, and evening activities. What do you need?";
  }

  /**
   * Get preferred task assignment criteria for Mike
   */
  public getPreferredTaskCriteria(): Record<TaskType, number> {
    return {
      'pickup': 9,
      'dropoff': 9, 
      'transport': 10,
      'maintenance': 10,
      'activity': 8,
      'emergency': 10,
      'homework': 3,
      'study': 2,
      'chore': 6,
      'appointment': 5,
      'shopping': 4,
      'entertainment': 7,
      'tutoring': 2,
      'meeting': 6,
      'call': 7,
      'errands': 6,
      'cleaning': 4,
      'urgent': 9,
      'task': 6,
      'preparation': 7,
      'childcare': 8,
      'coordination': 7
    };
  }
}