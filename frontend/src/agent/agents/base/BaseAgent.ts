/**
 * BaseAgent - Foundation class for all family member agents
 * Provides common functionality for schedule management, notifications, and decision-making
 */

import { 
  Agent, 
  AgentState, 
  Task, 
  TaskNotification, 
  NotificationResponse,
  ScheduleEntry,
  PerformanceMetrics,
  DecisionContext
} from '../../types/AgentTypes';

export abstract class BaseAgent implements Agent {
  // Agent Properties
  public readonly id: string;
  public readonly name: string;
  public readonly type: 'parent' | 'child';
  public readonly role: 'mom' | 'dad' | 'child1' | 'child2';
  public readonly avatar: string;
  public preferences: Agent['preferences'];
  public schedule: ScheduleEntry[] = [];
  public workload: number = 0;
  public isAvailable: boolean = true;
  public lastActive: Date = new Date();
  public skills: string[] = [];
  public voiceEnabled: boolean = false;

  // State Management
  protected currentTasks: Task[] = [];
  protected notifications: TaskNotification[] = [];
  protected performanceMetrics: PerformanceMetrics = {
    tasksCompleted: 0,
    avgCompletionTime: 0,
    onTimeRate: 1.0,
    approvalRate: 1.0,
    delegationRate: 0,
    aiDecideRate: 0,
    satisfactionScore: 5.0
  };

  // Event Listeners
  protected eventListeners: Map<string, Function[]> = new Map();

  constructor(agentData: Omit<Agent, 'lastActive' | 'getState'>) {
    this.id = agentData.id;
    this.name = agentData.name;
    this.type = agentData.type;
    this.role = agentData.role;
    this.avatar = agentData.avatar;
    this.preferences = agentData.preferences;
    this.schedule = agentData.schedule || [];
    this.workload = agentData.workload || 0;
    this.isAvailable = agentData.isAvailable ?? true;
    this.skills = agentData.skills || [];
    this.voiceEnabled = agentData.voiceEnabled || false;
    this.lastActive = new Date();
    this.initializeAgent();
  }

  /**
   * Initialize agent-specific setup
   */
  protected abstract initializeAgent(): void;

  /**
   * Agent-specific decision making logic
   */
  protected abstract makeDecision(context: DecisionContext): Promise<NotificationResponse>;

  /**
   * Get current agent state
   */
  public getState(): AgentState {
    return {
      agent: this,
      currentTasks: this.currentTasks,
      notifications: this.notifications,
      workloadScore: this.calculateWorkloadScore(),
      lastDecisionTime: this.lastActive,
      performanceMetrics: this.performanceMetrics
    };
  }

  /**
   * Check if agent is available for a task at a given time
   */
  public isAvailableAt(startTime: Date, endTime: Date): boolean {
    // Check if within working hours (if applicable)
    if (this.preferences.workingHours) {
      const startHour = startTime.getHours() * 100 + startTime.getMinutes();
      const endHour = endTime.getHours() * 100 + endTime.getMinutes();
      const workStart = this.parseTimeString(this.preferences.workingHours.start);
      const workEnd = this.parseTimeString(this.preferences.workingHours.end);
      
      if (startHour < workStart || endHour > workEnd) {
        return false;
      }
    }

    // Check for schedule conflicts
    return !this.hasScheduleConflict(startTime, endTime);
  }

  /**
   * Add a task to the agent's current tasks
   */
  public assignTask(task: Task): void {
    this.currentTasks.push(task);
    this.updateWorkload();
    this.updateLastActive();
    this.emit('taskAssigned', { task, agent: this });
  }

  /**
   * Complete a task
   */
  public completeTask(taskId: string, feedback?: string): void {
    const taskIndex = this.currentTasks.findIndex(t => t.id === taskId);
    if (taskIndex === -1) return;

    const task = this.currentTasks[taskIndex];
    this.currentTasks.splice(taskIndex, 1);
    
    // Update performance metrics
    this.performanceMetrics.tasksCompleted++;
    this.updateWorkload();
    this.updateLastActive();
    
    this.emit('taskCompleted', { task, agent: this, feedback });
  }

  /**
   * Receive and process a notification
   */
  public async receiveNotification(notification: TaskNotification): Promise<void> {
    this.notifications.push(notification);
    this.updateLastActive();
    
    this.emit('notificationReceived', { notification, agent: this });

    // Auto-respond based on agent type and notification priority
    if (this.shouldAutoRespond(notification)) {
      const response = await this.generateAutoResponse(notification);
      this.respondToNotification(notification.id, response);
    }
  }

  /**
   * Respond to a notification
   */
  public respondToNotification(notificationId: string, response: NotificationResponse): void {
    const notification = this.notifications.find(n => n.id === notificationId);
    if (!notification) return;

    notification.response = response;
    notification.respondedAt = new Date();
    
    // Update performance metrics
    this.updatePerformanceMetrics(response);
    this.updateLastActive();
    
    this.emit('notificationResponded', { notification, response, agent: this });
  }

  /**
   * Update agent's schedule
   */
  public updateSchedule(entries: ScheduleEntry[]): void {
    this.schedule = entries;
    this.updateWorkload();
    this.updateLastActive();
    this.emit('scheduleUpdated', { schedule: entries, agent: this });
  }

  /**
   * Get agent's availability for the next N hours
   */
  public getAvailabilityWindow(hours: number = 24): { start: Date; end: Date }[] {
    const now = new Date();
    const endTime = new Date(now.getTime() + hours * 60 * 60 * 1000);
    const availableSlots: { start: Date; end: Date }[] = [];
    
    // Simple algorithm - can be enhanced
    let currentTime = new Date(now);
    while (currentTime < endTime) {
      const slotEnd = new Date(currentTime.getTime() + 30 * 60 * 1000); // 30-minute slots
      
      if (this.isAvailableAt(currentTime, slotEnd)) {
        availableSlots.push({ start: new Date(currentTime), end: new Date(slotEnd) });
      }
      
      currentTime = slotEnd;
    }
    
    return availableSlots;
  }

  /**
   * Calculate current workload score (0-10)
   */
  protected calculateWorkloadScore(): number {
    const baseTasks = this.currentTasks.length;
    const urgentTasks = this.currentTasks.filter(t => t.priority === 'emergency' || t.priority === 'high').length;
    const upcomingEvents = this.schedule.filter(e => 
      e.start > new Date() && e.start < new Date(Date.now() + 24 * 60 * 60 * 1000)
    ).length;
    
    // Weight different factors
    const score = Math.min(10, (baseTasks * 1.5) + (urgentTasks * 2) + (upcomingEvents * 0.5));
    this.workload = Math.round(score);
    return this.workload;
  }

  /**
   * Check if there's a schedule conflict
   */
  protected hasScheduleConflict(startTime: Date, endTime: Date): boolean {
    return this.schedule.some(entry => 
      (startTime < entry.end && endTime > entry.start) ||
      (entry.start < endTime && entry.end > startTime)
    );
  }

  /**
   * Determine if should auto-respond to notification
   */
  protected shouldAutoRespond(notification: TaskNotification): boolean {
    // Emergency notifications always require immediate response
    if (notification.priority === 'emergency') return true;
    
    // During quiet hours, only auto-respond to high priority
    if (this.isInQuietHours() && notification.priority !== 'high') return false;
    
    // Default: let agents decide based on their type
    return false;
  }

  /**
   * Generate automatic response to notifications
   */
  protected async generateAutoResponse(notification: TaskNotification): Promise<NotificationResponse> {
    // Base implementation - override in derived classes
    return {
      action: 'ai_decide',
      reasoning: 'Auto-response generated by base agent'
    };
  }

  /**
   * Update performance metrics based on response
   */
  protected updatePerformanceMetrics(response: NotificationResponse): void {
    switch (response.action) {
      case 'accept':
        this.performanceMetrics.approvalRate = 
          (this.performanceMetrics.approvalRate * 0.9) + (1.0 * 0.1);
        break;
      case 'delegate':
        this.performanceMetrics.delegationRate = 
          (this.performanceMetrics.delegationRate * 0.9) + (1.0 * 0.1);
        break;
      case 'ai_decide':
        this.performanceMetrics.aiDecideRate = 
          (this.performanceMetrics.aiDecideRate * 0.9) + (1.0 * 0.1);
        break;
    }
  }

  /**
   * Check if currently in quiet hours
   */
  protected isInQuietHours(): boolean {
    if (!this.preferences.notificationSettings.quietHours) return false;
    
    const now = new Date();
    const currentTime = now.getHours() * 100 + now.getMinutes();
    const quietStart = this.parseTimeString(this.preferences.notificationSettings.quietHours.start);
    const quietEnd = this.parseTimeString(this.preferences.notificationSettings.quietHours.end);
    
    return currentTime >= quietStart && currentTime <= quietEnd;
  }

  /**
   * Parse time string (HH:MM) to number (HHMM)
   */
  protected parseTimeString(timeStr: string): number {
    const [hours, minutes] = timeStr.split(':').map(Number);
    return hours * 100 + minutes;
  }

  /**
   * Update last active timestamp
   */
  protected updateLastActive(): void {
    this.lastActive = new Date();
  }

  /**
   * Update workload calculation
   */
  protected updateWorkload(): void {
    this.workload = this.calculateWorkloadScore();
  }

  // Event System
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

  protected emit(event: string, data: any): void {
    const listeners = this.eventListeners.get(event);
    if (listeners) {
      listeners.forEach(listener => listener(data));
    }
  }

  /**
   * Serialize agent for persistence
   */
  public serialize(): string {
    return JSON.stringify({
      id: this.id,
      name: this.name,
      type: this.type,
      role: this.role,
      preferences: this.preferences,
      schedule: this.schedule,
      workload: this.workload,
      isAvailable: this.isAvailable,
      lastActive: this.lastActive,
      skills: this.skills,
      voiceEnabled: this.voiceEnabled,
      currentTasks: this.currentTasks,
      notifications: this.notifications,
      performanceMetrics: this.performanceMetrics
    });
  }

  /**
   * Deserialize agent from stored data
   */
  public static deserialize(data: string): Partial<Agent> {
    return JSON.parse(data);
  }
}