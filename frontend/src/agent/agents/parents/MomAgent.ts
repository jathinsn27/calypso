/**
 * MomAgent (Sarah) - Morning Routine Specialist & Educational Support Lead
 * Specializes in school-related tasks, educational support, and morning coordination
 */

import { BaseAgent } from '../base/BaseAgent';
import { 
  DecisionContext, 
  NotificationResponse, 
  TaskNotification,
  Task,
  TaskType
} from '../../types/AgentTypes';

export class MomAgent extends BaseAgent {
  
  protected initializeAgent(): void {
    // Sarah's specific preferences and skills
    this.skills = [
      'educational_support',
      'morning_routine_coordination',
      'school_communication',
      'homework_assistance',
      'medical_appointments',
      'nutrition_planning',
      'creative_activities'
    ];

    this.voiceEnabled = true;

    // Set default preferences for Sarah
    this.preferences = {
      preferredMorningTasks: [
        'school_dropoff',
        'breakfast_prep',
        'morning_routine',
        'homework_check',
        'permission_forms'
      ],
      preferredEveningTasks: [
        'homework_help',
        'bedtime_routine',
        'next_day_prep',
        'school_communication'
      ],
      workingHours: {
        start: '07:00',
        end: '22:00'
      },
      notificationSettings: {
        enabled: true,
        channels: ['app', 'voice', 'email'],
        quietHours: {
          start: '22:30',
          end: '06:30'
        },
        priority: ['emergency', 'high', 'medium'],
        reminderMinutes: [15, 30, 60]
      },
      voiceSettings: {
        enabled: true,
        language: 'en-US',
        voiceId: 'sarah_voice',
        wakeWord: 'Hey Sarah'
      },
      delegationRules: [
        {
          condition: 'evening pickup after 6pm',
          delegateTo: 'dad',
          priority: 1
        },
        {
          condition: 'weekend sports activities',
          delegateTo: 'dad',
          priority: 2
        },
        {
          condition: 'work meeting conflict',
          delegateTo: 'ai',
          priority: 3
        }
      ]
    };

    console.log(`[MomAgent] Sarah initialized with ${this.skills.length} skills`);
  }

  /**
   * Sarah's decision-making logic for task assignments
   */
  protected async makeDecision(context: DecisionContext): Promise<NotificationResponse> {
    const { task } = context;
    
    // Educational tasks - high affinity
    if (this.isEducationalTask(task)) {
      if (this.isAvailableAt(task.dueDate || new Date(), 
          new Date((task.dueDate || new Date()).getTime() + task.estimatedDuration * 60000))) {
        return {
          action: 'accept',
          reasoning: 'Educational task matches my expertise and I am available'
        };
      }
    }

    // Morning tasks - high preference
    if (this.isMorningTask(task) && this.isMorningPerson()) {
      return {
        action: 'accept',
        reasoning: 'Morning task aligns with my preferred schedule'
      };
    }

    // Evening pickups - delegate to Mike if possible
    if (this.isEveningPickup(task)) {
      return {
        action: 'delegate',
        delegateTo: 'dad',
        reasoning: 'Evening pickups are better handled by Mike due to his schedule'
      };
    }

    // High workload - let AI decide
    if (this.workload > 7) {
      return {
        action: 'ai_decide',
        reasoning: 'Current workload is high, letting AI optimize assignment'
      };
    }

    // Medical appointments - always accept if available
    if (this.isMedicalTask(task)) {
      return {
        action: 'accept',
        reasoning: 'Medical appointments require maternal oversight'
      };
    }

    // Default fallback
    return {
      action: 'ai_decide',
      reasoning: 'Letting AI determine best assignment based on family optimization'
    };
  }

  /**
   * Enhanced auto-response for Sarah
   */
  protected async generateAutoResponse(notification: TaskNotification): Promise<NotificationResponse> {
    // Emergency - immediate acceptance if available
    if (notification.priority === 'emergency') {
      return {
        action: 'accept',
        reasoning: 'Emergency situation requires immediate maternal response'
      };
    }

    // During work hours - check task type
    if (this.isDuringWorkHours()) {
      const taskType = this.extractTaskType(notification);
      
      if (taskType === 'pickup' || taskType === 'dropoff') {
        return {
          action: 'delegate',
          delegateTo: 'dad',
          reasoning: 'During work hours, delegating transport to Mike'
        };
      }
    }

    return await super.generateAutoResponse(notification);
  }

  /**
   * Check if task is educational
   */
  private isEducationalTask(task: Task): boolean {
    const educationalTypes: TaskType[] = ['homework', 'study', 'tutoring'];
    const educationalKeywords = ['school', 'homework', 'study', 'teacher', 'education', 'learning'];
    
    return educationalTypes.includes(task.type) ||
           educationalKeywords.some(keyword => 
             task.title.toLowerCase().includes(keyword) ||
             task.description.toLowerCase().includes(keyword)
           );
  }

  /**
   * Check if task is morning-related
   */
  private isMorningTask(task: Task): boolean {
    const morningKeywords = ['morning', 'breakfast', 'school dropoff', 'wake up', 'get ready'];
    const taskTime = task.dueDate || new Date();
    const isMorningTime = taskTime.getHours() >= 6 && taskTime.getHours() <= 10;
    
    return isMorningTime || morningKeywords.some(keyword =>
      task.title.toLowerCase().includes(keyword) ||
      task.description.toLowerCase().includes(keyword)
    );
  }

  /**
   * Check if task is evening pickup
   */
  private isEveningPickup(task: Task): boolean {
    const taskTime = task.dueDate || new Date();
    const isEvening = taskTime.getHours() >= 18;
    const isPickup = task.type === 'pickup' || task.title.toLowerCase().includes('pickup');
    
    return isEvening && isPickup;
  }

  /**
   * Check if task is medical-related
   */
  private isMedicalTask(task: Task): boolean {
    const medicalKeywords = ['doctor', 'dentist', 'hospital', 'medical', 'appointment', 'checkup', 'vaccination'];
    
    return medicalKeywords.some(keyword =>
      task.title.toLowerCase().includes(keyword) ||
      task.description.toLowerCase().includes(keyword)
    );
  }

  /**
   * Check if Sarah is more of a morning person
   */
  private isMorningPerson(): boolean {
    const now = new Date();
    return now.getHours() >= 6 && now.getHours() <= 12;
  }

  /**
   * Check if currently during work hours
   */
  private isDuringWorkHours(): boolean {
    const now = new Date();
    const currentTime = now.getHours() * 100 + now.getMinutes();
    const workStart = this.parseTimeString(this.preferences.workingHours.start);
    const workEnd = this.parseTimeString(this.preferences.workingHours.end);
    
    return currentTime >= workStart && currentTime <= workEnd;
  }

  /**
   * Extract task type from notification
   */
  private extractTaskType(notification: TaskNotification): TaskType | null {
    // This would typically parse the notification content
    // For now, we'll check for common keywords
    const content = `${notification.title} ${notification.message}`.toLowerCase();
    
    if (content.includes('pickup')) return 'pickup';
    if (content.includes('dropoff')) return 'dropoff';
    if (content.includes('homework')) return 'homework';
    if (content.includes('chore')) return 'chore';
    
    return null;
  }

  /**
   * Get Sarah's specialized task preferences
   */
  public getSpecializations(): string[] {
    return [
      'Morning routine coordination (6-10 AM)',
      'Educational support and homework assistance',
      'School communication and parent-teacher interactions', 
      'Medical and health-related appointments',
      'Meal planning and nutrition guidance',
      'Creative activities and art projects',
      'Evening bedtime routines and next-day preparation'
    ];
  }

  /**
   * Get Sarah's current availability summary
   */
  public getAvailabilitySummary(): string {
    const workload = this.workload;
    const availableSlots = this.getAvailabilityWindow(8); // Next 8 hours
    
    if (workload >= 8) {
      return `High workload (${workload}/10). ${availableSlots.length} slots available in next 8 hours.`;
    } else if (workload >= 5) {
      return `Moderate workload (${workload}/10). Generally available for educational and morning tasks.`;
    } else {
      return `Low workload (${workload}/10). Available for most tasks including delegation support.`;
    }
  }

  /**
   * Handle voice commands specific to Sarah
   */
  public async handleVoiceCommand(command: string): Promise<string> {
    const lowerCommand = command.toLowerCase();
    
    if (lowerCommand.includes('homework') || lowerCommand.includes('study')) {
      return "I can help with homework! What subject does the child need assistance with?";
    }
    
    if (lowerCommand.includes('school') || lowerCommand.includes('teacher')) {
      return "I'll handle school-related communications. Should I schedule a call or send an email?";
    }
    
    if (lowerCommand.includes('morning') || lowerCommand.includes('routine')) {
      return "Morning routine is my specialty! What time should we start tomorrow?";
    }
    
    if (lowerCommand.includes('pickup') && lowerCommand.includes('evening')) {
      return "Evening pickup requested. I'll check if Mike is available first, otherwise I can handle it.";
    }
    
    return "I'm here to help with educational, morning routines, and family coordination. What do you need?";
  }
}