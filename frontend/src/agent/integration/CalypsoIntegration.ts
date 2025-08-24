/**
 * CalypsoIntegration - Bridge between AgentSystem and existing Calypso application
 * Handles integration with chat, calendar, and other existing components
 */

import { AgentSystem } from '../AgentSystem';
import { NotificationTemplates } from '../notifications/templates/NotificationTemplates';
import { 
  Task, 
  DecisionResult, 
  Agent,
  TaskNotification 
} from '../types/AgentTypes';
import { 
  CalendarEvent, 
  ChatMessage, 
  AgentResponse, 
  FamilyMember 
} from '../../types';
import { assignTask } from '../../services/api';

export interface CalypsoIntegrationConfig {
  enableChatIntegration: boolean;
  enableCalendarIntegration: boolean;
  enableNotificationPopups: boolean;
  debugMode: boolean;
}

export class CalypsoIntegration {
  private agentSystem: AgentSystem;
  private config: CalypsoIntegrationConfig;
  private chatMessageCallbacks: Function[] = [];
  private calendarEventCallbacks: Function[] = [];
  private notificationCallbacks: Function[] = [];

  constructor(agentSystem: AgentSystem, config: Partial<CalypsoIntegrationConfig> = {}) {
    this.agentSystem = agentSystem;
    this.config = {
      enableChatIntegration: true,
      enableCalendarIntegration: true,
      enableNotificationPopups: true,
      debugMode: false,
      ...config
    };

    this.setupIntegrationHandlers();
    console.log('[CalypsoIntegration] Initialized integration bridge');
  }

  /**
   * Initialize integration with existing Calypso components
   */
  public async initialize(familyMembers: FamilyMember[]): Promise<void> {
    console.log('[CalypsoIntegration] Setting up integration with existing Calypso systems');
    
    // Initialize the agent system first
    await this.agentSystem.initialize(familyMembers);
    
    // Setup integration handlers
    this.setupCalendarIntegration();
    this.setupChatIntegration(); 
    this.setupNotificationIntegration();
    
    console.log('[CalypsoIntegration] Integration setup complete');
  }

  /**
   * Process chat message and potentially trigger agent actions
   */
  public async processChatMessage(
    message: string, 
    familyCalendars: any[], 
    currentDate: Date
  ): Promise<AgentResponse> {
    console.log('[CalypsoIntegration] Processing chat message:', message);
    
    try {
      // First, check if this is an agent-aware request
      const agentIntent = this.parseAgentIntent(message);
      
      if (agentIntent) {
        // Handle through agent system
        const result = await this.handleAgentRequest(agentIntent, familyCalendars, currentDate);
        return this.convertToAgentResponse(result);
      } else {
        // Fallback to existing Calypso AI system
        const result = await assignTask(message, familyCalendars, currentDate);
        
        // Enhance with agent system awareness
        if (result.assignedPerson && result.taskTitle) {
          await this.createAgentTask({
            title: result.taskTitle,
            description: message,
            assignedTo: result.assignedPerson,
            startTime: result.startTime,
            endTime: result.endTime,
            reasoning: result.reasoning
          });
        }
        
        return result;
      }
    } catch (error) {
      console.error('[CalypsoIntegration] Chat message processing failed:', error);
      throw error;
    }
  }

  /**
   * Handle calendar event creation/update
   */
  public async handleCalendarEvent(
    event: CalendarEvent, 
    action: 'create' | 'update' | 'delete'
  ): Promise<void> {
    if (!this.config.enableCalendarIntegration) return;

    console.log(`[CalypsoIntegration] Calendar event ${action}:`, event.title);
    
    // Update agent schedules
    if (event.ownerId) {
      const agent = this.agentSystem.getAgent(event.ownerId);
      if (agent) {
        // Get current events for this agent and update
        const currentEvents = this.getCurrentEventsForAgent(event.ownerId);
        
        if (action === 'create') {
          currentEvents.push(event);
        } else if (action === 'update') {
          const index = currentEvents.findIndex(e => e.id === event.id);
          if (index >= 0) {
            currentEvents[index] = event;
          }
        } else if (action === 'delete') {
          const index = currentEvents.findIndex(e => e.id === event.id);
          if (index >= 0) {
            currentEvents.splice(index, 1);
          }
        }
        
        this.agentSystem.updateAgentSchedule(event.ownerId, currentEvents);
      }
    }

    // Check for conflicts and handle through agent system
    await this.checkForConflicts(event);
  }

  /**
   * Handle notification display in Calypso UI
   */
  public onNotificationReceived(callback: (notification: any) => void): void {
    this.notificationCallbacks.push(callback);
  }

  /**
   * Handle chat message updates
   */
  public onChatMessage(callback: (message: ChatMessage) => void): void {
    this.chatMessageCallbacks.push(callback);
  }

  /**
   * Handle calendar event updates
   */
  public onCalendarEvent(callback: (event: CalendarEvent, action: string) => void): void {
    this.calendarEventCallbacks.push(callback);
  }

  /**
   * Get enhanced family status for UI display
   */
  public getFamilyStatus(): any {
    const agents = this.agentSystem.getAllAgents();
    const analytics = this.agentSystem.getFamilyAnalytics();
    
    return {
      agents: agents.map(agent => ({
        id: agent.id,
        name: agent.name,
        type: agent.type,
        workload: agent.workload,
        isAvailable: agent.isAvailable,
        currentMood: this.getAgentMood(agent),
        recentActivity: agent.getState().lastDecisionTime
      })),
      analytics,
      systemStatus: this.agentSystem.getSystemStatus()
    };
  }

  /**
   * Trigger agent scenario for testing
   */
  public async triggerScenario(scenarioName: string): Promise<void> {
    await this.agentSystem.simulateScenario(scenarioName);
  }

  /**
   * Send direct message to agent
   */
  public async sendMessageToAgent(
    agentId: string, 
    message: string, 
    type: string = 'task_assignment'
  ): Promise<void> {
    await this.agentSystem.sendNotification(agentId, {
      type: type as any,
      title: 'Direct Message',
      message,
      actions: ['acknowledge'],
      priority: 'medium'
    });
  }

  /**
   * Get agent-specific UI data (for child gamification, parent approvals, etc.)
   */
  public getAgentUIData(agentId: string): any {
    const agent = this.agentSystem.getAgent(agentId);
    if (!agent) return null;

    const baseData = {
      id: agent.id,
      name: agent.name,
      type: agent.type,
      avatar: agent.avatar,
      workload: agent.workload,
      isAvailable: agent.isAvailable
    };

    // Add type-specific data
    if (agent.type === 'child') {
      // Add gamification data for children
      const gamificationData = (agent as any).getGamificationStatus?.();
      return {
        ...baseData,
        gamification: gamificationData,
        mood: (agent as any).getCurrentMood?.(),
        availableRewards: (agent as any).getAvailableRewards?.()
      };
    } else {
      // Add parent-specific data
      return {
        ...baseData,
        specializations: (agent as any).getSpecializations?.(),
        availability: (agent as any).getAvailabilitySummary?.(),
        pendingApprovals: this.getPendingApprovals(agentId)
      };
    }
  }

  /**
   * Setup integration event handlers
   */
  private setupIntegrationHandlers(): void {
    // Agent system events
    this.agentSystem.on('taskAssigned', (data) => {
      this.handleAgentTaskAssigned(data);
    });

    this.agentSystem.on('notificationSent', (data) => {
      this.handleAgentNotification(data);
    });

    this.agentSystem.on('emergencyHandled', (data) => {
      this.handleEmergency(data);
    });

    this.agentSystem.on('levelUp', (data) => {
      this.handleLevelUp(data);
    });
  }

  /**
   * Setup calendar integration
   */
  private setupCalendarIntegration(): void {
    if (!this.config.enableCalendarIntegration) return;
    
    console.log('[CalypsoIntegration] Calendar integration enabled');
    // This would hook into existing Calypso calendar events
  }

  /**
   * Setup chat integration
   */
  private setupChatIntegration(): void {
    if (!this.config.enableChatIntegration) return;
    
    console.log('[CalypsoIntegration] Chat integration enabled');
    // This would hook into existing Calypso chat system
  }

  /**
   * Setup notification integration
   */
  private setupNotificationIntegration(): void {
    if (!this.config.enableNotificationPopups) return;
    
    console.log('[CalypsoIntegration] Notification integration enabled');
    // This would create UI notification popups
  }

  /**
   * Parse agent intent from chat message
   */
  private parseAgentIntent(message: string): any | null {
    const lowerMessage = message.toLowerCase();
    
    // Check for agent-specific requests
    if (lowerMessage.includes('ask mom') || lowerMessage.includes('ask sarah')) {
      return { type: 'direct_message', target: 'mom', message };
    }
    
    if (lowerMessage.includes('ask dad') || lowerMessage.includes('ask mike')) {
      return { type: 'direct_message', target: 'dad', message };
    }
    
    if (lowerMessage.includes('ask emma')) {
      return { type: 'direct_message', target: 'emma', message };
    }
    
    if (lowerMessage.includes('ask alex')) {
      return { type: 'direct_message', target: 'alex', message };
    }
    
    // Check for family coordination requests
    if (lowerMessage.includes('who can') || lowerMessage.includes('who should')) {
      return { type: 'coordination', message };
    }
    
    // Check for emergency keywords
    if (lowerMessage.includes('emergency') || lowerMessage.includes('urgent') || lowerMessage.includes('asap')) {
      return { type: 'emergency', message };
    }
    
    return null;
  }

  /**
   * Handle agent-specific request
   */
  private async handleAgentRequest(
    intent: any, 
    familyCalendars: any[], 
    currentDate: Date
  ): Promise<DecisionResult> {
    switch (intent.type) {
      case 'direct_message':
        return await this.handleDirectMessage(intent, familyCalendars, currentDate);
      case 'coordination':
        return await this.handleCoordinationRequest(intent, familyCalendars, currentDate);
      case 'emergency':
        return await this.handleEmergencyRequest(intent, familyCalendars, currentDate);
      default:
        throw new Error(`Unknown agent intent type: ${intent.type}`);
    }
  }

  /**
   * Handle direct message to specific agent
   */
  private async handleDirectMessage(
    intent: any, 
    familyCalendars: any[], 
    currentDate: Date
  ): Promise<DecisionResult> {
    const agentId = this.mapNameToId(intent.target);
    
    await this.agentSystem.sendNotification(agentId, {
      type: 'task_assignment',
      title: 'Direct Request',
      message: intent.message,
      actions: ['accept', 'delegate', 'decline']
    });
    
    return {
      decision: 'assign',
      primaryAssignee: intent.target,
      reasoning: `Direct message sent to ${intent.target}`,
      confidence: 1.0,
      notifications: [],
      calendarUpdates: [],
      followUpTasks: [],
      alternativeOptions: []
    };
  }

  /**
   * Handle coordination request
   */
  private async handleCoordinationRequest(
    intent: any, 
    familyCalendars: any[], 
    currentDate: Date
  ): Promise<DecisionResult> {
    // Use agent system to coordinate
    return await this.agentSystem.assignTask({
      title: 'Family Coordination Request',
      description: intent.message,
      type: 'coordination',
      priority: 'medium'
    });
  }

  /**
   * Handle emergency request
   */
  private async handleEmergencyRequest(
    intent: any, 
    familyCalendars: any[], 
    currentDate: Date
  ): Promise<DecisionResult> {
    return await this.agentSystem.handleEmergency({
      title: 'Emergency Request',
      description: intent.message,
      type: 'emergency'
    });
  }

  /**
   * Create agent task from chat result
   */
  private async createAgentTask(taskData: any): Promise<void> {
    await this.agentSystem.assignTask({
      title: taskData.title,
      description: taskData.description,
      type: 'task',
      assignedTo: taskData.assignedTo,
      dueDate: taskData.startTime ? new Date(taskData.startTime) : undefined,
      estimatedDuration: taskData.endTime && taskData.startTime 
        ? (new Date(taskData.endTime).getTime() - new Date(taskData.startTime).getTime()) / (1000 * 60)
        : 30,
      metadata: {
        reasoning: taskData.reasoning,
        fromChat: true
      }
    });
  }

  /**
   * Convert agent decision to Calypso AgentResponse format
   */
  private convertToAgentResponse(decision: DecisionResult): AgentResponse {
    return {
      assignedPerson: decision.primaryAssignee,
      taskTitle: 'Agent-coordinated task',
      startTime: decision.scheduledTime?.toISOString() || null,
      endTime: decision.estimatedCompletion?.toISOString() || null,
      reasoning: decision.reasoning
    };
  }

  /**
   * Check for scheduling conflicts
   */
  private async checkForConflicts(event: CalendarEvent): Promise<void> {
    // This would implement conflict detection logic
    console.log('[CalypsoIntegration] Checking for conflicts with:', event.title);
  }

  /**
   * Get current events for agent
   */
  private getCurrentEventsForAgent(agentId: string): CalendarEvent[] {
    // This would fetch from existing Calypso calendar system
    return [];
  }

  /**
   * Handle agent task assigned event
   */
  private handleAgentTaskAssigned(data: any): void {
    console.log('[CalypsoIntegration] Task assigned:', data.task.title, 'to', data.decision.primaryAssignee);
    
    // Create chat message for the assignment
    const chatMessage: ChatMessage = {
      id: `agent-msg-${Date.now()}`,
      role: 'assistant',
      content: `Agent System: Assigned "${data.task.title}" to ${data.decision.primaryAssignee}. ${data.decision.reasoning}`,
      timestamp: new Date(),
      result: this.convertToAgentResponse(data.decision)
    };

    // Emit to chat callbacks
    this.chatMessageCallbacks.forEach(callback => {
      try {
        callback(chatMessage);
      } catch (error) {
        console.error('[CalypsoIntegration] Chat callback error:', error);
      }
    });
  }

  /**
   * Handle agent notification
   */
  private handleAgentNotification(data: any): void {
    const uiNotification = {
      id: data.notification.id,
      agentId: data.notification.recipientId,
      title: data.notification.title,
      message: data.notification.message,
      type: data.notification.type,
      priority: data.notification.priority,
      actions: data.notification.actions,
      timestamp: data.notification.sentAt
    };

    // Emit to notification callbacks
    this.notificationCallbacks.forEach(callback => {
      try {
        callback(uiNotification);
      } catch (error) {
        console.error('[CalypsoIntegration] Notification callback error:', error);
      }
    });
  }

  /**
   * Handle emergency event
   */
  private handleEmergency(data: any): void {
    console.warn('[CalypsoIntegration] Emergency handled:', data.emergency.title);
    
    // Create urgent chat message
    const emergencyMessage: ChatMessage = {
      id: `emergency-${Date.now()}`,
      role: 'assistant',
      content: `🚨 EMERGENCY HANDLED: ${data.emergency.title}\n\nAssigned to: ${data.decision.primaryAssignee}\nResponse: ${data.decision.reasoning}`,
      timestamp: new Date()
    };

    this.chatMessageCallbacks.forEach(callback => {
      try {
        callback(emergencyMessage);
      } catch (error) {
        console.error('[CalypsoIntegration] Emergency chat callback error:', error);
      }
    });
  }

  /**
   * Handle level up event
   */
  private handleLevelUp(data: any): void {
    if (this.config.debugMode) {
      console.log('[CalypsoIntegration] Level up:', data);
    }
    
    // This could trigger special UI celebrations
    const agent = this.agentSystem.getAgent(data.agentId);
    if (agent) {
      const celebrationMessage: ChatMessage = {
        id: `levelup-${Date.now()}`,
        role: 'assistant', 
        content: `🎉 ${agent.name} leveled up to Level ${data.newLevel}! Amazing work! ⭐`,
        timestamp: new Date()
      };

      this.chatMessageCallbacks.forEach(callback => {
        try {
          callback(celebrationMessage);
        } catch (error) {
          console.error('[CalypsoIntegration] Level up callback error:', error);
        }
      });
    }
  }

  /**
   * Get agent mood for UI display
   */
  private getAgentMood(agent: any): string {
    if (typeof agent.getCurrentMood === 'function') {
      return agent.getCurrentMood();
    }
    
    // Fallback mood based on workload
    if (agent.workload >= 8) return 'Busy 😅';
    if (agent.workload >= 5) return 'Active 💪';
    return 'Available 😊';
  }

  /**
   * Get pending approvals for parent
   */
  private getPendingApprovals(agentId: string): any[] {
    // This would fetch pending approval notifications
    return [];
  }

  /**
   * Map agent name to ID
   */
  private mapNameToId(name: string): string {
    const mapping: Record<string, string> = {
      'mom': 'mom',
      'sarah': 'mom', 
      'dad': 'dad',
      'mike': 'dad',
      'emma': 'emma',
      'alex': 'alex'
    };
    
    return mapping[name.toLowerCase()] || name;
  }

  /**
   * Cleanup integration
   */
  public cleanup(): void {
    this.chatMessageCallbacks = [];
    this.calendarEventCallbacks = [];
    this.notificationCallbacks = [];
    this.agentSystem.cleanup();
    console.log('[CalypsoIntegration] Integration cleanup complete');
  }
}