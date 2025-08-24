/**
 * Notification Templates - Predefined templates for different notification types
 * Provides consistent messaging and formatting across the family coordination system
 */

import { 
  TaskNotification, 
  Task, 
  Agent, 
  NotificationType,
  TaskPriority,
  NotificationAction 
} from '../../types/AgentTypes';

export interface NotificationTemplate {
  type: NotificationType;
  title: string;
  message: string;
  actions: NotificationAction[];
  priority: TaskPriority;
  expirationMinutes?: number;
}

export class NotificationTemplates {
  
  /**
   * Create task assignment notification
   */
  static createTaskAssignment(task: Task, assignee: Agent, requestedBy?: Agent): TaskNotification {
    const isChild = assignee.type === 'child';
    const points = isChild ? this.calculatePointsForTask(task) : 0;
    
    const template = isChild 
      ? this.getChildTaskTemplate(task, points)
      : this.getAdultTaskTemplate(task, requestedBy);

    return {
      id: `task-assign-${Date.now()}-${Math.random()}`,
      taskId: task.id,
      recipientId: assignee.id,
      type: 'task_assignment',
      title: template.title,
      message: template.message,
      actions: template.actions,
      priority: task.priority,
      sentAt: new Date(),
      expiresAt: new Date(Date.now() + (template.expirationMinutes || 60) * 60 * 1000)
    };
  }

  /**
   * Create approval request notification
   */
  static createApprovalRequest(
    task: Task, 
    requestingAgent: Agent, 
    approvingAgent: Agent,
    reason: string
  ): TaskNotification {
    const isEmergency = task.priority === 'emergency';
    
    return {
      id: `approval-${Date.now()}-${Math.random()}`,
      taskId: task.id,
      recipientId: approvingAgent.id,
      type: 'approval_request',
      title: isEmergency ? '🚨 Emergency Approval Needed' : '⚡ Approval Required',
      message: `${requestingAgent.name} needs approval for: ${task.title}\n\nReason: ${reason}\n\nWhat would you like to do?`,
      actions: ['accept', 'delegate', 'ai_decide'],
      priority: isEmergency ? 'emergency' : 'high',
      sentAt: new Date(),
      expiresAt: new Date(Date.now() + (isEmergency ? 15 : 60) * 60 * 1000)
    };
  }

  /**
   * Create delegation request notification
   */
  static createDelegationRequest(
    task: Task, 
    delegatingAgent: Agent, 
    targetAgent: Agent,
    reason?: string
  ): TaskNotification {
    return {
      id: `delegate-${Date.now()}-${Math.random()}`,
      taskId: task.id,
      recipientId: targetAgent.id,
      type: 'delegation_request',
      title: `🤝 Task Delegated to You`,
      message: `${delegatingAgent.name} has asked you to handle: ${task.title}\n\n${reason ? `Reason: ${reason}\n\n` : ''}Can you take this on?`,
      actions: ['accept', 'decline', 'need_help'],
      priority: task.priority,
      sentAt: new Date(),
      expiresAt: new Date(Date.now() + 45 * 60 * 1000)
    };
  }

  /**
   * Create schedule conflict notification
   */
  static createScheduleConflict(
    conflictingTasks: Task[], 
    affectedAgent: Agent
  ): TaskNotification {
    const taskTitles = conflictingTasks.map(t => t.title).join(', ');
    
    return {
      id: `conflict-${Date.now()}-${Math.random()}`,
      taskId: conflictingTasks[0].id,
      recipientId: affectedAgent.id,
      type: 'schedule_conflict',
      title: '⚠️ Schedule Conflict Detected',
      message: `You have overlapping commitments:\n\n${taskTitles}\n\nWould you like help resolving this?`,
      actions: ['ai_decide', 'accept', 'need_help'],
      priority: 'high',
      sentAt: new Date(),
      expiresAt: new Date(Date.now() + 30 * 60 * 1000)
    };
  }

  /**
   * Create emergency alert notification
   */
  static createEmergencyAlert(
    emergency: Task, 
    targetAgent: Agent,
    details: string
  ): TaskNotification {
    return {
      id: `emergency-${Date.now()}-${Math.random()}`,
      taskId: emergency.id,
      recipientId: targetAgent.id,
      type: 'emergency_alert',
      title: '🚨 EMERGENCY ALERT',
      message: `URGENT: ${emergency.title}\n\n${details}\n\nImmediate response required!`,
      actions: ['accept'],
      priority: 'emergency',
      sentAt: new Date(),
      expiresAt: new Date(Date.now() + 5 * 60 * 1000) // 5-minute urgency
    };
  }

  /**
   * Create reminder notification
   */
  static createReminder(
    originalNotification: TaskNotification,
    reminderCount: number = 1
  ): TaskNotification {
    const urgencyEmoji = reminderCount > 2 ? '🔔🔔' : '🔔';
    
    return {
      id: `reminder-${originalNotification.id}-${Date.now()}`,
      taskId: originalNotification.taskId,
      recipientId: originalNotification.recipientId,
      type: 'task_reminder',
      title: `${urgencyEmoji} Reminder: ${originalNotification.title.replace(/^(🔔|⭐|👋)/, '').trim()}`,
      message: `This is reminder #${reminderCount}:\n\n${originalNotification.message}`,
      actions: originalNotification.actions,
      priority: reminderCount > 2 ? 'high' : originalNotification.priority,
      sentAt: new Date(),
      expiresAt: originalNotification.expiresAt
    };
  }

  /**
   * Create completion confirmation notification
   */
  static createCompletionConfirmation(
    task: Task, 
    completingAgent: Agent, 
    requestingAgent?: Agent,
    quality?: 'excellent' | 'good' | 'okay'
  ): TaskNotification {
    const qualityEmoji = quality === 'excellent' ? '⭐⭐⭐' : quality === 'good' ? '⭐⭐' : '⭐';
    const targetAgent = requestingAgent || completingAgent;
    
    return {
      id: `completion-${Date.now()}-${Math.random()}`,
      taskId: task.id,
      recipientId: targetAgent.id,
      type: 'completion_confirmation',
      title: `✅ Task Completed ${qualityEmoji}`,
      message: `${completingAgent.name} has completed: ${task.title}${quality ? `\n\nQuality: ${quality.charAt(0).toUpperCase() + quality.slice(1)} ${qualityEmoji}` : ''}`,
      actions: ['acknowledge'],
      priority: 'medium',
      sentAt: new Date(),
      expiresAt: new Date(Date.now() + 24 * 60 * 60 * 1000) // 24-hour expiry
    };
  }

  /**
   * Create gamification reward notification (for children)
   */
  static createGamificationReward(
    childAgent: Agent,
    rewardType: 'points' | 'badge' | 'level' | 'challenge',
    details: any
  ): TaskNotification {
    let title = '';
    let message = '';
    let emoji = '🎉';

    switch (rewardType) {
      case 'points':
        emoji = '⭐';
        title = `${emoji} You Earned Points!`;
        message = `Awesome work! You earned ${details.points} points!\n\nTotal points: ${details.totalPoints}\nKeep up the great work! 💪`;
        break;
        
      case 'badge':
        emoji = '🎖️';
        title = `${emoji} New Badge Unlocked!`;
        message = `Congratulations! You earned:\n\n🏆 ${details.badge.name}\n${details.badge.description}\n\nYou're doing amazing! ✨`;
        break;
        
      case 'level':
        emoji = '🚀';
        title = `${emoji} Level Up!`;
        message = `WOW! You reached Level ${details.newLevel}! 🌟\n\nYou're getting better and better!\nPoints: ${details.points}`;
        break;
        
      case 'challenge':
        emoji = '🏆';
        title = `${emoji} Challenge Complete!`;
        message = `Amazing! You completed the challenge:\n\n"${details.challenge.name}"\n\nReward: ${details.challenge.reward} points! 🎯`;
        break;
    }

    return {
      id: `reward-${Date.now()}-${Math.random()}`,
      taskId: '', // No specific task
      recipientId: childAgent.id,
      type: 'gamification_reward',
      title,
      message,
      actions: ['acknowledge'],
      priority: 'medium',
      sentAt: new Date(),
      expiresAt: new Date(Date.now() + 48 * 60 * 60 * 1000) // 48-hour expiry
    };
  }

  /**
   * Create educational support notification
   */
  static createEducationalSupport(
    student: Agent,
    subject: string,
    topic: string,
    helper?: Agent
  ): TaskNotification {
    const title = helper ? `📚 Help is Here!` : `📚 Study Support Available`;
    const message = helper 
      ? `${helper.name} is ready to help you with ${subject} - ${topic}!\n\nLet's learn together! 🤓`
      : `Need help with ${subject} - ${topic}?\n\nI can provide study assistance or connect you with someone who can help! 💡`;

    return {
      id: `edu-support-${Date.now()}-${Math.random()}`,
      taskId: '',
      recipientId: student.id,
      type: 'task_assignment',
      title,
      message,
      actions: helper ? ['accept', 'need_help'] : ['accept', 'decline'],
      priority: 'medium',
      sentAt: new Date(),
      expiresAt: new Date(Date.now() + 2 * 60 * 60 * 1000) // 2-hour expiry
    };
  }

  /**
   * Get child-appropriate task template
   */
  private static getChildTaskTemplate(task: Task, points: number): NotificationTemplate {
    const isEmma = Math.random() > 0.5; // This would be determined by actual agent
    const ageAppropriateEmoji = isEmma ? '🌟' : '⭐';
    
    return {
      type: 'task_assignment',
      title: `${ageAppropriateEmoji} New Task for You!`,
      message: `Hi! You have a new task:\n\n"${task.title}"\n\n${task.description}\n\n💫 Points to earn: ${points}\n\nCan you help out?`,
      actions: ['accept', 'need_help', 'decline'],
      priority: task.priority,
      expirationMinutes: 90
    };
  }

  /**
   * Get adult task template
   */
  private static getAdultTaskTemplate(task: Task, requestedBy?: Agent): NotificationTemplate {
    const byWhom = requestedBy ? ` (requested by ${requestedBy.name})` : '';
    
    return {
      type: 'task_assignment',
      title: '📋 New Task Assignment',
      message: `You have been assigned a new task${byWhom}:\n\n"${task.title}"\n\n${task.description}\n\nEstimated time: ${task.estimatedDuration} minutes\n\nWhat would you like to do?`,
      actions: ['accept', 'delegate', 'ai_decide'],
      priority: task.priority,
      expirationMinutes: 60
    };
  }

  /**
   * Calculate points for task (gamification)
   */
  private static calculatePointsForTask(task: Task): number {
    const basePoints: Record<string, number> = {
      'chore': 15,
      'homework': 25,
      'study': 20,
      'cleaning': 10,
      'organization': 12,
      'pet_care': 18,
      'helping': 20
    };

    let points = basePoints[task.type] || 10;
    
    // Priority multiplier
    if (task.priority === 'high') points *= 1.5;
    else if (task.priority === 'emergency') points *= 2;
    
    return Math.round(points);
  }

  /**
   * Create custom notification from template
   */
  static createCustomNotification(
    template: Partial<NotificationTemplate>,
    recipientId: string,
    taskId?: string
  ): TaskNotification {
    return {
      id: `custom-${Date.now()}-${Math.random()}`,
      taskId: taskId || '',
      recipientId,
      type: template.type || 'task_assignment',
      title: template.title || 'Notification',
      message: template.message || '',
      actions: template.actions || ['acknowledge'],
      priority: template.priority || 'medium',
      sentAt: new Date(),
      expiresAt: template.expirationMinutes 
        ? new Date(Date.now() + template.expirationMinutes * 60 * 1000)
        : undefined
    };
  }

  /**
   * Get notification template by type
   */
  static getTemplate(type: NotificationType): Partial<NotificationTemplate> {
    const templates: Record<NotificationType, Partial<NotificationTemplate>> = {
      'task_assignment': {
        title: '📋 New Task',
        actions: ['accept', 'delegate', 'decline'],
        expirationMinutes: 60
      },
      'task_reminder': {
        title: '🔔 Task Reminder',
        actions: ['accept', 'delegate', 'ai_decide'],
        expirationMinutes: 30
      },
      'task_update': {
        title: '📝 Task Update',
        actions: ['acknowledge'],
        expirationMinutes: 120
      },
      'approval_request': {
        title: '⚡ Approval Required',
        actions: ['accept', 'delegate', 'ai_decide'],
        priority: 'high',
        expirationMinutes: 30
      },
      'delegation_request': {
        title: '🤝 Task Delegated',
        actions: ['accept', 'decline', 'need_help'],
        expirationMinutes: 45
      },
      'schedule_conflict': {
        title: '⚠️ Schedule Conflict',
        actions: ['ai_decide', 'accept', 'need_help'],
        priority: 'high',
        expirationMinutes: 30
      },
      'emergency_alert': {
        title: '🚨 EMERGENCY',
        actions: ['accept'],
        priority: 'emergency',
        expirationMinutes: 5
      },
      'completion_confirmation': {
        title: '✅ Task Complete',
        actions: ['acknowledge'],
        expirationMinutes: 1440 // 24 hours
      },
      'gamification_reward': {
        title: '🎉 Reward Earned!',
        actions: ['acknowledge'],
        expirationMinutes: 2880 // 48 hours
      },
      'urgent': {
        title: '⚡ URGENT',
        actions: ['accept', 'delegate', 'ai_decide'],
        priority: 'high',
        expirationMinutes: 15
      }
    };

    return templates[type] || {};
  }

  /**
   * Format notification for specific agent type
   */
  static formatForAgent(notification: TaskNotification, agent: Agent): TaskNotification {
    if (agent.type === 'child') {
      return this.formatForChild(notification, agent);
    } else {
      return this.formatForAdult(notification, agent);
    }
  }

  /**
   * Format notification for child (simplified language, emojis, gamification)
   */
  private static formatForChild(notification: TaskNotification, child: Agent): TaskNotification {
    const isAlex = child.role === 'child2'; // 8-year-old
    
    // Simplify language for younger children
    let simplifiedMessage = notification.message;
    if (isAlex) {
      simplifiedMessage = simplifiedMessage
        .replace(/coordinate/g, 'help with')
        .replace(/assistance/g, 'help')
        .replace(/complete/g, 'do')
        .replace(/estimated time/g, 'it should take about');
    }

    return {
      ...notification,
      message: simplifiedMessage,
      actions: isAlex 
        ? ['accept', 'need_help', 'decline'] // Simplified options for 8-year-old
        : notification.actions
    };
  }

  /**
   * Format notification for adult (professional tone, detailed options)
   */
  private static formatForAdult(notification: TaskNotification, adult: Agent): TaskNotification {
    // Adults get full information and all action options
    return notification;
  }

  /**
   * Create bulk notifications for multiple recipients
   */
  static createBulkNotification(
    template: Partial<NotificationTemplate>,
    recipients: Agent[],
    taskId?: string
  ): TaskNotification[] {
    return recipients.map(recipient => 
      this.createCustomNotification(template, recipient.id, taskId)
    );
  }
}