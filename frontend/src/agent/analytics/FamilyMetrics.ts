/**
 * FamilyMetrics - Analytics and performance tracking for family coordination
 * Tracks task distribution, workload balance, and family efficiency metrics
 */

import { 
  Agent, 
  Task, 
  DecisionResult, 
  FamilyAnalytics,
  TaskNotification,
  PerformanceMetrics
} from '../types/AgentTypes';

export interface MetricDataPoint {
  timestamp: Date;
  value: number;
  metadata?: Record<string, any>;
}

export interface TaskMetrics {
  totalTasks: number;
  completedTasks: number;
  pendingTasks: number;
  averageCompletionTime: number;
  tasksByType: Record<string, number>;
  tasksByPriority: Record<string, number>;
  tasksByAgent: Record<string, number>;
  completionRateByAgent: Record<string, number>;
}

export interface WorkloadMetrics {
  currentWorkload: Record<string, number>;
  averageWorkload: Record<string, number>;
  workloadBalance: number; // 0-1, where 1 is perfectly balanced
  overloadedAgents: string[];
  underutilizedAgents: string[];
}

export interface ResponseMetrics {
  averageResponseTime: number;
  responseRateByAgent: Record<string, number>;
  approvalRate: number;
  delegationRate: number;
  aiDecisionRate: number;
  declineRate: number;
}

export interface GamificationMetrics {
  totalPointsAwarded: number;
  levelDistribution: Record<number, number>;
  badgesEarned: number;
  challengesCompleted: number;
  rewardsRedeemed: number;
  engagementScore: number; // 0-10
}

export class FamilyMetrics {
  private agents: Map<string, Agent> = new Map();
  private tasks: Task[] = [];
  private decisions: DecisionResult[] = [];
  private notifications: TaskNotification[] = [];
  
  // Time-series data
  private workloadHistory: Map<string, MetricDataPoint[]> = new Map();
  private taskCompletionHistory: MetricDataPoint[] = [];
  private responseTimeHistory: MetricDataPoint[] = [];
  
  // Configuration
  private readonly maxHistorySize = 1000;
  private readonly sampleInterval = 15 * 60 * 1000; // 15 minutes
  
  constructor() {
    this.startMetricsCollection();
    console.log('[FamilyMetrics] Analytics system initialized');
  }

  /**
   * Register agents for tracking
   */
  public setAgents(agents: Agent[]): void {
    this.agents.clear();
    agents.forEach(agent => {
      this.agents.set(agent.id, agent);
      
      // Initialize workload history
      if (!this.workloadHistory.has(agent.id)) {
        this.workloadHistory.set(agent.id, []);
      }
    });
    
    console.log(`[FamilyMetrics] Tracking ${agents.length} agents`);
  }

  /**
   * Record task creation/completion
   */
  public recordTask(task: Task): void {
    this.tasks.push(task);
    
    if (task.status === 'completed') {
      this.recordTaskCompletion(task);
    }
    
    this.trimHistory();
  }

  /**
   * Record decision made by orchestrator
   */
  public recordDecision(decision: DecisionResult): void {
    this.decisions.push(decision);
    this.trimHistory();
  }

  /**
   * Record notification sent/responded
   */
  public recordNotification(notification: TaskNotification): void {
    this.notifications.push(notification);
    
    if (notification.respondedAt && notification.sentAt) {
      const responseTime = notification.respondedAt.getTime() - notification.sentAt.getTime();
      this.recordResponseTime(responseTime);
    }
    
    this.trimHistory();
  }

  /**
   * Get comprehensive family analytics
   */
  public getFamilyAnalytics(timeframe?: { start: Date; end: Date }): FamilyAnalytics {
    const now = new Date();
    const defaultStart = new Date(now.getTime() - 7 * 24 * 60 * 60 * 1000); // Last 7 days
    
    const start = timeframe?.start || defaultStart;
    const end = timeframe?.end || now;
    
    const filteredTasks = this.getTasksInTimeframe(start, end);
    const filteredDecisions = this.getDecisionsInTimeframe(start, end);
    const filteredNotifications = this.getNotificationsInTimeframe(start, end);
    
    return {
      totalTasks: filteredTasks.length,
      completedTasks: filteredTasks.filter(t => t.status === 'completed').length,
      avgResponseTime: this.calculateAverageResponseTime(filteredNotifications),
      workloadDistribution: this.getWorkloadDistribution(),
      conflictResolution: this.getConflictResolutions(filteredDecisions),
      efficiencyScore: this.calculateEfficiencyScore(filteredTasks, filteredDecisions),
      satisfactionScore: this.calculateSatisfactionScore(),
      timeframe: { start, end }
    };
  }

  /**
   * Get task metrics
   */
  public getTaskMetrics(timeframe?: { start: Date; end: Date }): TaskMetrics {
    const tasks = timeframe 
      ? this.getTasksInTimeframe(timeframe.start, timeframe.end)
      : this.tasks;
    
    const completed = tasks.filter(t => t.status === 'completed');
    const pending = tasks.filter(t => t.status === 'pending' || t.status === 'in_progress');
    
    return {
      totalTasks: tasks.length,
      completedTasks: completed.length,
      pendingTasks: pending.length,
      averageCompletionTime: this.calculateAverageCompletionTime(completed),
      tasksByType: this.groupTasksByField(tasks, 'type'),
      tasksByPriority: this.groupTasksByField(tasks, 'priority'),
      tasksByAgent: this.groupTasksByAssignee(tasks),
      completionRateByAgent: this.calculateCompletionRateByAgent(tasks)
    };
  }

  /**
   * Get workload metrics
   */
  public getWorkloadMetrics(): WorkloadMetrics {
    const currentWorkload: Record<string, number> = {};
    const averageWorkload: Record<string, number> = {};
    
    Array.from(this.agents.values()).forEach(agent => {
      currentWorkload[agent.name] = agent.workload;
      averageWorkload[agent.name] = this.calculateAverageWorkload(agent.id);
    });
    
    const workloadValues = Object.values(currentWorkload);
    const mean = workloadValues.reduce((sum, val) => sum + val, 0) / workloadValues.length;
    const variance = workloadValues.reduce((sum, val) => sum + Math.pow(val - mean, 2), 0) / workloadValues.length;
    const workloadBalance = Math.max(0, 1 - Math.sqrt(variance) / 10); // Normalize to 0-1
    
    return {
      currentWorkload,
      averageWorkload,
      workloadBalance,
      overloadedAgents: Object.entries(currentWorkload)
        .filter(([_, workload]) => workload >= 8)
        .map(([name]) => name),
      underutilizedAgents: Object.entries(currentWorkload)
        .filter(([_, workload]) => workload <= 2)
        .map(([name]) => name)
    };
  }

  /**
   * Get response metrics
   */
  public getResponseMetrics(timeframe?: { start: Date; end: Date }): ResponseMetrics {
    const notifications = timeframe
      ? this.getNotificationsInTimeframe(timeframe.start, timeframe.end)
      : this.notifications;
    
    const responded = notifications.filter(n => n.respondedAt);
    const approved = responded.filter(n => n.response?.action === 'accept');
    const delegated = responded.filter(n => n.response?.action === 'delegate');
    const aiDecided = responded.filter(n => n.response?.action === 'ai_decide');
    const declined = responded.filter(n => n.response?.action === 'decline');
    
    const responsesByAgent: Record<string, number> = {};
    const totalByAgent: Record<string, number> = {};
    
    notifications.forEach(n => {
      const agentName = this.getAgentNameById(n.recipientId);
      totalByAgent[agentName] = (totalByAgent[agentName] || 0) + 1;
      
      if (n.respondedAt) {
        responsesByAgent[agentName] = (responsesByAgent[agentName] || 0) + 1;
      }
    });
    
    const responseRateByAgent: Record<string, number> = {};
    Object.keys(totalByAgent).forEach(agentName => {
      responseRateByAgent[agentName] = (responsesByAgent[agentName] || 0) / totalByAgent[agentName];
    });
    
    return {
      averageResponseTime: this.calculateAverageResponseTime(notifications),
      responseRateByAgent,
      approvalRate: responded.length > 0 ? approved.length / responded.length : 0,
      delegationRate: responded.length > 0 ? delegated.length / responded.length : 0,
      aiDecisionRate: responded.length > 0 ? aiDecided.length / responded.length : 0,
      declineRate: responded.length > 0 ? declined.length / responded.length : 0
    };
  }

  /**
   * Get gamification metrics (for children)
   */
  public getGamificationMetrics(): GamificationMetrics {
    const childAgents = Array.from(this.agents.values()).filter(a => a.type === 'child');
    let totalPoints = 0;
    let totalBadges = 0;
    let totalChallenges = 0;
    let totalRewards = 0;
    const levelDistribution: Record<number, number> = {};
    
    childAgents.forEach(agent => {
      if ('getGamificationStatus' in agent) {
        const status = (agent as any).getGamificationStatus();
        totalPoints += status.points;
        totalBadges += status.badges.length;
        totalChallenges += status.challenges.filter((c: any) => c.completed).length;
        totalRewards += status.rewards.filter((r: any) => r.claimedAt).length;
        
        levelDistribution[status.level] = (levelDistribution[status.level] || 0) + 1;
      }
    });
    
    const engagementScore = this.calculateEngagementScore(childAgents);
    
    return {
      totalPointsAwarded: totalPoints,
      levelDistribution,
      badgesEarned: totalBadges,
      challengesCompleted: totalChallenges,
      rewardsRedeemed: totalRewards,
      engagementScore
    };
  }

  /**
   * Get trend data for charts
   */
  public getWorkloadTrend(agentId: string, hours: number = 24): MetricDataPoint[] {
    const history = this.workloadHistory.get(agentId) || [];
    const cutoff = new Date(Date.now() - hours * 60 * 60 * 1000);
    
    return history.filter(point => point.timestamp >= cutoff);
  }

  /**
   * Get task completion trend
   */
  public getTaskCompletionTrend(hours: number = 24): MetricDataPoint[] {
    const cutoff = new Date(Date.now() - hours * 60 * 60 * 1000);
    return this.taskCompletionHistory.filter(point => point.timestamp >= cutoff);
  }

  /**
   * Get response time trend
   */
  public getResponseTimeTrend(hours: number = 24): MetricDataPoint[] {
    const cutoff = new Date(Date.now() - hours * 60 * 60 * 1000);
    return this.responseTimeHistory.filter(point => point.timestamp >= cutoff);
  }

  /**
   * Generate insights and recommendations
   */
  public generateInsights(): string[] {
    const insights: string[] = [];
    const workloadMetrics = this.getWorkloadMetrics();
    const taskMetrics = this.getTaskMetrics();
    const responseMetrics = this.getResponseMetrics();
    
    // Workload insights
    if (workloadMetrics.workloadBalance < 0.6) {
      insights.push('⚖️ Workload is unbalanced - consider redistributing tasks');
    }
    
    if (workloadMetrics.overloadedAgents.length > 0) {
      insights.push(`🔥 ${workloadMetrics.overloadedAgents.join(', ')} appear(s) overloaded`);
    }
    
    // Task completion insights
    const completionRate = taskMetrics.completedTasks / taskMetrics.totalTasks;
    if (completionRate < 0.8) {
      insights.push('📉 Task completion rate is below 80% - check for blockers');
    }
    
    // Response insights
    if (responseMetrics.averageResponseTime > 60 * 60 * 1000) { // 1 hour
      insights.push('⏰ Average response time is over 1 hour - consider adjusting notification settings');
    }
    
    if (responseMetrics.aiDecisionRate > 0.3) {
      insights.push('🤖 High AI decision rate - family may need more time for manual decisions');
    }
    
    // Positive insights
    if (workloadMetrics.workloadBalance > 0.8) {
      insights.push('✅ Great job! Workload is well balanced across the family');
    }
    
    if (completionRate > 0.9) {
      insights.push('🎉 Excellent task completion rate! The family is working great together');
    }
    
    return insights;
  }

  /**
   * Start automatic metrics collection
   */
  private startMetricsCollection(): void {
    setInterval(() => {
      this.collectWorkloadSample();
    }, this.sampleInterval);
  }

  /**
   * Collect workload samples for all agents
   */
  private collectWorkloadSample(): void {
    const timestamp = new Date();
    
    Array.from(this.agents.values()).forEach(agent => {
      const history = this.workloadHistory.get(agent.id) || [];
      history.push({
        timestamp,
        value: agent.workload,
        metadata: {
          isAvailable: agent.isAvailable,
          tasksCount: agent.getState?.()?.currentTasks?.length || 0
        }
      });
      
      // Keep only recent history
      if (history.length > this.maxHistorySize) {
        history.shift();
      }
      
      this.workloadHistory.set(agent.id, history);
    });
  }

  /**
   * Record task completion
   */
  private recordTaskCompletion(task: Task): void {
    this.taskCompletionHistory.push({
      timestamp: new Date(),
      value: 1,
      metadata: {
        taskId: task.id,
        type: task.type,
        priority: task.priority,
        assignedTo: task.assignedTo,
        completionTime: task.metadata?.completionTime
      }
    });
    
    if (this.taskCompletionHistory.length > this.maxHistorySize) {
      this.taskCompletionHistory.shift();
    }
  }

  /**
   * Record response time
   */
  private recordResponseTime(responseTimeMs: number): void {
    this.responseTimeHistory.push({
      timestamp: new Date(),
      value: responseTimeMs,
      metadata: { unit: 'milliseconds' }
    });
    
    if (this.responseTimeHistory.length > this.maxHistorySize) {
      this.responseTimeHistory.shift();
    }
  }

  /**
   * Helper methods for calculations
   */
  private getTasksInTimeframe(start: Date, end: Date): Task[] {
    return this.tasks.filter(task => 
      task.createdAt >= start && task.createdAt <= end
    );
  }

  private getDecisionsInTimeframe(start: Date, end: Date): DecisionResult[] {
    return this.decisions.filter(decision =>
      decision.scheduledTime && decision.scheduledTime >= start && decision.scheduledTime <= end
    );
  }

  private getNotificationsInTimeframe(start: Date, end: Date): TaskNotification[] {
    return this.notifications.filter(notification =>
      notification.sentAt >= start && notification.sentAt <= end
    );
  }

  private calculateAverageResponseTime(notifications: TaskNotification[]): number {
    const responded = notifications.filter(n => n.respondedAt && n.sentAt);
    if (responded.length === 0) return 0;
    
    const totalTime = responded.reduce((sum, n) => 
      sum + (n.respondedAt!.getTime() - n.sentAt.getTime()), 0
    );
    
    return totalTime / responded.length;
  }

  private calculateAverageCompletionTime(completedTasks: Task[]): number {
    const tasksWithTime = completedTasks.filter(t => t.metadata?.completionTime);
    if (tasksWithTime.length === 0) return 0;
    
    const totalTime = tasksWithTime.reduce((sum, t) => sum + t.metadata.completionTime, 0);
    return totalTime / tasksWithTime.length;
  }

  private getWorkloadDistribution(): Record<string, number> {
    const distribution: Record<string, number> = {};
    Array.from(this.agents.values()).forEach(agent => {
      distribution[agent.name] = agent.workload;
    });
    return distribution;
  }

  private getConflictResolutions(decisions: DecisionResult[]): any[] {
    // This would analyze decisions for conflict resolution patterns
    return [];
  }

  private calculateEfficiencyScore(tasks: Task[], decisions: DecisionResult[]): number {
    const completionRate = tasks.filter(t => t.status === 'completed').length / Math.max(tasks.length, 1);
    const avgConfidence = decisions.reduce((sum, d) => sum + (d.confidence || 0), 0) / Math.max(decisions.length, 1);
    
    return Math.round((completionRate + avgConfidence) * 5); // Scale to 0-10
  }

  private calculateSatisfactionScore(): number {
    const agents = Array.from(this.agents.values());
    const avgSatisfaction = agents.reduce((sum, agent) => {
      const metrics = agent.getState?.()?.performanceMetrics;
      return sum + (metrics?.satisfactionScore || 5);
    }, 0) / Math.max(agents.length, 1);
    
    return avgSatisfaction;
  }

  private calculateAverageWorkload(agentId: string): number {
    const history = this.workloadHistory.get(agentId) || [];
    if (history.length === 0) return 0;
    
    const total = history.reduce((sum, point) => sum + point.value, 0);
    return total / history.length;
  }

  private groupTasksByField(tasks: Task[], field: keyof Task): Record<string, number> {
    return tasks.reduce((groups, task) => {
      const key = String(task[field]);
      groups[key] = (groups[key] || 0) + 1;
      return groups;
    }, {} as Record<string, number>);
  }

  private groupTasksByAssignee(tasks: Task[]): Record<string, number> {
    return tasks.reduce((groups, task) => {
      const assignee = task.assignedTo || 'Unassigned';
      const agentName = this.getAgentNameById(assignee);
      groups[agentName] = (groups[agentName] || 0) + 1;
      return groups;
    }, {} as Record<string, number>);
  }

  private calculateCompletionRateByAgent(tasks: Task[]): Record<string, number> {
    const totalByAgent: Record<string, number> = {};
    const completedByAgent: Record<string, number> = {};
    
    tasks.forEach(task => {
      const agentName = this.getAgentNameById(task.assignedTo || '');
      totalByAgent[agentName] = (totalByAgent[agentName] || 0) + 1;
      
      if (task.status === 'completed') {
        completedByAgent[agentName] = (completedByAgent[agentName] || 0) + 1;
      }
    });
    
    const completionRates: Record<string, number> = {};
    Object.keys(totalByAgent).forEach(agentName => {
      completionRates[agentName] = (completedByAgent[agentName] || 0) / totalByAgent[agentName];
    });
    
    return completionRates;
  }

  private calculateEngagementScore(childAgents: Agent[]): number {
    if (childAgents.length === 0) return 0;
    
    // Calculate based on activity, completion rates, and gamification participation
    const totalScore = childAgents.reduce((sum, agent) => {
      const state = agent.getState?.();
      const completionRate = state?.performanceMetrics?.onTimeRate || 0;
      const activityLevel = Math.min(1, (state?.currentTasks?.length || 0) / 3);
      const recentActivity = state?.lastDecisionTime 
        ? Math.max(0, 1 - (Date.now() - state.lastDecisionTime.getTime()) / (24 * 60 * 60 * 1000))
        : 0;
      
      return sum + (completionRate + activityLevel + recentActivity) / 3;
    }, 0);
    
    return Math.round((totalScore / childAgents.length) * 10);
  }

  private getAgentNameById(id: string): string {
    const agent = this.agents.get(id);
    return agent?.name || id;
  }

  private trimHistory(): void {
    // Keep arrays within reasonable size limits
    if (this.tasks.length > this.maxHistorySize) {
      this.tasks = this.tasks.slice(-this.maxHistorySize);
    }
    
    if (this.decisions.length > this.maxHistorySize) {
      this.decisions = this.decisions.slice(-this.maxHistorySize);
    }
    
    if (this.notifications.length > this.maxHistorySize) {
      this.notifications = this.notifications.slice(-this.maxHistorySize);
    }
  }

  /**
   * Export metrics for external analysis
   */
  public exportMetrics(): object {
    return {
      familyAnalytics: this.getFamilyAnalytics(),
      taskMetrics: this.getTaskMetrics(),
      workloadMetrics: this.getWorkloadMetrics(),
      responseMetrics: this.getResponseMetrics(),
      gamificationMetrics: this.getGamificationMetrics(),
      insights: this.generateInsights(),
      exportedAt: new Date().toISOString()
    };
  }
}