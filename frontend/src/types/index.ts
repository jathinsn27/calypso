// Core types matching new_ui structure but enhanced for backend integration

export interface FamilyMember {
  id: string;
  name: string;
  avatarUrl: string;
  color: 'violet' | 'sky' | 'green' | 'amber';
  role?: 'parent' | 'child';
  age?: number;
  emoji?: string;
}

export interface CalendarEvent {
  id: string;
  title: string;
  start: Date;
  end: Date;
  ownerId: string;
  participants?: Pick<FamilyMember, 'id' | 'name' | 'avatarUrl'>[];
  description?: string;
  location?: string;
  htmlLink?: string;
  meetLink?: string;
}

export interface CalendarData {
  owner: string;
  events: {
    title: string;
    start: string;
    end: string;
  }[];
}

export interface AgentResponse {
  assignedPerson: string | null;
  taskTitle: string | null;
  startTime: string | null;
  endTime: string | null;
  reasoning: string;
}

export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  result?: AgentResponse;
  timestamp?: Date;
  agentType?: 'decision' | 'notification' | 'coordination' | 'task_assignment';
}

// New types for backend integration
export interface ChecklistItem {
  item: string;
  description: string;
}

export interface ChecklistResponse {
  status: string;
  message: string;
  checklist?: ChecklistItem[];
  count?: number;
}

export interface ChecklistRequest {
  title: string;
  description?: string;
  min_items?: number;
  max_items?: number;
}

export interface ApiError {
  status: string;
  message: string;
  detail?: string;
}

export interface GoogleCalendarEvent {
  id: string;
  summary: string;
  description?: string;
  start: {
    dateTime?: string;
    date?: string;
    timeZone?: string;
  };
  end: {
    dateTime?: string;
    date?: string;
    timeZone?: string;
  };
  attendees?: Array<{
    email: string;
    displayName?: string;
  }>;
  location?: string;
  htmlLink?: string;
  hangoutLink?: string;
}

export interface CalendarEventRequest {
  title: string;
  description?: string;
  start_time: string;
  end_time: string;
  attendees?: string[];
  location?: string;
  conference_solution?: boolean;
}

// Theme types
export type ThemeColor = 'violet' | 'sky' | 'green' | 'amber';

export interface ThemeConfig {
  bg: string;
  text: string;
  border: string;
  main: string;
}

// View mode types
export type ViewMode = 'week' | 'day';
export type AnimationDirection = 'left' | 'right';