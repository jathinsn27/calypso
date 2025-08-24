/**
 * AgentSystem - Main entry point for the Multi-Agent Family Coordination System
 * Coordinates all agents, orchestrator, and notification systems
 */

import { FamilyFlowOrchestrator } from './orchestrator/FamilyFlowOrchestrator';
import { NotificationManager } from './notifications/NotificationManager';
import { NotificationTemplates } from './notifications/templates/NotificationTemplates';

// Import agent classes
import { BaseAgent } from './agents/base/BaseAgent';
import { MomAgent } from './agents/parents/MomAgent';
import { DadAgent } from './agents/parents/DadAgent';
import { EmmaAgent } from './agents/children/EmmaAgent';
import { AlexAgent } from './agents/children/AlexAgent';

// Import types
import { 
  Agent, 
  Task, 
  DecisionResult, 
  TaskNotification,
  AgentState,
  FamilyAnalytics,
  CalendarEvent
} from './types/AgentTypes';

// Import existing Calypso types
import { FamilyMember } from '../types';

export interface AgentSystemConfig {
  enableNotifications: boolean;
  enableGamification: boolean;
  debugMode: boolean;
  integrationMode: 'standalone' | 'calypso'; // Integration with existing system
}

export class AgentSystem {
  private orchestrator: FamilyFlowOrchestrator;
  private notificationManager: NotificationManager;
  private agents: Map<string, BaseAgent> = new Map();
  private config: AgentSystemConfig;
  private isInitialized: boolean = false;
  private eventListeners: Map<string, Function[]> = new Map();

  constructor(config: Partial<AgentSystemConfig> = {}) {
    this.config = {
      enableNotifications: true,
      enableGamification: true,
      debugMode: false,
      integrationMode: 'calypso',
      ...config
    };

    this.orchestrator = new FamilyFlowOrchestrator();
    this.notificationManager = new NotificationManager();
    
    this.setupEventHandlers();
    console.log('[AgentSystem] Initialized with config:', this.config);
  }

  /**
   * Initialize the agent system with family members from Calypso
   */
  public async initialize(familyMembers: FamilyMember[]): Promise<void> {
    if (this.isInitialized) {
      console.warn('[AgentSystem] Already initialized');
      return;
    }

    try {
      console.log('[AgentSystem] Initializing with family members:', familyMembers.map(fm => fm.name));

      // Create and register agents based on family members
      await this.createAgentsFromFamilyMembers(familyMembers);

      // Setup integration with existing Calypso systems
      if (this.config.integrationMode === 'calypso') {
        await this.setupCalypsoIntegration();
      }

      this.isInitialized = true;
      console.log('[AgentSystem] Successfully initialized with', this.agents.size, 'agents');
      this.emit('systemInitialized', { agentCount: this.agents.size });

    } catch (error) {
      console.error('[AgentSystem] Initialization failed:', error);
      throw error;
    }
  }

  /**
   * Create agent instances from Calypso family members
   */
  private async createAgentsFromFamilyMembers(familyMembers: FamilyMember[]): Promise<void> {
    for (const member of familyMembers) {
      try {
        let agent: BaseAgent;

        // Create appropriate agent type based on family member
        switch (member.id) {
          case 'mom':
            agent = new MomAgent({
              id: member.id,
              name: member.name,
              type: 'parent',
              role: 'mom',
              avatar: member.avatarUrl,
              preferences: this.getDefaultPreferences(member),
              schedule: [],
              workload: 0,
              isAvailable: true,
              skills: [],
              voiceEnabled: true
            });
            break;

          case 'dad':
            agent = new DadAgent({
              id: member.id,
              name: member.name,
              type: 'parent', 
              role: 'dad',
              avatar: member.avatarUrl,
              preferences: this.getDefaultPreferences(member),
              schedule: [],
              workload: 0,
              isAvailable: true,
              skills: [],
              voiceEnabled: true
            });
            break;

          case 'emma':
            agent = new EmmaAgent({
              id: member.id,
              name: member.name,
              type: 'child',
              role: 'child1',
              avatar: member.avatarUrl,
              preferences: this.getDefaultPreferences(member),
              schedule: [],
              workload: 0,
              isAvailable: true,
              skills: [],
              voiceEnabled: false
            });
            break;

          case 'alex':
            agent = new AlexAgent({
              id: member.id,
              name: member.name,
              type: 'child',
              role: 'child2',
              avatar: member.avatarUrl,
              preferences: this.getDefaultPreferences(member),
              schedule: [],
              workload: 0,
              isAvailable: true,
              skills: [],
              voiceEnabled: false
            });
            break;

          default:
            console.warn(`[AgentSystem] Unknown family member: ${member.id}, creating generic agent`);
            continue;
        }

        // Register agent with orchestrator and notification system
        this.agents.set(agent.id, agent);
        this.orchestrator.registerAgent(agent);
        
        // Set up notification preferences
        this.notificationManager.setPreferences(agent.id, {
          agentId: agent.id,
          channels: agent.voiceEnabled ? ['app'] : ['app'], // No voice for now
          quietHours: agent.type === 'child' 
            ? { start: '20:00', end: '07:00' }
            : { start: '22:30', end: '06:30' },
          priorities: agent.type === 'child'
            ? ['emergency', 'high', 'medium']
            : ['emergency', 'high', 'medium', 'low'],
          autoRespond: false,
          reminderFrequency: agent.type === 'child' ? 20 : 30
        });

        // Setup event listeners for this agent
        this.setupAgentEventHandlers(agent);

        console.log(`[AgentSystem] Created and registered ${agent.constructor.name}: ${agent.name}`);

      } catch (error) {
        console.error(`[AgentSystem] Failed to create agent for ${member.name}:`, error);
      }
    }
  }

  /**
   * Assign a task using the orchestrator
   */
  public async assignTask(taskData: Partial<Task>): Promise<DecisionResult> {
    if (!this.isInitialized) {
      throw new Error('AgentSystem not initialized. Call initialize() first.');
    }

    // Create full task object
    const task: Task = {
      id: taskData.id || `task-${Date.now()}`,
      title: taskData.title || 'Unnamed Task',
      description: taskData.description || '',
      type: taskData.type || 'task',
      priority: taskData.priority || 'medium',
      status: 'pending',
      requestedBy: taskData.requestedBy || 'system',
      createdAt: new Date(),
      estimatedDuration: taskData.estimatedDuration || 30,
      requirements: taskData.requirements || [],
      dependencies: taskData.dependencies || [],
      notifications: [],
      metadata: taskData.metadata || {},
      ...taskData
    };

    console.log(`[AgentSystem] Assigning task: ${task.title}`);
    
    try {
      const decision = await this.orchestrator.assignTask(task);
      this.emit('taskAssigned', { task, decision });
      return decision;

    } catch (error) {
      console.error('[AgentSystem] Task assignment failed:', error);
      throw error;
    }
  }

  /**
   * Handle emergency situations
   */
  public async handleEmergency(emergency: Partial<Task>): Promise<DecisionResult> {
    emergency.priority = 'emergency';
    emergency.type = emergency.type || 'emergency';
    
    console.warn(`[AgentSystem] EMERGENCY: ${emergency.title}`);
    
    const task = emergency as Task;
    const decision = await this.orchestrator.handleEmergency(task);
    
    this.emit('emergencyHandled', { emergency: task, decision });
    return decision;
  }

  /**
   * Send notification to family member
   */
  public async sendNotification(
    recipientId: string, 
    notification: Partial<TaskNotification>
  ): Promise<void> {
    const agent = this.agents.get(recipientId);
    if (!agent) {
      console.error(`[AgentSystem] Agent not found: ${recipientId}`);
      return;
    }

    const fullNotification: TaskNotification = {
      id: notification.id || `notif-${Date.now()}`,
      taskId: notification.taskId || '',
      recipientId,
      type: notification.type || 'task_assignment',
      title: notification.title || 'Notification',
      message: notification.message || '',
      actions: notification.actions || ['acknowledge'],
      priority: notification.priority || 'medium',
      sentAt: new Date(),
      expiresAt: notification.expiresAt,
      ...notification
    };

    // Format notification for specific agent
    const formattedNotification = NotificationTemplates.formatForAgent(fullNotification, agent);
    
    await this.notificationManager.sendNotification(formattedNotification);
  }

  /**
   * Respond to notification on behalf of agent
   */
  public async respondToNotification(
    notificationId: string,
    action: string,
    details?: any
  ): Promise<void> {
    const response = {
      action: action as any,
      message: details?.message,
      delegateTo: details?.delegateTo,
      alternativeTime: details?.alternativeTime ? new Date(details.alternativeTime) : undefined,
      reasoning: details?.reasoning
    };

    await this.notificationManager.handleResponse(notificationId, response);
    this.emit('notificationResponded', { notificationId, response });
  }

  /**
   * Get agent by ID
   */
  public getAgent(agentId: string): BaseAgent | undefined {
    return this.agents.get(agentId);
  }

  /**
   * Get all agents
   */
  public getAllAgents(): BaseAgent[] {
    return Array.from(this.agents.values());
  }

  /**
   * Get agent state
   */
  public getAgentState(agentId: string): AgentState | null {
    const agent = this.agents.get(agentId);
    return agent ? agent.getState() : null;
  }

  /**
   * Update agent schedule (integration with Calypso calendar)
   */
  public updateAgentSchedule(agentId: string, events: CalendarEvent[]): void {
    const agent = this.agents.get(agentId);
    if (agent) {
      const scheduleEntries = events.map(event => ({
        id: event.id,
        title: event.title,
        start: event.start,
        end: event.end,
        type: 'personal' as any,
        priority: 'medium' as any,
        location: event.location
      }));

      agent.updateSchedule(scheduleEntries);
      console.log(`[AgentSystem] Updated schedule for ${agent.name}: ${scheduleEntries.length} events`);
    }
  }

  /**
   * Get family analytics
   */
  public getFamilyAnalytics(timeframe?: { start: Date; end: Date }): FamilyAnalytics {
    const agents = Array.from(this.agents.values());
    const totalTasks = agents.reduce((sum, agent) => 
      sum + agent.getState().performanceMetrics.tasksCompleted, 0
    );
    
    const workloadDistribution = agents.reduce((dist, agent) => {
      dist[agent.name] = agent.workload;
      return dist;
    }, {} as Record<string, number>);

    const avgSatisfaction = agents.reduce((sum, agent) => 
      sum + agent.getState().performanceMetrics.satisfactionScore, 0
    ) / agents.length;

    return {
      totalTasks,
      completedTasks: totalTasks, // Simplified for now
      avgResponseTime: 300, // 5 minutes average (would be calculated from real data)
      workloadDistribution,
      conflictResolution: [], // Would be populated from actual conflicts
      efficiencyScore: Math.min(10, avgSatisfaction * 2),
      satisfactionScore: avgSatisfaction,
      timeframe: timeframe || {
        start: new Date(Date.now() - 7 * 24 * 60 * 60 * 1000),
        end: new Date()
      }
    };
  }

  /**
   * Get system status
   */
  public getSystemStatus(): object {
    return {
      initialized: this.isInitialized,
      agentCount: this.agents.size,
      orchestratorStatus: this.orchestrator.getStatus(),
      notificationStats: this.notificationManager.getStatistics(),
      config: this.config,
      uptime: Date.now()
    };
  }

  /**
   * Setup event handlers between components
   */
  private setupEventHandlers(): void {
    // Orchestrator events
    this.orchestrator.on('decisionExecuted', (decision) => {
      this.emit('decisionExecuted', decision);
    });

    // Notification manager events
    this.notificationManager.on('notificationSent', (data) => {
      this.emit('notificationSent', data);
    });

    this.notificationManager.on('responseReceived', (data) => {
      this.emit('responseReceived', data);
    });

    this.notificationManager.on('escalateToAI', async (data) => {
      // Handle AI escalation
      console.log('[AgentSystem] Escalating to AI:', data.notification.title);
      this.emit('aiEscalation', data);
    });

    this.notificationManager.on('findAlternative', async (data) => {
      // Find alternative assignee
      console.log('[AgentSystem] Finding alternative for:', data.notification.title);
      this.emit('findAlternative', data);
    });
  }

  /**
   * Setup event handlers for individual agents
   */
  private setupAgentEventHandlers(agent: BaseAgent): void {
    agent.on('taskCompleted', (data) => {
      this.emit('taskCompleted', { ...data, agentId: agent.id });
    });

    agent.on('notificationReceived', (data) => {
      this.emit('agentNotificationReceived', { ...data, agentId: agent.id });
    });

    agent.on('levelUp', (data) => {
      if (this.config.enableGamification) {
        // Send celebration notification
        const celebration = NotificationTemplates.createGamificationReward(
          agent, 'level', data
        );
        this.notificationManager.sendNotification(celebration);
      }
      this.emit('levelUp', { ...data, agentId: agent.id });
    });

    agent.on('pointsEarned', (data) => {
      if (this.config.enableGamification) {
        this.emit('pointsEarned', { ...data, agentId: agent.id });
      }
    });
  }

  /**
   * Setup integration with existing Calypso systems
   */
  private async setupCalypsoIntegration(): Promise<void> {
    console.log('[AgentSystem] Setting up Calypso integration...');
    
    // This would integrate with existing Calypso chat system
    // For now, we'll set up basic event forwarding
    
    this.on('taskAssigned', (data) => {
      // Forward to Calypso chat/event system
      if (this.config.debugMode) {
        console.log('[AgentSystem] Task assigned event:', data);
      }
    });

    this.on('emergencyHandled', (data) => {
      // Alert Calypso emergency systems
      console.warn('[AgentSystem] Emergency handled:', data.emergency.title);
    });
  }

  /**
   * Get default preferences for family member
   */
  private getDefaultPreferences(member: FamilyMember): any {
    return {
      preferredMorningTasks: [],
      preferredEveningTasks: [],
      workingHours: member.role === 'child' 
        ? { start: '08:00', end: '19:00' }
        : { start: '07:00', end: '22:00' },
      notificationSettings: {
        enabled: true,
        channels: ['app'],
        quietHours: member.role === 'child'
          ? { start: '20:00', end: '07:00' }
          : { start: '22:30', end: '06:30' },
        priority: ['emergency', 'high', 'medium'],
        reminderMinutes: [15, 30]
      },
      delegationRules: []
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
      listeners.forEach(listener => {
        try {
          listener(data);
        } catch (error) {
          console.error(`[AgentSystem] Event listener error for ${event}:`, error);
        }
      });
    }
  }

  /**
   * Cleanup method
   */
  public cleanup(): void {
    console.log('[AgentSystem] Cleaning up...');
    
    // Cleanup notification manager
    this.notificationManager.cleanup();
    
    // Clear agents
    this.agents.clear();
    
    // Clear event listeners
    this.eventListeners.clear();
    
    this.isInitialized = false;
  }

  /**
   * Create a simple task for testing
   */
  public createTestTask(
    title: string, 
    description?: string, 
    type?: string, 
    priority?: string
  ): Partial<Task> {
    return {
      title,
      description: description || `Test task: ${title}`,
      type: (type as any) || 'task',
      priority: (priority as any) || 'medium',
      estimatedDuration: 30,
      requestedBy: 'system'
    };
  }

  /**
   * Simulate scenario for testing
   */
  public async simulateScenario(scenarioName: string): Promise<void> {
    console.log(`[AgentSystem] Simulating scenario: ${scenarioName}`);
    
    switch (scenarioName) {
      case 'pickup_conflict':
        await this.assignTask({
          title: 'Pick up Alex from soccer practice',
          description: 'Soccer practice ends at 4:30 PM',
          type: 'pickup',
          priority: 'high',
          dueDate: new Date(Date.now() + 60 * 60 * 1000) // 1 hour from now
        });
        break;
        
      case 'homework_help':
        await this.assignTask({
          title: 'Help Emma with math homework',
          description: 'Fractions and decimals worksheet',
          type: 'homework',
          priority: 'medium',
          estimatedDuration: 45
        });
        break;
        
      case 'chore_distribution':
        const chores = [
          'Clean living room',
          'Take out trash',
          'Feed the pets',
          'Organize toys'
        ];
        
        for (const chore of chores) {
          await this.assignTask({
            title: chore,
            type: 'chore',
            priority: 'low',
            estimatedDuration: 20
          });
        }
        break;
        
      case 'emergency':
        await this.handleEmergency({
          title: 'School called - Alex fell and needs pickup',
          description: 'Nurse says not serious but needs to go home',
          type: 'emergency',
          location: 'Elementary School Office'
        });
        break;
        
      default:
        console.warn(`[AgentSystem] Unknown scenario: ${scenarioName}`);
    }
  }
}