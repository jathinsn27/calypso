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

// Family Management API
export const setupFamily = async (familyData: {
  family_name: string;
  parents: Array<{
    name: string;
    work_schedule: string;
    pickup_preference: string;
    work_location: string;
  }>;
  children: Array<{
    name: string;
    age: number;
    school?: string;
    grade?: string;
  }>;
}) => {
  const response = await api.post('/family/setup', familyData);
  return response.data;
};

// Family Calendar API
export const getFamilyEvents = async (familyId: string, startDate?: Date, endDate?: Date) => {
  const params: any = {};
  if (startDate) params.date_range_start = startDate.toISOString();
  if (endDate) params.date_range_end = endDate.toISOString();
  
  const response = await api.get(`/calendar/family/${familyId}/events`, { params });
  return response.data;
};

export const getFamilyTodayEvents = async (familyId: string) => {
  const response = await api.get(`/calendar/events/today?family_id=${familyId}`);
  return response.data;
};

// Coordination API
export const createCoordinationRequest = async (request: {
  family_id: string;
  coordination_type: string;
  priority: string;
  description: string;
  location: string;
  preferred_time: string;
  pickup_details: {
    child_name: string;
    activity_name: string;
    pickup_time: string;
    pickup_day: string;
    location: string;
  };
}) => {
  const response = await api.post('/coordination/requests', request);
  return response.data;
};

export const getCoordinationRequests = async (familyId?: string) => {
  const params = familyId ? { family_id: familyId } : {};
  const response = await api.get('/coordination/requests', { params });
  return response.data;
};

export const suggestCoordination = async (requestId: string, familyId: string) => {
  const response = await api.post('/ai/coordination/suggest', {
    request_id: requestId,
    family_id: familyId
  });
  return response.data;
};

// Enhanced AI with family context
export const assignTaskWithFamily = async (
  prompt: string,
  familyId: string,
  calendars: any[] = [],
  currentDate: Date = new Date()
) => {
  const response = await api.post('/ai/task-assignment', {
    prompt,
    current_date: currentDate.toISOString(),
    family_calendars: calendars,
    family_id: familyId,
    context: { enhanced_family_mode: true }
  });
  return response.data;
};

export default api;