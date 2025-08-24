import axios from 'axios';
import type {
  ChecklistRequest,
  ChecklistResponse,
  GoogleCalendarEvent,
  CalendarEventRequest,
  AgentResponse,
  CalendarData,
  ApiError,
} from '@/types';

// Create axios instance
const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    const apiError: ApiError = {
      status: 'error',
      message: error.response?.data?.message || error.message || 'An unexpected error occurred',
      detail: error.response?.data?.detail,
    };
    throw apiError;
  }
);

// Health check
export const healthCheck = async () => {
  const response = await api.get('/health');
  return response.data;
};

// Checklist API
export const generateChecklist = async (request: ChecklistRequest): Promise<ChecklistResponse> => {
  const response = await api.post('/checklist/generate', request);
  return response.data;
};

// Google Calendar API
export const getTodaysEvents = async (): Promise<{ status: string; events: GoogleCalendarEvent[] }> => {
  const response = await api.get('/calendar/events/today');
  return response.data;
};

export const getThisWeekEvents = async (): Promise<{ status: string; events: GoogleCalendarEvent[] }> => {
  const response = await api.get('/calendar/events/week');
  return response.data;
};

export const getNextWeekEvents = async (): Promise<{ status: string; events: GoogleCalendarEvent[] }> => {
  const response = await api.get('/calendar/events/next-week');
  return response.data;
};

export const createCalendarEvent = async (request: CalendarEventRequest) => {
  const response = await api.post('/calendar/events', request);
  return response.data;
};

// AI Task Assignment API
export const assignTask = async (
  prompt: string,
  calendars: CalendarData[],
  currentDate: Date
): Promise<AgentResponse> => {
  const response = await api.post('/ai/task-assignment', {
    prompt,
    current_date: currentDate.toISOString(),
    family_calendars: calendars,
  });
  return response.data;
};

// Authentication API
export const getAuthStatus = async () => {
  const response = await api.get('/calendar/auth/status');
  return response.data;
};

export const refreshAuth = async () => {
  const response = await api.post('/calendar/auth/refresh');
  return response.data;
};

// Email service interfaces
export interface EmailSummary {
  member: string;
  date: string;
  unread_count: number;
  urgent_items: string[];
  calendar_related: Array<{[key: string]: any}>;
  summary_text: string;
}

export interface EmailNotificationRequest {
  member: string;
  event_title: string;
  event_time: string;
  event_details?: {[key: string]: any};
}

// Email API functions
export const getEmailServiceStatus = async () => {
  const response = await api.get('/email/');
  return response.data;
};

export const sendCalendarNotification = async (request: EmailNotificationRequest) => {
  const response = await api.post('/email/notify/calendar', request);
  return response.data;
};

export const notifyAllFamilyMembers = async (
  event_title: string,
  event_time: string,
  assigned_member: string,
  event_details?: {[key: string]: any}
) => {
  const response = await api.post('/email/notify/all', {
    event_title,
    event_time,
    assigned_member,
    event_details
  });
  return response.data;
};

export const getMemberEmailSummary = async (member: string): Promise<EmailSummary> => {
  const response = await api.get(`/email/summary/${member}`);
  return response.data;
};

export const getAllFamilyEmailSummaries = async () => {
  const response = await api.get('/email/summary/all');
  return response.data;
};

export const getMemberEmails = async (member: string, limit: number = 20) => {
  const response = await api.get(`/email/emails/${member}?limit=${limit}`);
  return response.data;
};

export const testEmailNotification = async () => {
  const response = await api.post('/email/test/notification');
  return response.data;
};

export default api;