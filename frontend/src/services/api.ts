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

export default api;