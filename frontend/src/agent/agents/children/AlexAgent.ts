/**
 * AlexAgent (8) - Chore Assistant & Play Schedule Manager
 * Specializes in simple tasks, play activities, and learning through games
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

export class AlexAgent extends BaseAgent {
  private gamificationProfile: GamificationProfile = {
    level: 3,
    points: 180,
    streakDays: 5,
    badges: [],
    rewards: [],
    challenges: []
  };
  
  protected initializeAgent(): void {
    // Alex's specific preferences and skills (age 8)
    this.skills = [
      'simple_chores',
      'toy_organization',
      'pet_care',
      'play_coordination',
      'basic_helping',
      'enthusiasm',
      'learning_through_play'
    ];

    this.voiceEnabled = false; // 8-year-old prefers visual/app notifications

    // Set default preferences for Alex
    this.preferences = {
      preferredMorningTasks: [
        'feed_pet',
        'simple_breakfast_help',
        'toy_pickup'
      ],
      preferredEveningTasks: [
        'toy_organization',
        'simple_room_cleanup',
        'help_set_table'
      ],
      workingHours: {
        start: '08:00',
        end: '19:00'
      },
      notificationSettings: {
        enabled: true,
        channels: ['app'], // Only app notifications for child
        quietHours: {
          start: '20:00',
          end: '07:00'
        },
        priority: ['emergency', 'high'], // Limited to important notifications
        reminderMinutes: [15, 30, 60] // Frequent reminders for 8-year-old
      },
      delegationRules: [
        {
          condition: 'too difficult for age 8',
          delegateTo: 'mom',
          priority: 1
        },
        {
          condition: 'requires adult supervision',
          delegateTo: 'mom',
          priority: 2
        },
        {
          condition: 'needs help from big sister',
          delegateTo: 'emma',
          priority: 3
        }
      ]
    };

    // Initialize gamification profile for 8-year-old
    this.gamificationProfile = {
      level: 3,
      points: 180,
      streakDays: 5,
      badges: [
        {
          id: 'toy_master',
          name: 'Toy Master',
          description: 'Cleaned up toys 5 days in a row!',
          icon: '🧸',
          earnedAt: new Date(Date.now() - 2 * 24 * 60 * 60 * 1000)
        },
        {
          id: 'pet_helper',
          name: 'Pet Helper',
          description: 'Fed the pet every day for a week!',
          icon: '🐕',
          earnedAt: new Date(Date.now() - 7 * 24 * 60 * 60 * 1000)
        },
        {
          id: 'helpful_buddy',
          name: 'Helpful Buddy',
          description: 'Helped Mom and Dad 10 times!',
          icon: '⭐',
          earnedAt: new Date(Date.now() - 5 * 24 * 60 * 60 * 1000)
        }
      ],
      rewards: [
        {
          id: 'extra_playtime',
          name: 'Extra Playtime',
          description: '30 minutes extra play before bed!',
          pointsCost: 30,
          available: true
        },
        {
          id: 'special_treat',
          name: 'Special Treat',
          description: 'Choose a special snack!',
          pointsCost: 25,
          available: true
        },
        {
          id: 'friend_playdate',
          name: 'Friend Playdate',
          description: 'Have a friend over to play!',
          pointsCost: 100,
          available: true
        },
        {
          id: 'new_toy',
          name: 'Small New Toy',
          description: 'Pick a small toy from the store!',
          pointsCost: 150,
          available: true
        }
      ],
      challenges: [
        {
          id: 'cleanup_champion',
          name: 'Cleanup Champion',
          description: 'Put away toys 5 times this week!',
          targetValue: 5,
          currentValue: 2,
          reward: 50,
          expiresAt: new Date(Date.now() + 7 * 24 * 60 * 60 * 1000),
          completed: false
        },
        {
          id: 'helper_hero',
          name: 'Helper Hero',
          description: 'Help family members 3 times!',
          targetValue: 3,
          currentValue: 1,
          reward: 40,
          expiresAt: new Date(Date.now() + 10 * 24 * 60 * 60 * 1000),
          completed: false
        }
      ]
    };

    console.log(`[AlexAgent] Alex initialized with ${this.skills.length} skills and level ${this.gamificationProfile.level}`);
  }

  /**
   * Alex's decision-making logic for task assignments (simplified for 8-year-old)
   */
  protected async makeDecision(context: DecisionContext): Promise<NotificationResponse> {
    const { task } = context;
    
    // Check if task is age-appropriate first
    if (!this.isAgeAppropriate(task)) {
      return {
        action: 'need_help',
        reasoning: 'This is too hard for me. Can someone help? 🤔'
      };
    }

    // Simple chores - usually accepts with enthusiasm
    if (this.isSimpleChore(task)) {
      if (this.isPlayTime()) {
        return {
          action: 'decline',
          reasoning: 'Can I play a little more first? Please? 🥺',
          alternativeTime: this.suggestAfterPlayTime()
        };
      } else {
        return {
          action: 'accept',
          reasoning: 'Okay! I can do that! Will I get points? ⭐'
        };
      }
    }

    // Fun tasks - high acceptance
    if (this.isFunTask(task)) {
      return {
        action: 'accept',
        reasoning: 'That sounds fun! I want to do it! 😊'
      };
    }

    // Tasks involving pets - loves these
    if (this.isPetTask(task)) {
      return {
        action: 'accept',
        reasoning: 'I love helping with our pet! 🐕❤️'
      };
    }

    // Tasks that need help
    if (this.needsHelp(task)) {
      return {
        action: 'need_help',
        reasoning: 'I want to help but I think I need someone to help me too!'
      };
    }

    // Default - asks for help or clarification
    return {
      action: 'need_help',
      reasoning: 'I\'m not sure how to do this. Can someone show me? 🤷‍♂️'
    };
  }

  /**
   * Enhanced auto-response for Alex with child-appropriate logic
   */
  protected async generateAutoResponse(notification: TaskNotification): Promise<NotificationResponse> {
    // School hours - automatic decline
    if (this.isDuringSchoolHours()) {
      return {
        action: 'decline',
        reasoning: 'I\'m at school! Can we do this when I get home? 🏫',
        alternativeTime: this.suggestAfterSchoolTime()
      };
    }

    // Nap time or rest time - decline non-urgent
    if (this.isRestTime() && notification.priority !== 'emergency') {
      return {
        action: 'decline',
        reasoning: 'I\'m resting right now. Maybe later? 😴',
        alternativeTime: this.suggestAfterRestTime()
      };
    }

    // Bedtime approaching - only accept quick tasks
    if (this.isNearBedtime() && !this.isQuickTask(notification)) {
      return {
        action: 'decline',
        reasoning: 'It\'s almost bedtime! Can we do this tomorrow? 🌙',
        alternativeTime: this.suggestTomorrowMorning()
      };
    }

    return await super.generateAutoResponse(notification);
  }

  /**
   * Handle task completion with age-appropriate gamification
   */
  public completeTask(taskId: string, feedback?: string): void {
    const hadFun = feedback === 'fun' || feedback === 'excellent';
    const neededHelp = feedback === 'help' || feedback === 'difficult';
    super.completeTask(taskId);
    
    // Award points with fun bonus
    const pointsEarned = this.calculatePointsForTask(taskId, hadFun, neededHelp);
    this.awardPoints(pointsEarned);
    
    // Update challenges
    this.updateChallenges(taskId);
    
    // Check for new badges
    this.checkForNewBadges();
    
    // Celebration message for 8-year-old
    const celebration = hadFun ? '🎉 Great job! That looked fun!' : '⭐ Awesome work!';
    
    this.emit('taskCompleted', { 
      taskId, 
      points: pointsEarned, 
      totalPoints: this.gamificationProfile.points,
      celebration,
      agent: this 
    });
  }

  /**
   * Check if task is appropriate for 8-year-old
   */
  private isAgeAppropriate(task: Task): boolean {
    const tooHardTypes = ['transport', 'pickup', 'dropoff', 'appointment', 'financial'];
    const tooHardKeywords = [
      'drive', 'money', 'cook', 'kitchen knives', 'dangerous', 
      'heavy lifting', 'adult only', 'complex', 'important meeting'
    ];
    
    if (tooHardTypes.includes(task.type)) return false;
    
    return !tooHardKeywords.some(keyword =>
      task.description.toLowerCase().includes(keyword) ||
      task.title.toLowerCase().includes(keyword)
    );
  }

  /**
   * Check if task is a simple chore
   */
  private isSimpleChore(task: Task): boolean {
    const simpleChoreKeywords = [
      'put away', 'pickup', 'toys', 'clean room', 'make bed', 
      'sort', 'organize', 'simple', 'easy'
    ];
    
    return task.type === 'chore' || simpleChoreKeywords.some(keyword =>
      task.title.toLowerCase().includes(keyword) ||
      task.description.toLowerCase().includes(keyword)
    );
  }

  /**
   * Check if task sounds fun
   */
  private isFunTask(task: Task): boolean {
    const funKeywords = [
      'play', 'game', 'fun', 'creative', 'art', 'build', 
      'explore', 'adventure', 'music', 'dance', 'story'
    ];
    
    return funKeywords.some(keyword =>
      task.title.toLowerCase().includes(keyword) ||
      task.description.toLowerCase().includes(keyword)
    );
  }

  /**
   * Check if task involves pets
   */
  private isPetTask(task: Task): boolean {
    const petKeywords = ['pet', 'dog', 'cat', 'feed', 'walk', 'animal'];
    
    return petKeywords.some(keyword =>
      task.title.toLowerCase().includes(keyword) ||
      task.description.toLowerCase().includes(keyword)
    );
  }

  /**
   * Check if task needs help
   */
  private needsHelp(task: Task): boolean {
    const helpKeywords = ['help needed', 'supervision', 'assistance', 'difficult', 'hard'];
    const estimatedTime = task.estimatedDuration || 0;
    
    // Tasks longer than 30 minutes might need help
    return estimatedTime > 30 || helpKeywords.some(keyword =>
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
   * Check if currently play time
   */
  private isPlayTime(): boolean {
    const now = new Date();
    const hour = now.getHours();
    const dayOfWeek = now.getDay();
    
    // After school play time: 3:30-5 PM on weekdays, 10 AM-12 PM and 2-4 PM on weekends
    if (dayOfWeek >= 1 && dayOfWeek <= 5) {
      return hour >= 15.5 && hour <= 17; // 3:30-5 PM
    } else {
      return (hour >= 10 && hour <= 12) || (hour >= 14 && hour <= 16);
    }
  }

  /**
   * Check if currently rest time
   */
  private isRestTime(): boolean {
    const now = new Date();
    const hour = now.getHours();
    
    // Quiet time: 1-2 PM
    return hour >= 13 && hour <= 14;
  }

  /**
   * Check if near bedtime
   */
  private isNearBedtime(): boolean {
    const now = new Date();
    const hour = now.getHours();
    
    // Bedtime prep starts at 7 PM
    return hour >= 19;
  }

  /**
   * Check if notification is for quick task
   */
  private isQuickTask(notification: TaskNotification): boolean {
    const quickKeywords = ['quick', 'put away', 'pickup', 'simple'];
    const content = `${notification.title} ${notification.message}`.toLowerCase();
    
    return quickKeywords.some(keyword => content.includes(keyword));
  }

  /**
   * Suggest after play time
   */
  private suggestAfterPlayTime(): Date {
    const now = new Date();
    const afterPlay = new Date(now);
    afterPlay.setHours(17, 0, 0, 0); // 5 PM
    
    if (now.getHours() >= 17) {
      afterPlay.setDate(afterPlay.getDate() + 1); // Tomorrow
      afterPlay.setHours(15, 30, 0, 0); // After school tomorrow
    }
    
    return afterPlay;
  }

  /**
   * Suggest after school time
   */
  private suggestAfterSchoolTime(): Date {
    const now = new Date();
    const afterSchool = new Date(now);
    afterSchool.setHours(15, 30, 0, 0); // 3:30 PM
    
    if (now.getHours() >= 15) {
      afterSchool.setDate(afterSchool.getDate() + 1); // Tomorrow
    }
    
    return afterSchool;
  }

  /**
   * Suggest after rest time
   */
  private suggestAfterRestTime(): Date {
    const now = new Date();
    const afterRest = new Date(now);
    afterRest.setHours(14, 30, 0, 0); // 2:30 PM
    
    return afterRest;
  }

  /**
   * Suggest tomorrow morning
   */
  private suggestTomorrowMorning(): Date {
    const tomorrow = new Date();
    tomorrow.setDate(tomorrow.getDate() + 1);
    tomorrow.setHours(8, 0, 0, 0); // 8 AM tomorrow
    
    return tomorrow;
  }

  /**
   * Calculate points for completed task (simplified for 8-year-old)
   */
  private calculatePointsForTask(taskId: string, hadFun?: boolean, neededHelp?: boolean): number {
    let basePoints = 10; // Default points for Alex
    
    const task = this.currentTasks.find(t => t.id === taskId);
    if (task) {
      if (this.isSimpleChore(task)) basePoints = 15;
      else if (this.isFunTask(task)) basePoints = 20;
      else if (this.isPetTask(task)) basePoints = 25;
      else basePoints = 10;
    }
    
    // Fun bonus for 8-year-old
    if (hadFun) basePoints *= 1.3;
    
    // Less points if needed help (but still positive reinforcement)
    if (neededHelp) basePoints *= 0.8;
    
    return Math.round(basePoints);
  }

  /**
   * Award points and check for level up (simpler for 8-year-old)
   */
  private awardPoints(points: number): void {
    this.gamificationProfile.points += points;
    
    // Level up every 100 points for 8-year-old (more frequent rewards)
    const newLevel = Math.floor(this.gamificationProfile.points / 100) + 1;
    if (newLevel > this.gamificationProfile.level) {
      this.gamificationProfile.level = newLevel;
      this.emit('levelUp', { 
        newLevel, 
        points: this.gamificationProfile.points,
        agent: this,
        celebration: '🎉🌟 Level Up! You\'re awesome! 🌟🎉'
      });
    }
  }

  /**
   * Update challenge progress (simplified)
   */
  private updateChallenges(taskId: string): void {
    const task = this.currentTasks.find(t => t.id === taskId);
    if (!task) return;

    this.gamificationProfile.challenges.forEach(challenge => {
      if (!challenge.completed) {
        if (challenge.id === 'cleanup_champion' && this.isSimpleChore(task)) {
          challenge.currentValue++;
        } else if (challenge.id === 'helper_hero') {
          challenge.currentValue++;
        }
        
        if (challenge.currentValue >= challenge.targetValue) {
          challenge.completed = true;
          this.awardPoints(challenge.reward);
          this.emit('challengeCompleted', { 
            challenge, 
            agent: this,
            celebration: '🏆 Challenge Complete! You did it! 🏆'
          });
        }
      }
    });
  }

  /**
   * Check for new badges (simplified)
   */
  private checkForNewBadges(): void {
    // Simple badge logic for 8-year-old
    const completedTasks = this.performanceMetrics.tasksCompleted;
    
    if (completedTasks >= 5 && !this.hasBadge('super_helper')) {
      this.awardBadge({
        id: 'super_helper',
        name: 'Super Helper',
        description: 'Completed 5 tasks! You\'re amazing!',
        icon: '🦸‍♂️',
        earnedAt: new Date()
      });
    }
  }

  /**
   * Check if has specific badge
   */
  private hasBadge(badgeId: string): boolean {
    return this.gamificationProfile.badges.some(b => b.id === badgeId);
  }

  /**
   * Award a new badge
   */
  private awardBadge(badge: Badge): void {
    this.gamificationProfile.badges.push(badge);
    this.emit('badgeEarned', { 
      badge, 
      agent: this,
      celebration: `🎖️ New Badge: ${badge.name}! ${badge.icon}`
    });
  }

  /**
   * Get Alex's current mood (child-friendly)
   */
  public getCurrentMood(): string {
    const points = this.gamificationProfile.points;
    const workload = this.workload;
    
    if (this.isPlayTime()) {
      return "I'm having fun playing! 😊🎮";
    } else if (workload >= 6) {
      return "I have lots of things to do! But I can do it! 💪";
    } else if (points >= 200) {
      return "I have so many points! I'm doing great! ⭐😄";
    } else if (points < 30) {
      return "I want to earn more points for treats! 🍭⭐";
    } else {
      return "I'm ready to help and have fun! 😊🎉";
    }
  }

  /**
   * Get simple rewards for 8-year-old
   */
  public getAvailableRewards(): Reward[] {
    return this.gamificationProfile.rewards.filter(r => 
      r.available && r.pointsCost <= this.gamificationProfile.points
    );
  }

  /**
   * Redeem reward with celebration
   */
  public redeemReward(rewardId: string): boolean {
    const reward = this.gamificationProfile.rewards.find(r => r.id === rewardId);
    if (!reward || !reward.available || reward.pointsCost > this.gamificationProfile.points) {
      return false;
    }
    
    this.gamificationProfile.points -= reward.pointsCost;
    reward.claimedAt = new Date();
    reward.available = false;
    
    this.emit('rewardRedeemed', { 
      reward, 
      agent: this,
      celebration: `🎁 Reward earned: ${reward.name}! Yay! 🎉`
    });
    return true;
  }

  /**
   * Handle app notifications with child-friendly interface (for 8-year-old)
   */
  public formatChildNotification(notification: TaskNotification): object {
    return {
      id: notification.id,
      title: `Hi Alex! 👋`,
      message: this.simplifyMessage(notification.message),
      actions: [
        { 
          id: 'accept', 
          label: 'Yes! I can do it!', 
          emoji: '😊',
          color: 'green',
          size: 'large'
        },
        { 
          id: 'need_help', 
          label: 'I need help', 
          emoji: '🤝',
          color: 'blue',
          size: 'large'
        },
        { 
          id: 'decline', 
          label: 'Maybe later?', 
          emoji: '⏰',
          color: 'orange',
          size: 'large'
        }
      ],
      pointsReward: this.calculatePointsForTask(notification.taskId || ''),
      currentPoints: this.gamificationProfile.points,
      level: this.gamificationProfile.level,
      mood: this.getCurrentMood(),
      funFactor: this.isFunTask({ 
        title: notification.title, 
        description: notification.message 
      } as Task) ? '🎉 This looks fun!' : '⭐ You can earn points!',
      encouragement: this.getEncouragement()
    };
  }

  /**
   * Simplify message for 8-year-old comprehension
   */
  private simplifyMessage(message: string): string {
    // Simplify complex words and make more child-friendly
    return message
      .replace(/coordinate/g, 'help with')
      .replace(/facilitate/g, 'help')
      .replace(/assistance/g, 'help')
      .replace(/complete/g, 'do')
      .replace(/organize/g, 'put away');
  }

  /**
   * Get encouraging message
   */
  private getEncouragement(): string {
    const encouragements = [
      "You're doing great! 🌟",
      "Keep up the good work! 👍",
      "You're such a good helper! 💪",
      "I know you can do it! 😊",
      "You make the family proud! ❤️"
    ];
    
    return encouragements[Math.floor(Math.random() * encouragements.length)];
  }

  /**
   * Get Alex's gamification status
   */
  public getGamificationStatus(): GamificationProfile {
    return { ...this.gamificationProfile };
  }
}