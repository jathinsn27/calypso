/**
 * AgentSystemDemo - Demonstration and testing of the Multi-Agent Family Coordination System
 * Shows how all components work together with real-world scenarios
 */

import { AgentSystem } from '../AgentSystem';
import { CalypsoIntegration } from '../integration/CalypsoIntegration';
import { FamilyMetrics } from '../analytics/FamilyMetrics';
import { FamilyMember } from '../../types';
import { FAMILY_MEMBERS } from '../../constants';

export class AgentSystemDemo {
  private agentSystem: AgentSystem;
  private integration: CalypsoIntegration;
  private metrics: FamilyMetrics;
  private isRunning: boolean = false;

  constructor() {
    // Initialize all components
    this.agentSystem = new AgentSystem({
      enableNotifications: true,
      enableGamification: true,
      debugMode: true,
      integrationMode: 'calypso'
    });

    this.integration = new CalypsoIntegration(this.agentSystem, {
      enableChatIntegration: true,
      enableCalendarIntegration: true,
      enableNotificationPopups: true,
      debugMode: true
    });

    this.metrics = new FamilyMetrics();

    this.setupEventHandlers();
    console.log('[AgentSystemDemo] Demo environment initialized');
  }

  /**
   * Initialize and run the demo
   */
  public async runDemo(): Promise<void> {
    if (this.isRunning) {
      console.warn('[AgentSystemDemo] Demo already running');
      return;
    }

    try {
      console.log('🚀 Starting Multi-Agent Family Coordination System Demo');
      this.isRunning = true;

      // Initialize with Calypso family members
      await this.integration.initialize(FAMILY_MEMBERS);
      
      // Set up metrics tracking
      this.metrics.setAgents(this.agentSystem.getAllAgents());

      // Run demonstration scenarios
      await this.runDemoScenarios();

      // Show final results
      this.displayResults();

    } catch (error) {
      console.error('[AgentSystemDemo] Demo failed:', error);
    } finally {
      this.isRunning = false;
    }
  }

  /**
   * Run various demonstration scenarios
   */
  private async runDemoScenarios(): Promise<void> {
    console.log('\n📋 Running Family Coordination Scenarios...\n');

    // Scenario 1: Morning Routine Coordination
    await this.runScenario('Morning Routine', async () => {
      console.log('🌅 Scenario 1: Morning Routine Coordination');
      
      await this.simulateTask({
        title: 'Prepare school lunches',
        description: 'Make lunch boxes for Emma and Alex',
        type: 'preparation',
        priority: 'medium',
        estimatedDuration: 20
      });

      await this.simulateTask({
        title: 'Help Alex get ready for school',
        description: 'Make sure Alex brushes teeth, gets dressed, and packs backpack',
        type: 'childcare',
        priority: 'high',
        estimatedDuration: 15
      });

      await this.delay(2000); // Wait between tasks
    });

    // Scenario 2: School Emergency
    await this.runScenario('School Emergency', async () => {
      console.log('🚨 Scenario 2: Emergency Pickup Required');
      
      await this.agentSystem.handleEmergency({
        title: 'Alex fell at school - pickup needed',
        description: 'School nurse called: Alex scraped knee at recess, needs to go home',
        type: 'emergency',
        location: 'Roosevelt Elementary School',
        priority: 'emergency'
      });
    });

    // Scenario 3: Homework Help Coordination
    await this.runScenario('Educational Support', async () => {
      console.log('📚 Scenario 3: Homework Help Request');
      
      await this.simulateTask({
        title: 'Help Emma with math homework',
        description: 'Fractions and decimals worksheet - due tomorrow',
        type: 'homework',
        priority: 'medium',
        estimatedDuration: 45
      });

      // Simulate Emma needing help with a harder problem
      await this.agentSystem.sendNotification('emma', {
        type: 'approval_request',
        title: 'I need help! 🤔',
        message: 'This math problem is really hard. Can someone help me?',
        actions: ['accept', 'need_help'],
        priority: 'medium'
      });
    });

    // Scenario 4: Weekend Chore Distribution
    await this.runScenario('Chore Distribution', async () => {
      console.log('🧹 Scenario 4: Weekend Chore Assignment');
      
      const chores = [
        { title: 'Clean living room', estimatedDuration: 30 },
        { title: 'Organize toy room', estimatedDuration: 25 },
        { title: 'Feed and walk the dog', estimatedDuration: 15 },
        { title: 'Take out trash and recycling', estimatedDuration: 10 },
        { title: 'Vacuum upstairs', estimatedDuration: 20 }
      ];

      for (const chore of chores) {
        await this.simulateTask({
          ...chore,
          type: 'chore',
          priority: 'low'
        });
        await this.delay(1000);
      }
    });

    // Scenario 5: Evening Activity Coordination
    await this.runScenario('Activity Coordination', async () => {
      console.log('🏃‍♀️ Scenario 5: Evening Activity Pickup');
      
      await this.simulateTask({
        title: 'Pick up Emma from soccer practice',
        description: 'Practice ends at 6:00 PM at Memorial Park',
        type: 'pickup',
        priority: 'high',
        dueDate: new Date(Date.now() + 2 * 60 * 60 * 1000), // 2 hours from now
        location: 'Memorial Park Soccer Fields'
      });

      await this.simulateTask({
        title: 'Drive Alex to piano lesson',
        description: 'Lesson at 6:30 PM with Mrs. Johnson',
        type: 'dropoff',
        priority: 'high', 
        dueDate: new Date(Date.now() + 2.5 * 60 * 60 * 1000), // 2.5 hours from now
        location: 'Music Academy Downtown'
      });
    });

    // Scenario 6: Family Chat Integration
    await this.runScenario('Chat Integration', async () => {
      console.log('💬 Scenario 6: Family Chat Coordination');
      
      // Simulate different types of chat messages
      const chatMessages = [
        'Who can pick up Alex from soccer practice today?',
        'Emma needs help with her science project',
        'Ask mom if she can handle the grocery shopping',
        'Emergency: Alex forgot his lunch at home!',
        'Plan our family movie night for Saturday'
      ];

      for (const message of chatMessages) {
        console.log(`💬 Chat: "${message}"`);
        try {
          const response = await this.integration.processChatMessage(
            message,
            this.generateMockCalendars(),
            new Date()
          );
          console.log(`🤖 Response: ${response.reasoning}`);
        } catch (error) {
          console.error('Chat processing error:', error);
        }
        await this.delay(1500);
      }
    });

    console.log('\n✅ All scenarios completed!\n');
  }

  /**
   * Simulate a task assignment
   */
  private async simulateTask(taskData: any): Promise<void> {
    try {
      const decision = await this.agentSystem.assignTask(taskData);
      console.log(`📋 Task "${taskData.title}" assigned to ${decision.primaryAssignee}`);
      console.log(`   Reason: ${decision.reasoning}`);
      
      // Record metrics
      this.metrics.recordDecision(decision);
      
      // Simulate task completion after a short delay
      setTimeout(() => {
        this.simulateTaskCompletion(taskData, decision.primaryAssignee);
      }, 3000);
      
    } catch (error) {
      console.error(`❌ Failed to assign task "${taskData.title}":`, error);
    }
  }

  /**
   * Simulate task completion
   */
  private simulateTaskCompletion(taskData: any, assignee?: string): void {
    if (assignee) {
      console.log(`✅ ${assignee} completed: "${taskData.title}"`);
      
      // Record task completion
      const completedTask = {
        ...taskData,
        id: `task-${Date.now()}`,
        status: 'completed' as any,
        assignedTo: assignee,
        createdAt: new Date(),
        requirements: [],
        dependencies: [],
        notifications: [],
        metadata: { 
          completionTime: taskData.estimatedDuration,
          simulatedCompletion: true 
        }
      };
      
      this.metrics.recordTask(completedTask);
      
      // Simulate gamification for children
      if (['emma', 'alex'].includes(assignee?.toLowerCase() || '')) {
        this.simulateGamificationReward(assignee, taskData);
      }
    }
  }

  /**
   * Simulate gamification reward
   */
  private simulateGamificationReward(agentName: string, taskData: any): void {
    const points = this.calculateTaskPoints(taskData);
    console.log(`⭐ ${agentName} earned ${points} points for completing "${taskData.title}"!`);
    
    // Randomly trigger level up or badge
    if (Math.random() < 0.3) { // 30% chance
      console.log(`🎉 ${agentName} leveled up! Amazing work! 🌟`);
    }
  }

  /**
   * Calculate points for task (gamification)
   */
  private calculateTaskPoints(taskData: any): number {
    const basePoints = taskData.type === 'chore' ? 15 : taskData.type === 'homework' ? 25 : 10;
    const priorityMultiplier = taskData.priority === 'high' ? 1.5 : taskData.priority === 'emergency' ? 2 : 1;
    return Math.round(basePoints * priorityMultiplier);
  }

  /**
   * Run a named scenario with error handling
   */
  private async runScenario(name: string, scenario: () => Promise<void>): Promise<void> {
    try {
      await scenario();
      console.log(`✅ Scenario "${name}" completed successfully\n`);
    } catch (error) {
      console.error(`❌ Scenario "${name}" failed:`, error, '\n');
    }
  }

  /**
   * Display final results and analytics
   */
  private displayResults(): void {
    console.log('\n📊 DEMO RESULTS AND ANALYTICS\n');
    console.log('═'.repeat(50));
    
    // System Status
    const systemStatus = this.agentSystem.getSystemStatus();
    console.log('\n🖥️  SYSTEM STATUS:');
    console.log(`   Agents: ${systemStatus.agentCount}`);
    console.log(`   Initialized: ${systemStatus.initialized}`);
    console.log(`   Notifications Sent: ${systemStatus.notificationStats.total}`);
    console.log(`   Response Rate: ${(systemStatus.notificationStats.responseRate * 100).toFixed(1)}%`);
    
    // Family Analytics
    const analytics = this.agentSystem.getFamilyAnalytics();
    console.log('\n👨‍👩‍👧‍👦 FAMILY ANALYTICS:');
    console.log(`   Total Tasks: ${analytics.totalTasks}`);
    console.log(`   Completed: ${analytics.completedTasks}`);
    console.log(`   Efficiency Score: ${analytics.efficiencyScore}/10`);
    console.log(`   Satisfaction: ${analytics.satisfactionScore.toFixed(1)}/5`);
    console.log(`   Avg Response Time: ${(analytics.avgResponseTime / 1000 / 60).toFixed(1)} minutes`);
    
    // Workload Distribution
    console.log('\n⚖️  WORKLOAD DISTRIBUTION:');
    Object.entries(analytics.workloadDistribution).forEach(([member, workload]) => {
      const status = workload >= 8 ? '🔴' : workload >= 5 ? '🟡' : '🟢';
      console.log(`   ${status} ${member}: ${workload}/10`);
    });
    
    // Task Metrics
    const taskMetrics = this.metrics.getTaskMetrics();
    console.log('\n📋 TASK METRICS:');
    console.log(`   By Type:`, JSON.stringify(taskMetrics.tasksByType, null, 2));
    console.log(`   By Priority:`, JSON.stringify(taskMetrics.tasksByPriority, null, 2));
    console.log(`   Completion Rate by Agent:`, 
      Object.entries(taskMetrics.completionRateByAgent)
        .map(([agent, rate]) => `${agent}: ${(rate * 100).toFixed(0)}%`)
        .join(', ')
    );
    
    // Gamification (for children)
    const gamification = this.metrics.getGamificationMetrics();
    console.log('\n🎮 GAMIFICATION METRICS:');
    console.log(`   Total Points Awarded: ${gamification.totalPointsAwarded}`);
    console.log(`   Badges Earned: ${gamification.badgesEarned}`);
    console.log(`   Engagement Score: ${gamification.engagementScore}/10`);
    
    // AI Insights
    const insights = this.metrics.generateInsights();
    console.log('\n🧠 AI INSIGHTS:');
    insights.forEach(insight => {
      console.log(`   ${insight}`);
    });
    
    // Agent Status
    console.log('\n👤 AGENT STATUS:');
    this.agentSystem.getAllAgents().forEach(agent => {
      const state = agent.getState();
      const mood = this.integration.getAgentUIData(agent.id)?.mood || 'Available';
      console.log(`   ${agent.name}: ${mood} (${state.currentTasks.length} tasks, ${state.workloadScore}/10 load)`);
    });
    
    console.log('\n═'.repeat(50));
    console.log('🎯 Demo completed successfully!');
    console.log('✨ Multi-Agent Family Coordination System is ready for use!');
  }

  /**
   * Generate mock calendar data
   */
  private generateMockCalendars(): any[] {
    return FAMILY_MEMBERS.map(member => ({
      owner: member.name,
      events: [
        {
          title: 'Sample Event',
          start: new Date().toISOString(),
          end: new Date(Date.now() + 60 * 60 * 1000).toISOString()
        }
      ]
    }));
  }

  /**
   * Setup event handlers for demonstration
   */
  private setupEventHandlers(): void {
    // Agent system events
    this.agentSystem.on('taskAssigned', (data) => {
      if (this.isRunning) {
        console.log(`📋 [Event] Task assigned: ${data.task.title} → ${data.decision.primaryAssignee}`);
      }
    });

    this.agentSystem.on('emergencyHandled', (data) => {
      console.log(`🚨 [Event] Emergency handled: ${data.emergency.title}`);
    });

    this.agentSystem.on('levelUp', (data) => {
      console.log(`🎉 [Event] Level up: ${data.agent?.name} reached Level ${data.newLevel}!`);
    });

    // Integration events
    this.integration.onNotificationReceived((notification) => {
      if (this.isRunning) {
        console.log(`🔔 [Event] Notification: ${notification.title} → ${notification.agentId}`);
      }
    });

    this.integration.onChatMessage((message) => {
      if (this.isRunning) {
        console.log(`💬 [Event] Chat: ${message.content.substring(0, 50)}...`);
      }
    });
  }

  /**
   * Utility function for delays
   */
  private delay(ms: number): Promise<void> {
    return new Promise(resolve => setTimeout(resolve, ms));
  }

  /**
   * Run specific scenario for testing
   */
  public async runSpecificScenario(scenarioName: string): Promise<void> {
    await this.integration.initialize(FAMILY_MEMBERS);
    this.metrics.setAgents(this.agentSystem.getAllAgents());
    
    switch (scenarioName.toLowerCase()) {
      case 'pickup':
        await this.runScenario('Pickup Test', async () => {
          await this.agentSystem.simulateScenario('pickup_conflict');
        });
        break;
        
      case 'homework':
        await this.runScenario('Homework Test', async () => {
          await this.agentSystem.simulateScenario('homework_help');
        });
        break;
        
      case 'emergency':
        await this.runScenario('Emergency Test', async () => {
          await this.agentSystem.simulateScenario('emergency');
        });
        break;
        
      case 'chores':
        await this.runScenario('Chores Test', async () => {
          await this.agentSystem.simulateScenario('chore_distribution');
        });
        break;
        
      default:
        console.warn(`Unknown scenario: ${scenarioName}`);
        return;
    }
    
    this.displayResults();
  }

  /**
   * Get current family status for UI integration
   */
  public getFamilyStatus(): any {
    return this.integration.getFamilyStatus();
  }

  /**
   * Cleanup demo resources
   */
  public cleanup(): void {
    this.integration.cleanup();
    this.agentSystem.cleanup();
    this.isRunning = false;
    console.log('[AgentSystemDemo] Cleanup completed');
  }
}

// Export for use in Calypso application
export const createAgentDemo = (): AgentSystemDemo => {
  return new AgentSystemDemo();
};

// For testing in development
if (typeof window !== 'undefined') {
  (window as any).AgentSystemDemo = AgentSystemDemo;
  (window as any).createAgentDemo = createAgentDemo;
}