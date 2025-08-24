/**
 * Type definitions for the Multi-Agent Family Coordination System
 */

export type AgentType = 'parent' | 'child';
export type AgentRole = 'mom' | 'dad' | 'child1' | 'child2';
export type TaskPriority = 'emergency' | 'high' | 'medium' | 'low';
export type NotificationAction = 'accept' | 'delegate' | 'ai_decide' | 'decline' | 'need_help' | 'acknowledge';
export type TaskStatus = 'pending' | 'assigned' | 'in_progress' | 'completed' | 'cancelled';

// Base Agent Interface
export interface Agent {
  id: string;
  name: string;
  type: AgentType;
  role: AgentRole;
  avatar: string;
  age?: number;
  preferences: AgentPreferences;
  schedule: ScheduleEntry[];
  workload: number; // 0-10 scale
  isAvailable: boolean;
  lastActive: Date;
  skills: string[];
  voiceEnabled: boolean;
  getState?: () => AgentState;
}

// Agent Preferences
export interface AgentPreferences {
  preferredMorningTasks: string[];
  preferredEveningTasks: string[];
  workingHours: TimeRange;
  notificationSettings: NotificationSettings;
  voiceSettings?: VoiceSettings;
  delegationRules: DelegationRule[];
}

// Schedule Entry
export interface ScheduleEntry {
  id: string;
  title: string;
  start: Date;
  end: Date;
  type: 'work' | 'personal' | 'family' | 'unavailable';
  priority: TaskPriority;
  location?: string;
}

// Time Range
export interface TimeRange {
  start: string; // HH:MM format
  end: string;   // HH:MM format
}

// Notification Settings
export interface NotificationSettings {
  enabled: boolean;
  channels: ('app' | 'voice' | 'email' | 'sms')[];
  quietHours: TimeRange;
  priority: TaskPriority[]; // which priorities to receive
  reminderMinutes: number[];
}

// Voice Settings
export interface VoiceSettings {
  enabled: boolean;
  language: string;
  voiceId: string;
  wakeWord: string;
}

// Delegation Rules
export interface DelegationRule {
  condition: string; // natural language condition
  delegateTo: string; // agent id or 'ai'
  priority: number;
}

// Task Definition
export interface Task {
  id: string;
  title: string;
  description: string;
  type: TaskType;
  priority: TaskPriority;
  status: TaskStatus;
  assignedTo?: string; // agent id
  requestedBy: string; // agent id or 'system'
  createdAt: Date;
  dueDate?: Date;
  estimatedDuration: number; // minutes
  location?: string;
  requirements: TaskRequirement[];
  dependencies: string[]; // task ids
  notifications: TaskNotification[];
  metadata: Record<string, any>;
}

// Task Types
export type TaskType = 
  | 'pickup' | 'dropoff' | 'transport'
  | 'chore' | 'cleaning' | 'maintenance'
  | 'homework' | 'study' | 'tutoring'
  | 'appointment' | 'meeting' | 'call'
  | 'shopping' | 'errands'
  | 'entertainment' | 'activity'
  | 'emergency' | 'urgent' | 'task'
  | 'preparation' | 'childcare' | 'coordination';

// Task Requirements
export interface TaskRequirement {
  type: 'skill' | 'location' | 'time' | 'approval' | 'age';
  value: string;
  required: boolean;
}

// Task Notification
export interface TaskNotification {
  id: string;
  taskId: string;
  recipientId: string;
  type: NotificationType;
  title: string;
  message: string;
  actions: NotificationAction[];
  priority: TaskPriority;
  sentAt: Date;
  readAt?: Date;
  respondedAt?: Date;
  response?: NotificationResponse;
  expiresAt?: Date;
}

// Notification Types
export type NotificationType = 
  | 'task_assignment' | 'task_reminder' | 'task_update'
  | 'approval_request' | 'delegation_request'
  | 'schedule_conflict' | 'emergency_alert'
  | 'completion_confirmation' | 'gamification_reward'
  | 'urgent';

// Notification Response
export interface NotificationResponse {
  action: NotificationAction;
  message?: string;
  delegateTo?: string;
  alternativeTime?: Date;
  reasoning?: string;
}

// Decision Context for Orchestrator
export interface DecisionContext {
  task: Task;
  availableAgents: Agent[];
  currentSchedules: ScheduleEntry[][];
  familyRules: FamilyRule[];
  historicalPatterns: HistoricalPattern[];
  emergencyContacts: EmergencyContact[];
  currentDateTime: Date;
  weatherCondition?: string;
  trafficCondition?: string;
}

// Family Rules
export interface FamilyRule {
  id: string;
  name: string;
  condition: string;
  action: string;
  priority: number;
  active: boolean;
  exceptions: string[];
}

// Historical Patterns
export interface HistoricalPattern {
  taskType: TaskType;
  preferredAgent: string;
  successRate: number;
  avgCompletionTime: number;
  timeOfDay: string[];
  dayOfWeek: string[];
}

// Emergency Contact
export interface EmergencyContact {
  name: string;
  relationship: string;
  phone: string;
  email?: string;
  available: TimeRange[];
}

// Decision Result from Orchestrator
export interface DecisionResult {
  decision: 'assign' | 'delegate' | 'reschedule' | 'split' | 'reject';
  primaryAssignee?: string;
  backupAssignee?: string;
  reasoning: string;
  confidence: number; // 0-1
  scheduledTime?: Date;
  estimatedCompletion?: Date;
  notifications: TaskNotification[];
  calendarUpdates: CalendarUpdate[];
  followUpTasks: Task[];
  alternativeOptions?: AlternativeOption[];
}

// Calendar Update
export interface CalendarUpdate {
  eventId?: string;
  action: 'create' | 'update' | 'delete';
  agentId: string;
  eventData: Partial<ScheduleEntry>;
}

// Calendar Event (for compatibility with existing Calypso types)
export interface CalendarEvent {
  id: string;
  title: string;
  start: Date;
  end: Date;
  ownerId: string;
  participants?: any[];
  description?: string;
  location?: string;
}

// Alternative Options
export interface AlternativeOption {
  description: string;
  assignee: string;
  scheduledTime: Date;
  confidence: number;
  pros: string[];
  cons: string[];
}

// Agent State
export interface AgentState {
  agent: Agent;
  currentTasks: Task[];
  notifications: TaskNotification[];
  workloadScore: number;
  lastDecisionTime: Date;
  performanceMetrics: PerformanceMetrics;
}

// Performance Metrics
export interface PerformanceMetrics {
  tasksCompleted: number;
  avgCompletionTime: number;
  onTimeRate: number;
  approvalRate: number;
  delegationRate: number;
  aiDecideRate: number;
  satisfactionScore: number;
}

// Gamification Elements (for child agents)
export interface GamificationProfile {
  level: number;
  points: number;
  streakDays: number;
  badges: Badge[];
  rewards: Reward[];
  challenges: Challenge[];
}

export interface Badge {
  id: string;
  name: string;
  description: string;
  icon: string;
  earnedAt: Date;
}

export interface Reward {
  id: string;
  name: string;
  description: string;
  pointsCost: number;
  available: boolean;
  claimedAt?: Date;
}

export interface Challenge {
  id: string;
  name: string;
  description: string;
  targetValue: number;
  currentValue: number;
  reward: number; // points
  expiresAt: Date;
  completed: boolean;
}

// Voice Command Interface
export interface VoiceCommand {
  command: string;
  intent: string;
  parameters: Record<string, any>;
  confidence: number;
  agentId: string;
  timestamp: Date;
}

// Family Analytics
export interface FamilyAnalytics {
  totalTasks: number;
  completedTasks: number;
  avgResponseTime: number;
  workloadDistribution: Record<string, number>;
  conflictResolution: ConflictResolution[];
  efficiencyScore: number;
  satisfactionScore: number;
  timeframe: {
    start: Date;
    end: Date;
  };
}

export interface ConflictResolution {
  conflictType: string;
  resolutionMethod: string;
  participantIds: string[];
  resolutionTime: number; // minutes
  satisfaction: number; // 1-5
  timestamp: Date;
}