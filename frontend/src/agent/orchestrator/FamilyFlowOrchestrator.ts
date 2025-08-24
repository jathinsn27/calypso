/**
 * FamilyFlow Orchestrator - Central intelligence coordinator for family task management
 * Integrates with Gemini API for intelligent decision-making and task assignment
 */

import { 
  Agent, 
  Task, 
  DecisionContext, 
  DecisionResult, 
  TaskNotification, 
  FamilyRule, 
  HistoricalPattern, 
  AgentState,
  TaskType,
  TaskPriority
} from '../types/AgentTypes';
import { GeminiPrompts } from './prompts/gemini-prompts';

// Reuse existing API service from Calypso
import { assignTask } from '../../services/api';

export class FamilyFlowOrchestrator {
  private agents: Map<string, Agent> = new Map();
  private familyRules: FamilyRule[] = [];
  private historicalPatterns: HistoricalPattern[] = [];
  private eventListeners: Map<string, Function[]> = new Map();
  private decisionHistory: DecisionResult[] = [];
  
  constructor() {
    this.initializeFamilyRules();
    this.loadHistoricalPatterns();
    console.log('[FamilyFlowOrchestrator] Initialized with intelligent decision engine');
  }

  /**
   * Register a family member agent
   */
  public registerAgent(agent: Agent): void {
    this.agents.set(agent.id, agent);
    console.log(`[FamilyFlowOrchestrator] Registered agent: ${agent.name} (${agent.role})`);
  }

  /**
   * Unregister a family member agent
   */
  public unregisterAgent(agentId: string): void {
    const agent = this.agents.get(agentId);
    if (agent) {
      this.agents.delete(agentId);
      console.log(`[FamilyFlowOrchestrator] Unregistered agent: ${agent.name}`);
    }
  }

  /**
   * Main decision engine - assigns tasks to optimal family members
   */
  public async assignTask(task: Task): Promise<DecisionResult> {
    try {
      console.log(`[FamilyFlowOrchestrator] Processing task assignment: ${task.title}`);
      
      // Build decision context
      const context = this.buildDecisionContext(task);
      
      // Get AI decision from enhanced Gemini integration
      const aiDecision = await this.getAIDecision(context);
      
      // Process and validate the decision
      const finalDecision = this.processDecision(aiDecision, context);
      
      // Execute the decision
      await this.executeDecision(finalDecision);
      
      // Learn from this decision for future improvements
      this.recordDecision(finalDecision, task);
      
      return finalDecision;
      
    } catch (error) {
      console.error('[FamilyFlowOrchestrator] Task assignment failed:', error);
      return this.createFallbackDecision(task);
    }
  }

  /**
   * Handle emergency tasks with immediate response
   */
  public async handleEmergency(emergency: Task): Promise<DecisionResult> {
    console.warn(`[FamilyFlowOrchestrator] EMERGENCY: ${emergency.title}`);
    
    // Override normal scheduling for emergency response
    emergency.priority = 'emergency';
    
    const availableAdults = Array.from(this.agents.values()).filter(a => a.type === 'parent');
    const children = Array.from(this.agents.values()).filter(a => a.type === 'child');
    
    // Use emergency-specific prompt
    const emergencyPrompt = GeminiPrompts.createEmergencyResponsePrompt(
      emergency,
      availableAdults,
      children,
      [] // Emergency contacts would come from family profile
    );

    try {
      // Get immediate AI response for emergency
      const response = await this.callGeminiAPI(emergencyPrompt);
      const emergencyPlan = JSON.parse(response);
      
      // Convert to standard decision format
      const decision: DecisionResult = {
        decision: 'assign',
        primaryAssignee: emergencyPlan.primaryResponder,
        backupAssignee: emergencyPlan.backupResponder,
        reasoning: `EMERGENCY RESPONSE: ${emergencyPlan.reasoning}`,
        confidence: 1.0, // Maximum confidence for emergencies
        scheduledTime: new Date(),
        estimatedCompletion: new Date(Date.now() + emergency.estimatedDuration * 60000),
        notifications: emergencyPlan.communications.map((comm: any) => ({
          id: `emergency-${Date.now()}-${Math.random()}`,
          taskId: emergency.id,
          recipientId: this.getAgentIdByName(comm.recipient),
          type: 'emergency_alert',
          title: '🚨 EMERGENCY ALERT',
          message: comm.message,
          actions: ['acknowledge'],
          priority: 'emergency' as TaskPriority,
          sentAt: new Date(),
          expiresAt: new Date(Date.now() + 5 * 60 * 1000) // 5-minute urgency
        })),
        calendarUpdates: [],
        followUpTasks: [],
        alternativeOptions: []
      };

      await this.executeDecision(decision);
      return decision;
      
    } catch (error) {
      console.error('[FamilyFlowOrchestrator] Emergency handling failed:', error);
      // Emergency fallback - assign to first available adult
      return this.createEmergencyFallback(emergency, availableAdults);
    }
  }

  /**
   * Resolve scheduling conflicts between family members
   */
  public async resolveConflicts(conflictingTasks: Task[]): Promise<DecisionResult[]> {
    console.log(`[FamilyFlowOrchestrator] Resolving ${conflictingTasks.length} conflicting tasks`);
    
    const agents = Array.from(this.agents.values());
    const prompt = GeminiPrompts.createConflictResolutionPrompt(
      conflictingTasks,
      agents,
      new Date()
    );

    try {
      const response = await this.callGeminiAPI(prompt);
      const resolution = JSON.parse(response);
      
      // Process resolution actions
      const decisions: DecisionResult[] = [];
      
      for (const action of resolution.actions) {
        const task = conflictingTasks.find(t => t.id === action.taskId);
        if (task) {
          const decision = this.createDecisionFromResolution(task, action, resolution.reasoning);
          decisions.push(decision);
          await this.executeDecision(decision);
        }
      }
      
      return decisions;
      
    } catch (error) {
      console.error('[FamilyFlowOrchestrator] Conflict resolution failed:', error);
      // Fallback: reschedule lower priority tasks
      return this.createConflictFallback(conflictingTasks);
    }
  }

  /**
   * Distribute chores fairly across family members
   */
  public async distributeChores(chores: Task[]): Promise<DecisionResult[]> {
    console.log(`[FamilyFlowOrchestrator] Distributing ${chores.length} chores across family`);
    
    const familyMembers = Array.from(this.agents.values());
    const prompt = GeminiPrompts.createChoreDistributionPrompt(
      chores,
      familyMembers,
      new Date()
    );

    try {
      const response = await this.callGeminiAPI(prompt);
      const distribution = JSON.parse(response);
      
      const decisions: DecisionResult[] = [];
      
      for (const assignment of distribution.assignments) {
        const chore = chores.find(c => c.title === assignment.choreName);
        if (chore) {
          const decision: DecisionResult = {
            decision: 'assign',
            primaryAssignee: assignment.assignedTo,
            reasoning: `Chore distribution: ${distribution.reasoning}`,
            confidence: distribution.balanceScore / 10,
            scheduledTime: new Date(assignment.scheduledTime),
            notifications: [this.createChoreNotification(chore, assignment)],
            calendarUpdates: [this.createCalendarUpdate(chore, assignment)],
            followUpTasks: [],
            alternativeOptions: []
          };
          
          decisions.push(decision);
          await this.executeDecision(decision);
        }
      }
      
      return decisions;
      
    } catch (error) {
      console.error('[FamilyFlowOrchestrator] Chore distribution failed:', error);
      return this.createChoreFallback(chores);
    }
  }

  /**
   * Build comprehensive decision context for AI
   */
  private buildDecisionContext(task: Task): DecisionContext {
    const availableAgents = Array.from(this.agents.values());
    const currentSchedules = availableAgents.map(agent => agent.schedule);
    
    return {
      task,
      availableAgents,
      currentSchedules,
      familyRules: this.familyRules,
      historicalPatterns: this.getRelevantPatterns(task.type),
      emergencyContacts: [], // Would be loaded from family profile
      currentDateTime: new Date(),
      weatherCondition: undefined, // Could integrate weather API
      trafficCondition: undefined  // Could integrate traffic API
    };
  }

  /**
   * Get AI decision using enhanced Gemini integration
   */
  private async getAIDecision(context: DecisionContext): Promise<any> {
    const prompt = GeminiPrompts.createDecisionPrompt(context);
    
    try {
      // Use existing Calypso API integration but with enhanced prompt
      const response = await this.callGeminiAPI(prompt);
      return JSON.parse(response);
    } catch (error) {
      console.error('[FamilyFlowOrchestrator] AI decision failed:', error);
      throw error;
    }
  }

  /**
   * Call Gemini API using existing Calypso integration
   */
  private async callGeminiAPI(prompt: string): Promise<string> {
    // Reuse the existing assignTask API but with our enhanced prompt
    const mockCalendars = Array.from(this.agents.values()).map(agent => ({
      owner: agent.name,
      events: agent.schedule.map(entry => ({
        title: entry.title,
        start: entry.start.toISOString(),
        end: entry.end.toISOString()
      }))
    }));

    try {
      const result = await assignTask(prompt, mockCalendars, new Date());
      
      // The existing API returns structured data, but we want the raw reasoning
      // For now, we'll work with the existing structure and enhance it
      return JSON.stringify({
        decision: 'assign',
        primaryAssignee: result.assignedPerson,
        reasoning: result.reasoning,
        confidence: 0.8,
        scheduledTime: result.startTime,
        estimatedCompletion: result.endTime,
        notifications: [
          {
            recipient: result.assignedPerson,
            message: `New task assigned: ${result.taskTitle}`,
            actionRequired: 'acknowledge',
            priority: 'medium',
            deadline: result.endTime
          }
        ],
        calendarUpdates: [
          {
            action: 'create',
            agentId: this.getAgentIdByName(result.assignedPerson || ''),
            eventData: {
              title: result.taskTitle,
              start: result.startTime,
              end: result.endTime,
              type: 'family'
            }
          }
        ],
        followUpTasks: []
      });
      
    } catch (error) {
      console.error('[FamilyFlowOrchestrator] Gemini API call failed:', error);
      throw error;
    }
  }

  /**
   * Process and validate AI decision
   */
  private processDecision(aiDecision: any, context: DecisionContext): DecisionResult {
    // Validate the AI decision makes sense
    const assignee = aiDecision.primaryAssignee;
    if (assignee) {
      const agent = Array.from(this.agents.values()).find(a => a.name === assignee);
      if (!agent) {
        console.warn(`[FamilyFlowOrchestrator] Unknown assignee: ${assignee}`);
        return this.createFallbackDecision(context.task);
      }
      
      // Check age-appropriateness
      if (!this.isTaskAppropriate(context.task, agent)) {
        console.warn(`[FamilyFlowOrchestrator] Inappropriate task assignment: ${context.task.type} to ${agent.name} (age ${agent.age})`);
        return this.createFallbackDecision(context.task);
      }
    }

    return {
      decision: aiDecision.decision || 'assign',
      primaryAssignee: aiDecision.primaryAssignee,
      backupAssignee: aiDecision.backupAssignee,
      reasoning: aiDecision.reasoning || 'AI decision processed',
      confidence: aiDecision.confidence || 0.7,
      scheduledTime: aiDecision.scheduledTime ? new Date(aiDecision.scheduledTime) : new Date(),
      estimatedCompletion: aiDecision.estimatedCompletion ? new Date(aiDecision.estimatedCompletion) : undefined,
      notifications: aiDecision.notifications || [],
      calendarUpdates: aiDecision.calendarUpdates || [],
      followUpTasks: aiDecision.followUpTasks || [],
      alternativeOptions: aiDecision.alternativeOptions || []
    };
  }

  /**
   * Execute the decision by notifying agents and updating systems
   */
  private async executeDecision(decision: DecisionResult): Promise<void> {
    console.log(`[FamilyFlowOrchestrator] Executing decision: ${decision.decision} - ${decision.reasoning}`);
    
    // Send notifications to family members
    for (const notification of decision.notifications) {
      await this.sendNotification(notification);
    }
    
    // Update calendars
    for (const update of decision.calendarUpdates) {
      await this.updateCalendar(update);
    }
    
    // Create follow-up tasks
    for (const followUp of decision.followUpTasks) {
      await this.scheduleFollowUpTask(followUp);
    }
    
    // Emit decision event for UI updates
    this.emit('decisionExecuted', decision);
  }

  /**
   * Send notification to family member
   */
  private async sendNotification(notification: any): Promise<void> {
    const recipientId = this.getAgentIdByName(notification.recipient);
    const agent = this.agents.get(recipientId);
    
    if (agent && 'receiveNotification' in agent) {
      const taskNotification: TaskNotification = {
        id: `notif-${Date.now()}-${Math.random()}`,
        taskId: notification.taskId || `task-${Date.now()}`,
        recipientId,
        type: 'task_assignment',
        title: 'New Task Assignment',
        message: notification.message,
        actions: ['accept', 'delegate', 'ai_decide'],
        priority: notification.priority || 'medium',
        sentAt: new Date(),
        expiresAt: notification.deadline ? new Date(notification.deadline) : undefined
      };
      
      // Cast to any to access receiveNotification method
      await (agent as any).receiveNotification(taskNotification);
    }
  }

  /**
   * Update family member's calendar
   */
  private async updateCalendar(update: any): Promise<void> {
    const agent = this.agents.get(update.agentId);
    if (agent && 'updateSchedule' in agent) {
      const newEntry = {
        id: `schedule-${Date.now()}`,
        title: update.eventData.title,
        start: new Date(update.eventData.start),
        end: new Date(update.eventData.end),
        type: update.eventData.type as any,
        priority: 'medium' as TaskPriority
      };
      
      // Cast to any to access updateSchedule method  
      const currentSchedule = [...agent.schedule];
      if (update.action === 'create') {
        currentSchedule.push(newEntry);
      }
      
      (agent as any).updateSchedule(currentSchedule);
    }
  }

  /**
   * Schedule follow-up task
   */
  private async scheduleFollowUpTask(followUp: any): Promise<void> {
    const followUpTask: Task = {
      id: `followup-${Date.now()}`,
      title: followUp.task,
      description: `Follow-up task: ${followUp.task}`,
      type: 'task' as TaskType,
      priority: followUp.priority || 'medium',
      status: 'pending',
      requestedBy: 'system',
      createdAt: new Date(),
      dueDate: new Date(followUp.dueTime),
      estimatedDuration: 30,
      requirements: [],
      dependencies: [],
      notifications: [],
      metadata: { isFollowUp: true }
    };
    
    // Recursively assign the follow-up task
    setTimeout(() => {
      this.assignTask(followUpTask);
    }, 1000);
  }

  /**
   * Check if task is appropriate for agent
   */
  private isTaskAppropriate(task: Task, agent: Agent): boolean {
    // Children can't drive
    if (['pickup', 'dropoff', 'transport'].includes(task.type) && agent.type === 'child') {
      return false;
    }
    
    // Age-specific restrictions
    if (agent.role === 'child2' && agent.age && agent.age < 10) {
      const tooHard = ['maintenance', 'appointment', 'meeting', 'financial'];
      if (tooHard.includes(task.type)) return false;
    }
    
    return true;
  }

  /**
   * Create fallback decision when AI fails
   */
  private createFallbackDecision(task: Task): DecisionResult {
    // Simple fallback logic
    const availableAgents = Array.from(this.agents.values()).filter(a => a.isAvailable);
    const bestAgent = availableAgents.reduce((best, current) => 
      current.workload < best.workload ? current : best
    );

    return {
      decision: 'assign',
      primaryAssignee: bestAgent.name,
      reasoning: 'Fallback assignment to least busy available family member',
      confidence: 0.5,
      scheduledTime: new Date(),
      notifications: [],
      calendarUpdates: [],
      followUpTasks: [],
      alternativeOptions: []
    };
  }

  /**
   * Create emergency fallback decision
   */
  private createEmergencyFallback(emergency: Task, adults: Agent[]): DecisionResult {
    const primaryResponder = adults.find(a => a.isAvailable) || adults[0];
    
    return {
      decision: 'assign',
      primaryAssignee: primaryResponder.name,
      reasoning: 'Emergency fallback - assigned to first available adult',
      confidence: 0.8,
      scheduledTime: new Date(),
      notifications: [],
      calendarUpdates: [],
      followUpTasks: [],
      alternativeOptions: []
    };
  }

  /**
   * Helper methods
   */
  private getAgentIdByName(name: string): string {
    const agent = Array.from(this.agents.values()).find(a => a.name === name);
    return agent?.id || 'unknown';
  }

  private getRelevantPatterns(taskType: TaskType): HistoricalPattern[] {
    return this.historicalPatterns.filter(p => p.taskType === taskType);
  }

  private initializeFamilyRules(): void {
    // Default family rules
    this.familyRules = [
      {
        id: 'no-driving-children',
        name: 'Children Cannot Drive',
        condition: 'task involves transportation',
        action: 'assign to adults only',
        priority: 10,
        active: true,
        exceptions: []
      },
      {
        id: 'school-hours-protection',
        name: 'School Hours Protection',
        condition: 'Monday-Friday 8 AM - 3 PM',
        action: 'do not assign non-urgent tasks to children',
        priority: 9,
        active: true,
        exceptions: ['emergency']
      }
    ];
  }

  private loadHistoricalPatterns(): void {
    // This would load from persistent storage
    this.historicalPatterns = [];
  }

  private recordDecision(decision: DecisionResult, task: Task): void {
    this.decisionHistory.push(decision);
    // This would persist to storage for learning
  }

  // Event system
  public on(event: string, listener: Function): void {
    if (!this.eventListeners.has(event)) {
      this.eventListeners.set(event, []);
    }
    this.eventListeners.get(event)!.push(listener);
  }

  private emit(event: string, data: any): void {
    const listeners = this.eventListeners.get(event);
    if (listeners) {
      listeners.forEach(listener => listener(data));
    }
  }

  /**
   * Get orchestrator status
   */
  public getStatus(): object {
    return {
      registeredAgents: this.agents.size,
      familyRules: this.familyRules.length,
      historicalPatterns: this.historicalPatterns.length,
      recentDecisions: this.decisionHistory.slice(-10).length,
      lastActivity: new Date()
    };
  }

  /**
   * Helper methods for conflict resolution and chore distribution
   */
  private createDecisionFromResolution(task: Task, action: any, reasoning: string): DecisionResult {
    return {
      decision: action.action === 'keep' ? 'assign' : 'reschedule',
      primaryAssignee: action.newAssignee,
      reasoning,
      confidence: 0.7,
      scheduledTime: action.newTime ? new Date(action.newTime) : undefined,
      notifications: [],
      calendarUpdates: [],
      followUpTasks: [],
      alternativeOptions: []
    };
  }

  private createConflictFallback(tasks: Task[]): DecisionResult[] {
    // Simple fallback: reschedule lower priority tasks
    return tasks.map(task => ({
      decision: task.priority === 'high' ? 'assign' : 'reschedule' as any,
      primaryAssignee: task.assignedTo,
      reasoning: 'Conflict fallback - rescheduling lower priority tasks',
      confidence: 0.5,
      notifications: [],
      calendarUpdates: [],
      followUpTasks: [],
      alternativeOptions: []
    }));
  }

  private createChoreNotification(chore: Task, assignment: any): TaskNotification {
    return {
      id: `chore-${Date.now()}`,
      taskId: chore.id,
      recipientId: this.getAgentIdByName(assignment.assignedTo),
      type: 'task_assignment',
      title: 'New Chore Assignment',
      message: `You've been assigned: ${assignment.choreName}`,
      actions: ['accept', 'decline'],
      priority: 'medium',
      sentAt: new Date()
    };
  }

  private createCalendarUpdate(chore: Task, assignment: any): any {
    return {
      action: 'create',
      agentId: this.getAgentIdByName(assignment.assignedTo),
      eventData: {
        title: assignment.choreName,
        start: assignment.scheduledTime,
        end: new Date(new Date(assignment.scheduledTime).getTime() + assignment.estimatedDuration * 60000),
        type: 'chore'
      }
    };
  }

  private createChoreFallback(chores: Task[]): DecisionResult[] {
    // Simple round-robin assignment
    const agents = Array.from(this.agents.values());
    let agentIndex = 0;
    
    return chores.map(chore => ({
      decision: 'assign' as any,
      primaryAssignee: agents[agentIndex++ % agents.length].name,
      reasoning: 'Chore fallback - round-robin assignment',
      confidence: 0.6,
      notifications: [],
      calendarUpdates: [],
      followUpTasks: [],
      alternativeOptions: []
    }));
  }
}