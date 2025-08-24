/**
 * NotificationManager - Handles real-time notifications for family members
 * Manages different notification types, channels, and response handling
 */

import {
  TaskNotification,
  NotificationResponse,
  Agent,
  NotificationType,
  TaskPriority,
  NotificationAction
} from '../types/AgentTypes';

export interface NotificationChannel {
  id: string;
  name: string;
  enabled: boolean;
  supports: NotificationType[];
}

export interface NotificationPreferences {
  agentId: string;
  channels: string[]; // channel IDs
  quietHours: { start: string; end: string };
  priorities: TaskPriority[];
  autoRespond: boolean;
  reminderFrequency: number; // minutes
}

export class NotificationManager {
  private notifications: Map<string, TaskNotification> = new Map();
  private channels: Map<string, NotificationChannel> = new Map();
  private preferences: Map<string, NotificationPreferences> = new Map();
  private responseHandlers: Map<string, Function> = new Map();
  private reminderTimers: Map<string, NodeJS.Timeout> = new Map();
  private eventListeners: Map<string, Function[]> = new Map();

  constructor() {
    this.initializeChannels();
    console.log('[NotificationManager] Initialized with real-time notification system');
  }

  /**
   * Initialize available notification channels
   */
  private initializeChannels(): void {
    const channels: NotificationChannel[] = [
      {
        id: 'app',
        name: 'App Notifications',
        enabled: true,
        supports: [
          'task_assignment', 'task_reminder', 'task_update',
          'approval_request', 'delegation_request', 'schedule_conflict',
          'completion_confirmation', 'gamification_reward'
        ]
      },
      {
        id: 'email',
        name: 'Email',
        enabled: true,
        supports: [
          'task_assignment', 'approval_request', 'schedule_conflict',
          'emergency_alert'
        ]
      },
      {
        id: 'sms',
        name: 'SMS',
        enabled: false, // Would require SMS service integration
        supports: ['emergency_alert', 'urgent', 'approval_request']
      }
    ];

    channels.forEach(channel => {
      this.channels.set(channel.id, channel);
    });
  }

  /**
   * Set notification preferences for an agent
   */
  public setPreferences(agentId: string, preferences: Partial<NotificationPreferences>): void {
    const currentPrefs = this.preferences.get(agentId) || {
      agentId,
      channels: ['app'],
      quietHours: { start: '22:00', end: '07:00' },
      priorities: ['emergency', 'high', 'medium'],
      autoRespond: false,
      reminderFrequency: 30
    };

    const updatedPrefs = { ...currentPrefs, ...preferences };
    this.preferences.set(agentId, updatedPrefs);
    console.log(`[NotificationManager] Updated preferences for ${agentId}`);
  }

  /**
   * Send notification to agent through appropriate channels
   */
  public async sendNotification(notification: TaskNotification): Promise<void> {
    console.log(`[NotificationManager] Sending notification: ${notification.title} to ${notification.recipientId}`);
    
    try {
      // Store notification
      this.notifications.set(notification.id, notification);
      
      // Get agent preferences
      const prefs = this.preferences.get(notification.recipientId);
      if (!prefs) {
        console.warn(`[NotificationManager] No preferences found for ${notification.recipientId}`);
        return;
      }

      // Check if agent should receive this priority level
      if (!prefs.priorities.includes(notification.priority)) {
        console.log(`[NotificationManager] Notification filtered by priority preference: ${notification.priority}`);
        return;
      }

      // Check quiet hours (except for emergencies)
      if (notification.priority !== 'emergency' && this.isInQuietHours(prefs)) {
        console.log(`[NotificationManager] Notification queued due to quiet hours`);
        this.queueForLater(notification);
        return;
      }

      // Send through each enabled channel
      for (const channelId of prefs.channels) {
        const channel = this.channels.get(channelId);
        if (channel && channel.enabled && channel.supports.includes(notification.type)) {
          await this.sendThroughChannel(notification, channel);
        }
      }

      // Set up reminders if needed
      this.scheduleReminders(notification, prefs);

      // Emit notification sent event
      this.emit('notificationSent', { notification, preferences: prefs });

    } catch (error) {
      console.error('[NotificationManager] Failed to send notification:', error);
      throw error;
    }
  }

  /**
   * Handle response from agent to notification
   */
  public async handleResponse(
    notificationId: string, 
    response: NotificationResponse
  ): Promise<void> {
    const notification = this.notifications.get(notificationId);
    if (!notification) {
      console.warn(`[NotificationManager] Notification not found: ${notificationId}`);
      return;
    }

    console.log(`[NotificationManager] Handling response: ${response.action} for ${notification.title}`);

    // Update notification with response
    notification.response = response;
    notification.respondedAt = new Date();

    // Clear any pending reminders
    this.clearReminders(notificationId);

    // Call registered response handler
    const handler = this.responseHandlers.get(notification.type);
    if (handler) {
      await handler(notification, response);
    }

    // Emit response event
    this.emit('responseReceived', { notification, response });

    // Handle specific response actions
    await this.processResponseAction(notification, response);
  }

  /**
   * Process response action (delegate, escalate, etc.)
   */
  private async processResponseAction(
    notification: TaskNotification, 
    response: NotificationResponse
  ): Promise<void> {
    switch (response.action) {
      case 'delegate':
        if (response.delegateTo) {
          await this.delegateTask(notification, response.delegateTo);
        }
        break;

      case 'ai_decide':
        await this.escalateToAI(notification);
        break;

      case 'need_help':
        await this.requestHelp(notification);
        break;

      case 'decline':
        if (response.alternativeTime) {
          await this.rescheduleNotification(notification, response.alternativeTime);
        } else {
          await this.findAlternativeAssignee(notification);
        }
        break;
    }
  }

  /**
   * Delegate task to another family member
   */
  private async delegateTask(notification: TaskNotification, delegateToId: string): Promise<void> {
    const delegatedNotification: TaskNotification = {
      ...notification,
      id: `delegated-${Date.now()}`,
      recipientId: delegateToId,
      title: `Delegated: ${notification.title}`,
      message: `This task was delegated to you: ${notification.message}`,
      type: 'delegation_request',
      sentAt: new Date()
    };

    await this.sendNotification(delegatedNotification);
    console.log(`[NotificationManager] Task delegated from ${notification.recipientId} to ${delegateToId}`);
  }

  /**
   * Escalate to AI for decision making
   */
  private async escalateToAI(notification: TaskNotification): Promise<void> {
    console.log(`[NotificationManager] Escalating to AI: ${notification.title}`);
    this.emit('escalateToAI', { notification });
  }

  /**
   * Request help for task
   */
  private async requestHelp(notification: TaskNotification): Promise<void> {
    // Find appropriate helper (parent if child needs help)
    const helpRequestNotification: TaskNotification = {
      ...notification,
      id: `help-${Date.now()}`,
      recipientId: this.findBestHelper(notification.recipientId),
      title: `Help Requested: ${notification.title}`,
      message: `Someone needs help with: ${notification.message}`,
      type: 'approval_request',
      sentAt: new Date()
    };

    await this.sendNotification(helpRequestNotification);
  }

  /**
   * Send notification through specific channel
   */
  private async sendThroughChannel(
    notification: TaskNotification, 
    channel: NotificationChannel
  ): Promise<void> {
    console.log(`[NotificationManager] Sending via ${channel.name}: ${notification.title}`);
    
    switch (channel.id) {
      case 'app':
        await this.sendAppNotification(notification);
        break;
        
      case 'email':
        await this.sendEmailNotification(notification);
        break;
        
      case 'sms':
        await this.sendSMSNotification(notification);
        break;
        
      default:
        console.warn(`[NotificationManager] Unknown channel: ${channel.id}`);
    }
  }

  /**
   * Send app notification (real-time)
   */
  private async sendAppNotification(notification: TaskNotification): Promise<void> {
    // This would integrate with real-time system (Convex, WebSocket, etc.)
    const appNotification = {
      id: notification.id,
      type: notification.type,
      title: notification.title,
      message: notification.message,
      actions: notification.actions,
      priority: notification.priority,
      timestamp: notification.sentAt,
      expiresAt: notification.expiresAt,
      metadata: {
        taskId: notification.taskId,
        originalNotification: notification
      }
    };

    // Emit for real-time delivery
    this.emit('appNotification', {
      recipientId: notification.recipientId,
      notification: appNotification
    });

    console.log(`[NotificationManager] App notification queued for delivery`);
  }

  /**
   * Send email notification
   */
  private async sendEmailNotification(notification: TaskNotification): Promise<void> {
    // This would integrate with email service
    console.log(`[NotificationManager] Email notification would be sent: ${notification.title}`);
  }

  /**
   * Send SMS notification  
   */
  private async sendSMSNotification(notification: TaskNotification): Promise<void> {
    // This would integrate with SMS service
    console.log(`[NotificationManager] SMS notification would be sent: ${notification.title}`);
  }

  /**
   * Schedule reminder notifications
   */
  private scheduleReminders(
    notification: TaskNotification, 
    preferences: NotificationPreferences
  ): void {
    if (notification.expiresAt && preferences.reminderFrequency > 0) {
      const reminderInterval = preferences.reminderFrequency * 60 * 1000; // Convert to milliseconds
      const now = new Date();
      const expiry = notification.expiresAt;
      const timeUntilExpiry = expiry.getTime() - now.getTime();

      // Schedule reminders at intervals until expiry
      let reminderTime = reminderInterval;
      while (reminderTime < timeUntilExpiry) {
        const timer = setTimeout(() => {
          this.sendReminder(notification);
        }, reminderTime);
        
        this.reminderTimers.set(`${notification.id}-${reminderTime}`, timer);
        reminderTime += reminderInterval;
      }
    }
  }

  /**
   * Send reminder notification
   */
  private async sendReminder(notification: TaskNotification): Promise<void> {
    if (notification.respondedAt) {
      return; // Already responded, no need for reminder
    }

    const reminderNotification: TaskNotification = {
      ...notification,
      id: `reminder-${notification.id}-${Date.now()}`,
      title: `Reminder: ${notification.title}`,
      message: `This is a reminder: ${notification.message}`,
      type: 'task_reminder'
    };

    await this.sendNotification(reminderNotification);
  }

  /**
   * Clear all reminders for a notification
   */
  private clearReminders(notificationId: string): void {
    const timersToRemove: string[] = [];
    
    for (const [timerId, timer] of this.reminderTimers.entries()) {
      if (timerId.startsWith(notificationId)) {
        clearTimeout(timer);
        timersToRemove.push(timerId);
      }
    }
    
    timersToRemove.forEach(timerId => {
      this.reminderTimers.delete(timerId);
    });
  }

  /**
   * Check if currently in quiet hours
   */
  private isInQuietHours(preferences: NotificationPreferences): boolean {
    const now = new Date();
    const currentTime = now.getHours() * 100 + now.getMinutes();
    
    const startTime = this.parseTimeString(preferences.quietHours.start);
    const endTime = this.parseTimeString(preferences.quietHours.end);
    
    if (startTime <= endTime) {
      // Same day quiet hours (e.g., 14:00 - 16:00)
      return currentTime >= startTime && currentTime <= endTime;
    } else {
      // Overnight quiet hours (e.g., 22:00 - 07:00)
      return currentTime >= startTime || currentTime <= endTime;
    }
  }

  /**
   * Parse time string to number format (HHMM)
   */
  private parseTimeString(timeStr: string): number {
    const [hours, minutes] = timeStr.split(':').map(Number);
    return hours * 100 + minutes;
  }

  /**
   * Queue notification for later delivery
   */
  private queueForLater(notification: TaskNotification): void {
    // This would queue the notification for delivery after quiet hours
    console.log(`[NotificationManager] Notification queued for later delivery: ${notification.title}`);
  }

  /**
   * Find best helper for agent needing assistance
   */
  private findBestHelper(agentId: string): string {
    // Simple logic: children get help from parents, parents help each other
    // In real implementation, this would be more sophisticated
    if (agentId === 'emma' || agentId === 'alex') {
      return 'sarah'; // Mom typically helps children first
    }
    return agentId === 'sarah' ? 'mike' : 'sarah'; // Parents help each other
  }

  /**
   * Reschedule notification for alternative time
   */
  private async rescheduleNotification(
    notification: TaskNotification, 
    newTime: Date
  ): Promise<void> {
    const rescheduledNotification: TaskNotification = {
      ...notification,
      id: `rescheduled-${Date.now()}`,
      title: `Rescheduled: ${notification.title}`,
      sentAt: newTime,
      expiresAt: new Date(newTime.getTime() + 60 * 60 * 1000) // 1 hour expiry
    };

    console.log(`[NotificationManager] Rescheduling notification for ${newTime.toISOString()}`);
    
    // Schedule for future delivery
    const delay = newTime.getTime() - Date.now();
    if (delay > 0) {
      setTimeout(() => {
        this.sendNotification(rescheduledNotification);
      }, delay);
    }
  }

  /**
   * Find alternative assignee when task is declined
   */
  private async findAlternativeAssignee(notification: TaskNotification): Promise<void> {
    console.log(`[NotificationManager] Finding alternative assignee for: ${notification.title}`);
    this.emit('findAlternative', { notification });
  }

  /**
   * Register response handler for notification type
   */
  public registerResponseHandler(type: NotificationType, handler: Function): void {
    this.responseHandlers.set(type, handler);
  }

  /**
   * Get all notifications for an agent
   */
  public getNotificationsForAgent(agentId: string): TaskNotification[] {
    return Array.from(this.notifications.values())
      .filter(n => n.recipientId === agentId)
      .sort((a, b) => b.sentAt.getTime() - a.sentAt.getTime());
  }

  /**
   * Get notification by ID
   */
  public getNotification(id: string): TaskNotification | undefined {
    return this.notifications.get(id);
  }

  /**
   * Mark notification as read
   */
  public markAsRead(notificationId: string): void {
    const notification = this.notifications.get(notificationId);
    if (notification) {
      notification.readAt = new Date();
      this.emit('notificationRead', { notification });
    }
  }

  /**
   * Get notification statistics
   */
  public getStatistics(): object {
    const notifications = Array.from(this.notifications.values());
    const total = notifications.length;
    const unread = notifications.filter(n => !n.readAt).length;
    const responded = notifications.filter(n => n.respondedAt).length;
    const byType = notifications.reduce((acc, n) => {
      acc[n.type] = (acc[n.type] || 0) + 1;
      return acc;
    }, {} as Record<string, number>);

    return {
      total,
      unread,
      responded,
      responseRate: total > 0 ? responded / total : 0,
      byType,
      activeChannels: Array.from(this.channels.values()).filter(c => c.enabled).length
    };
  }

  // Event system
  public on(event: string, listener: Function): void {
    if (!this.eventListeners.has(event)) {
      this.eventListeners.set(event, []);
    }
    this.eventListeners.get(event)!.push(listener);
  }

  public off(event: string, listener: Function): void {
    const listeners = this.eventListeners.get(event);
    if (listeners) {
      const index = listeners.indexOf(listener);
      if (index > -1) {
        listeners.splice(index, 1);
      }
    }
  }

  private emit(event: string, data: any): void {
    const listeners = this.eventListeners.get(event);
    if (listeners) {
      listeners.forEach(listener => listener(data));
    }
  }

  /**
   * Cleanup method
   */
  public cleanup(): void {
    // Clear all timers
    this.reminderTimers.forEach(timer => clearTimeout(timer));
    this.reminderTimers.clear();
    
    // Clear event listeners
    this.eventListeners.clear();
    
    console.log('[NotificationManager] Cleanup completed');
  }
}