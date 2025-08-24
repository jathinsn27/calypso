/**
 * EmmaAgent (12) - Study Group Coordinator & Creative Activities Lead
 * Specializes in academic tasks, creative projects, and peer coordination
 */

import { BaseAgent } from '../base/BaseAgent';
import { 
  DecisionContext, 
  NotificationResponse, 
  TaskNotification,
  Task,
  GamificationProfile,
  Badge,
  Reward,
  Challenge
} from '../../types/AgentTypes';

export class EmmaAgent extends BaseAgent {
  private gamificationProfile: GamificationProfile = {
    level: 5,
    points: 450,
    streakDays: 12,
    badges: [],
    rewards: [],
    challenges: []
  };
  
  protected initializeAgent(): void {
    // Emma's specific preferences and skills
    this.skills = [
      'academic_excellence',
      'creative_projects',
      'peer_coordination',
      'art_and_crafts',
      'reading_comprehension',
      'social_planning',
      'responsibility_modeling',
      'study_group_leadership'
    ];

    this.voiceEnabled = false; // 12-year-old prefers text/app notifications

    // Set default preferences for Emma
    this.preferences = {
      preferredMorningTasks: [
        'morning_chores',
        'school_preparation',
        'breakfast_help'
      ],
      preferredEveningTasks: [
        'homework_completion',
        'creative_projects',
        'room_organization',
        'reading_time',
        'younger_sibling_help'
      ],
      workingHours: {
        start: '07:00',
        end: '20:00'
      },
      notificationSettings: {
        enabled: true,
        channels: ['app'], // No voice or email for child
        quietHours: {
          start: '21:00',
          end: '07:00'
        },
        priority: ['emergency', 'high', 'medium'],
        reminderMinutes: [30, 60] // Longer reminders for children
      },
      delegationRules: [
        {
          condition: 'requires parent approval',
          delegateTo: 'mom',
          priority: 1
        },
        {
          condition: 'beyond age capability',
          delegateTo: 'mom',
          priority: 2
        }
      ]
    };

    // Initialize gamification profile
    this.gamificationProfile = {
      level: 5,
      points: 450,
      streakDays: 12,
      badges: [
        {
          id: 'homework_hero',
          name: 'Homework Hero',
          description: 'Completed homework 10 days in a row',
          icon: '📚',
          earnedAt: new Date(Date.now() - 5 * 24 * 60 * 60 * 1000)
        },
        {
          id: 'creative_genius',
          name: 'Creative Genius',
          description: 'Completed 5 art projects',
          icon: '🎨',
          earnedAt: new Date(Date.now() - 10 * 24 * 60 * 60 * 1000)
        },
        {
          id: 'helpful_sister',
          name: 'Helpful Sister',
          description: 'Helped Alex with tasks 5 times',
          icon: '👭',
          earnedAt: new Date(Date.now() - 3 * 24 * 60 * 60 * 1000)
        }
      ],
      rewards: [
        {
          id: 'extra_screen_time',
          name: 'Extra Screen Time',
          description: '30 minutes extra screen time',
          pointsCost: 50,
          available: true
        },
        {
          id: 'friend_sleepover',
          name: 'Friend Sleepover',
          description: 'Host a friend for sleepover',
          pointsCost: 200,
          available: true
        },
        {
          id: 'art_supplies',
          name: 'New Art Supplies',
          description: 'Choose new art supplies',
          pointsCost: 150,
          available: true
        }
      ],
      challenges: [
        {
          id: 'week_homework_streak',
          name: 'Homework Week Streak',
          description: 'Complete homework 7 days in a row',
          targetValue: 7,
          currentValue: 3,
          reward: 100,
          expiresAt: new Date(Date.now() + 7 * 24 * 60 * 60 * 1000),
          completed: false
        },
        {
          id: 'help_alex_challenge',
          name: 'Helpful Big Sister',
          description: 'Help Alex with 5 different tasks',
          targetValue: 5,
          currentValue: 2,
          reward: 75,
          expiresAt: new Date(Date.now() + 14 * 24 * 60 * 60 * 1000),
          completed: false
        }
      ]
    };

    console.log(`[EmmaAgent] Emma initialized with ${this.skills.length} skills and level ${this.gamificationProfile.level}`);
  }

  /**
   * Emma's decision-making logic for task assignments
   */
  protected async makeDecision(context: DecisionContext): Promise<NotificationResponse> {
    const { task } = context;
    
    // Check if task is age-appropriate first
    if (!this.isAgeAppropriate(task)) {
      return {
        action: 'decline',
        reasoning: 'This task is not appropriate for my age level'
      };
    }

    // Academic tasks - high acceptance
    if (this.isAcademicTask(task)) {
      if (this.hasTimeForHomework()) {
        return {
          action: 'accept',
          reasoning: 'Academic tasks help me learn and earn points! 📚'
        };
      } else {
        return {
          action: 'decline',
          reasoning: 'I have too much homework right now, maybe later?',
          alternativeTime: this.suggestAlternativeTime()
        };
      }
    }

    // Creative tasks - high interest
    if (this.isCreativeTask(task)) {
      return {
        action: 'accept',
        reasoning: 'I love creative projects! This sounds fun! 🎨'
      };
    }

    // Helping sibling tasks - good for points and badges
    if (this.isHelpingSiblingTask(task)) {
      return {
        action: 'accept',
        reasoning: 'Helping Alex earns me points and makes me a good big sister!'
      };
    }

    // Chores - check point value and current mood
    if (this.isChoreTask(task)) {
      if (this.gamificationProfile.points < 100) { // Low points, need to earn more
        return {
          action: 'accept',
          reasoning: 'I need more points for rewards, so I\'ll do this chore!'
        };
      } else {
        return {
          action: 'accept', // Generally accepts chores but may negotiate
          reasoning: 'Okay, I can do this chore. Can I get extra points if I do it really well?'
        };
      }
    }

    // Tasks requiring parent approval
    if (this.requiresParentApproval(task)) {
      return {
        action: 'need_help',
        reasoning: 'I need Mom or Dad to help me with this one'
      };
    }

    // Default - willing to try if not too difficult
    return {
      action: 'accept',
      reasoning: 'I can try to do this! If it\'s too hard, I\'ll ask for help.'
    };
  }

  /**
   * Enhanced auto-response for Emma with gamification
   */
  protected async generateAutoResponse(notification: TaskNotification): Promise<NotificationResponse> {
    // School hours - automatic decline unless urgent
    if (this.isDuringSchoolHours()) {
      return {
        action: 'decline',
        reasoning: 'I\'m at school right now! Can we do this later?',
        alternativeTime: this.suggestAfterSchoolTime()
      };
    }

    // Study time - only accept if academic
    if (this.isStudyTime() && !this.isAcademicTaskNotification(notification)) {
      return {
        action: 'decline',
        reasoning: 'I\'m doing homework right now. Can this wait?',
        alternativeTime: this.suggestAfterHomeworkTime()
      };
    }

    return await super.generateAutoResponse(notification);
  }

  /**
   * Handle task completion with gamification updates
   */
  public completeTask(taskId: string, quality?: 'excellent' | 'good' | 'okay'): void {
    super.completeTask(taskId);
    
    // Award points based on task and quality
    const pointsEarned = this.calculatePointsForTask(taskId, quality);
    this.awardPoints(pointsEarned);
    
    // Update challenges
    this.updateChallenges(taskId);
    
    // Check for new badges
    this.checkForNewBadges();
    
    this.emit('pointsEarned', { 
      taskId, 
      points: pointsEarned, 
      totalPoints: this.gamificationProfile.points 
    });
  }

  /**
   * Check if task is age-appropriate for 12-year-old
   */
  private isAgeAppropriate(task: Task): boolean {
    const inappropriateTypes = ['transport', 'pickup', 'dropoff']; // Can't drive
    const inappropriateKeywords = ['drive', 'car', 'adult supervision required'];
    
    if (inappropriateTypes.includes(task.type)) return false;
    
    return !inappropriateKeywords.some(keyword =>
      task.description.toLowerCase().includes(keyword)
    );
  }

  /**
   * Check if task is academic
   */
  private isAcademicTask(task: Task): boolean {
    const academicKeywords = ['homework', 'study', 'reading', 'math', 'science', 'project', 'assignment'];
    return academicKeywords.some(keyword =>
      task.title.toLowerCase().includes(keyword) ||
      task.description.toLowerCase().includes(keyword)
    );
  }

  /**
   * Check if task is creative
   */
  private isCreativeTask(task: Task): boolean {
    const creativeKeywords = ['art', 'draw', 'paint', 'craft', 'create', 'design', 'music', 'creative'];
    return creativeKeywords.some(keyword =>
      task.title.toLowerCase().includes(keyword) ||
      task.description.toLowerCase().includes(keyword)
    );
  }

  /**
   * Check if task involves helping sibling
   */
  private isHelpingSiblingTask(task: Task): boolean {
    return task.title.toLowerCase().includes('alex') ||
           task.description.toLowerCase().includes('help alex') ||
           task.description.toLowerCase().includes('help your brother');
  }

  /**
   * Check if task is a chore
   */
  private isChoreTask(task: Task): boolean {
    const choreKeywords = ['clean', 'organize', 'tidy', 'chore', 'room', 'dishes', 'laundry'];
    return task.type === 'chore' || choreKeywords.some(keyword =>
      task.title.toLowerCase().includes(keyword) ||
      task.description.toLowerCase().includes(keyword)
    );
  }

  /**
   * Check if task requires parent approval
   */
  private requiresParentApproval(task: Task): boolean {
    const requiresApproval = ['money', 'outside', 'friends', 'permission', 'cook', 'kitchen'];
    return requiresApproval.some(keyword =>
      task.title.toLowerCase().includes(keyword) ||
      task.description.toLowerCase().includes(keyword)
    );
  }

  /**
   * Check if currently during school hours
   */
  private isDuringSchoolHours(): boolean {
    const now = new Date();
    const dayOfWeek = now.getDay();
    const hour = now.getHours();
    
    // Monday-Friday, 8 AM - 3 PM
    return dayOfWeek >= 1 && dayOfWeek <= 5 && hour >= 8 && hour <= 15;
  }

  /**
   * Check if currently study time
   */
  private isStudyTime(): boolean {
    const now = new Date();
    const hour = now.getHours();
    
    // After school study time: 4-6 PM on weekdays
    return now.getDay() >= 1 && now.getDay() <= 5 && hour >= 16 && hour <= 18;
  }

  /**
   * Check if notification is about academic task
   */
  private isAcademicTaskNotification(notification: TaskNotification): boolean {
    const content = `${notification.title} ${notification.message}`.toLowerCase();
    const academicKeywords = ['homework', 'study', 'reading', 'assignment'];
    
    return academicKeywords.some(keyword => content.includes(keyword));
  }

  /**
   * Check if has time for homework
   */
  private hasTimeForHomework(): boolean {
    return this.currentTasks.filter(t => this.isAcademicTask(t)).length < 3;
  }

  /**
   * Suggest alternative time for task
   */
  private suggestAlternativeTime(): Date {
    const now = new Date();
    return new Date(now.getTime() + 2 * 60 * 60 * 1000); // 2 hours later
  }

  /**
   * Suggest after school time
   */
  private suggestAfterSchoolTime(): Date {
    const now = new Date();
    const afterSchool = new Date(now);
    afterSchool.setHours(15, 30, 0, 0); // 3:30 PM
    
    if (now.getHours() >= 15) {
      afterSchool.setDate(afterSchool.getDate() + 1); // Tomorrow after school
    }
    
    return afterSchool;
  }

  /**
   * Suggest after homework time
   */
  private suggestAfterHomeworkTime(): Date {
    const now = new Date();
    const afterHomework = new Date(now);
    afterHomework.setHours(18, 0, 0, 0); // 6 PM
    
    if (now.getHours() >= 18) {
      afterHomework.setDate(afterHomework.getDate() + 1); // Tomorrow
    }
    
    return afterHomework;
  }

  /**
   * Calculate points for completed task
   */
  private calculatePointsForTask(taskId: string, quality?: 'excellent' | 'good' | 'okay'): number {
    let basePoints = 10; // Default points
    
    const task = this.currentTasks.find(t => t.id === taskId);
    if (task) {
      if (this.isAcademicTask(task)) basePoints = 20;
      else if (this.isCreativeTask(task)) basePoints = 15;
      else if (this.isHelpingSiblingTask(task)) basePoints = 25;
      else if (this.isChoreTask(task)) basePoints = 10;
    }
    
    // Quality multiplier
    const qualityMultiplier = quality === 'excellent' ? 1.5 : quality === 'good' ? 1.2 : 1.0;
    
    return Math.round(basePoints * qualityMultiplier);
  }

  /**
   * Award points and check for level up
   */
  private awardPoints(points: number): void {
    this.gamificationProfile.points += points;
    
    // Check for level up (every 200 points)
    const newLevel = Math.floor(this.gamificationProfile.points / 200) + 1;
    if (newLevel > this.gamificationProfile.level) {
      this.gamificationProfile.level = newLevel;
      this.emit('levelUp', { 
        newLevel, 
        points: this.gamificationProfile.points,
        agent: this 
      });
    }
  }

  /**
   * Update challenge progress
   */
  private updateChallenges(taskId: string): void {
    const task = this.currentTasks.find(t => t.id === taskId);
    if (!task) return;

    this.gamificationProfile.challenges.forEach(challenge => {
      if (!challenge.completed) {
        if (challenge.id === 'week_homework_streak' && this.isAcademicTask(task)) {
          challenge.currentValue++;
        } else if (challenge.id === 'help_alex_challenge' && this.isHelpingSiblingTask(task)) {
          challenge.currentValue++;
        }
        
        if (challenge.currentValue >= challenge.targetValue) {
          challenge.completed = true;
          this.awardPoints(challenge.reward);
          this.emit('challengeCompleted', { challenge, agent: this });
        }
      }
    });
  }

  /**
   * Check for new badges
   */
  private checkForNewBadges(): void {
    // This would implement badge logic based on performance
    // For now, just a placeholder
  }

  /**
   * Get Emma's gamification status
   */
  public getGamificationStatus(): GamificationProfile {
    return { ...this.gamificationProfile };
  }

  /**
   * Get available rewards
   */
  public getAvailableRewards(): Reward[] {
    return this.gamificationProfile.rewards.filter(r => 
      r.available && r.pointsCost <= this.gamificationProfile.points
    );
  }

  /**
   * Redeem a reward
   */
  public redeemReward(rewardId: string): boolean {
    const reward = this.gamificationProfile.rewards.find(r => r.id === rewardId);
    if (!reward || !reward.available || reward.pointsCost > this.gamificationProfile.points) {
      return false;
    }
    
    this.gamificationProfile.points -= reward.pointsCost;
    reward.claimedAt = new Date();
    reward.available = false;
    
    this.emit('rewardRedeemed', { reward, agent: this });
    return true;
  }

  /**
   * Get Emma's current mood/status message
   */
  public getCurrentMood(): string {
    const points = this.gamificationProfile.points;
    const workload = this.workload;
    
    if (workload >= 8) {
      return "I'm pretty busy with homework and tasks right now! 📚😅";
    } else if (points >= 300) {
      return "I'm doing great! I have lots of points to spend! ✨😊";
    } else if (points < 50) {
      return "I need to earn more points for rewards! Time to get to work! 💪";
    } else {
      return "I'm ready to help with tasks and earn some points! 😊";
    }
  }

  /**
   * Handle app notifications with child-friendly interface
   */
  public formatChildNotification(notification: TaskNotification): object {
    return {
      id: notification.id,
      title: `New Task! 🌟`,
      message: notification.message,
      actions: [
        { 
          id: 'accept', 
          label: 'Yes, I can do it!', 
          emoji: '✅',
          color: 'green'
        },
        { 
          id: 'need_help', 
          label: 'I need help', 
          emoji: '🤝',
          color: 'blue'
        },
        { 
          id: 'decline', 
          label: 'Maybe later?', 
          emoji: '⏰',
          color: 'orange',
          requiresReason: true
        }
      ],
      pointsReward: this.calculatePointsForTask(notification.taskId || ''),
      currentPoints: this.gamificationProfile.points,
      level: this.gamificationProfile.level,
      mood: this.getCurrentMood()
    };
  }
}