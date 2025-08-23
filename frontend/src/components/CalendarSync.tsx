import React, { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { CalendarIcon, CloseIcon } from '@/components/Icons';
import { 
  getTodaysEvents, 
  getThisWeekEvents, 
  getNextWeekEvents, 
  getAuthStatus, 
  refreshAuth,
  createCalendarEvent 
} from '@/services/api';
import type { CalendarEventRequest, GoogleCalendarEvent } from '@/types';

interface CalendarSyncProps {
  isOpen: boolean;
  onClose: () => void;
  onEventsImported: (events: any[]) => void;
}

export const CalendarSync: React.FC<CalendarSyncProps> = ({ isOpen, onClose, onEventsImported }) => {
  const [activeTab, setActiveTab] = useState<'sync' | 'create'>('sync');
  const [newEvent, setNewEvent] = useState<CalendarEventRequest>({
    title: '',
    description: '',
    start_time: '',
    end_time: '',
    attendees: [],
    location: '',
    conference_solution: true,
  });

  const queryClient = useQueryClient();

  // Queries
  const authQuery = useQuery({
    queryKey: ['calendar-auth'],
    queryFn: getAuthStatus,
    enabled: isOpen,
  });

  const todayQuery = useQuery({
    queryKey: ['calendar-today'],
    queryFn: getTodaysEvents,
    enabled: isOpen && authQuery.data?.authenticated,
  });

  const weekQuery = useQuery({
    queryKey: ['calendar-week'],
    queryFn: getThisWeekEvents,
    enabled: isOpen && authQuery.data?.authenticated,
  });

  // Mutations
  const refreshMutation = useMutation({
    mutationFn: refreshAuth,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['calendar-auth'] });
    },
  });

  const createEventMutation = useMutation({
    mutationFn: createCalendarEvent,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['calendar-today', 'calendar-week'] });
      setNewEvent({
        title: '',
        description: '',
        start_time: '',
        end_time: '',
        attendees: [],
        location: '',
        conference_solution: true,
      });
    },
  });

  const handleCreateEvent = (e: React.FormEvent) => {
    e.preventDefault();
    if (!newEvent.title || !newEvent.start_time || !newEvent.end_time) return;
    
    createEventMutation.mutate(newEvent);
  };

  const handleImportEvents = (events: GoogleCalendarEvent[]) => {
    const convertedEvents = events.map(event => ({
      id: event.id,
      title: event.summary,
      start: new Date(event.start.dateTime || event.start.date || ''),
      end: new Date(event.end.dateTime || event.end.date || ''),
      ownerId: 'fm1', // Default to first family member
      description: event.description,
      location: event.location,
      htmlLink: event.htmlLink,
      meetLink: event.hangoutLink,
    }));
    
    onEventsImported(convertedEvents);
    onClose();
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-30 z-50 flex items-center justify-center p-4 backdrop-blur-sm">
      <div className="bg-white rounded-2xl shadow-2xl shadow-slate-900/20 w-full max-w-4xl max-h-[90vh] overflow-hidden animate-fade-in-scale-up">
        {/* Header */}
        <div className="flex items-center justify-between p-6 border-b border-slate-200">
          <div className="flex items-center space-x-3">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-blue-500 to-blue-600 flex items-center justify-center">
              <CalendarIcon className="w-6 h-6 text-white"/>
            </div>
            <div>
              <h2 className="text-xl font-bold text-slate-800">Google Calendar Integration</h2>
              <p className="text-slate-500 text-sm">Sync and manage your calendar events</p>
            </div>
          </div>
          <button 
            onClick={onClose} 
            className="text-slate-400 hover:text-slate-800 transition-colors p-1"
          >
            <CloseIcon className="w-6 h-6" />
          </button>
        </div>

        {/* Tabs */}
        <div className="flex border-b border-slate-200">
          <button
            onClick={() => setActiveTab('sync')}
            className={`px-6 py-3 text-sm font-medium transition-colors ${
              activeTab === 'sync'
                ? 'text-blue-600 border-b-2 border-blue-600'
                : 'text-slate-500 hover:text-slate-700'
            }`}
          >
            Sync Events
          </button>
          <button
            onClick={() => setActiveTab('create')}
            className={`px-6 py-3 text-sm font-medium transition-colors ${
              activeTab === 'create'
                ? 'text-blue-600 border-b-2 border-blue-600'
                : 'text-slate-500 hover:text-slate-700'
            }`}
          >
            Create Event
          </button>
        </div>

        {/* Content */}
        <div className="p-6 overflow-y-auto max-h-[calc(90vh-200px)]">
          {activeTab === 'sync' && (
            <div className="space-y-6">
              {/* Authentication Status */}
              <div className="bg-slate-50 rounded-lg p-4">
                <h3 className="font-semibold text-slate-800 mb-2">Authentication Status</h3>
                {authQuery.isLoading && (
                  <p className="text-slate-600">Checking authentication...</p>
                )}
                {authQuery.data && (
                  <div className="flex items-center justify-between">
                    <span className={`px-3 py-1 rounded-full text-sm font-medium ${
                      authQuery.data.authenticated
                        ? 'bg-green-100 text-green-800'
                        : 'bg-red-100 text-red-800'
                    }`}>
                      {authQuery.data.authenticated ? 'Authenticated' : 'Not Authenticated'}
                    </span>
                    {!authQuery.data.authenticated && (
                      <button
                        onClick={() => refreshMutation.mutate()}
                        disabled={refreshMutation.isPending}
                        className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-500 disabled:bg-slate-300 transition-colors"
                      >
                        {refreshMutation.isPending ? 'Connecting...' : 'Connect to Google'}
                      </button>
                    )}
                  </div>
                )}
              </div>

              {/* Today's Events */}
              {authQuery.data?.authenticated && (
                <div>
                  <div className="flex items-center justify-between mb-4">
                    <h3 className="font-semibold text-slate-800">Today's Events</h3>
                    {todayQuery.data && (
                      <button
                        onClick={() => handleImportEvents(todayQuery.data.events)}
                        className="px-4 py-2 text-sm bg-blue-600 text-white rounded-lg hover:bg-blue-500 transition-colors"
                      >
                        Import Today's Events
                      </button>
                    )}
                  </div>
                  
                  {todayQuery.isLoading && (
                    <div className="text-center py-4">
                      <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-blue-600 mx-auto"></div>
                      <p className="text-slate-600 text-sm mt-2">Loading today's events...</p>
                    </div>
                  )}
                  
                  {todayQuery.data && (
                    <div className="space-y-2 max-h-40 overflow-y-auto">
                      {todayQuery.data.events.length === 0 ? (
                        <p className="text-slate-500 text-sm">No events today</p>
                      ) : (
                        todayQuery.data.events.map((event: GoogleCalendarEvent) => (
                          <div key={event.id} className="border border-slate-200 rounded-lg p-3">
                            <h4 className="font-medium text-slate-800">{event.summary}</h4>
                            <p className="text-sm text-slate-600">
                              {event.start.dateTime 
                                ? new Date(event.start.dateTime).toLocaleTimeString('en-US', { hour: 'numeric', minute: '2-digit' })
                                : 'All day'
                              }
                              {event.location && ` • ${event.location}`}
                            </p>
                          </div>
                        ))
                      )}
                    </div>
                  )}
                </div>
              )}

              {/* This Week's Events */}
              {authQuery.data?.authenticated && (
                <div>
                  <div className="flex items-center justify-between mb-4">
                    <h3 className="font-semibold text-slate-800">This Week's Events</h3>
                    {weekQuery.data && (
                      <button
                        onClick={() => handleImportEvents(weekQuery.data.events)}
                        className="px-4 py-2 text-sm bg-blue-600 text-white rounded-lg hover:bg-blue-500 transition-colors"
                      >
                        Import Week's Events
                      </button>
                    )}
                  </div>
                  
                  {weekQuery.isLoading && (
                    <div className="text-center py-4">
                      <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-blue-600 mx-auto"></div>
                      <p className="text-slate-600 text-sm mt-2">Loading this week's events...</p>
                    </div>
                  )}
                  
                  {weekQuery.data && (
                    <div className="text-sm text-slate-600">
                      <p>{weekQuery.data.events.length} events this week</p>
                    </div>
                  )}
                </div>
              )}
            </div>
          )}

          {activeTab === 'create' && (
            <form onSubmit={handleCreateEvent} className="space-y-4">
              <div>
                <label htmlFor="event-title" className="block text-sm font-medium text-slate-700 mb-1">
                  Event Title *
                </label>
                <input
                  type="text"
                  id="event-title"
                  value={newEvent.title}
                  onChange={(e) => setNewEvent(prev => ({ ...prev, title: e.target.value }))}
                  placeholder="Meeting with team"
                  className="w-full border border-slate-300 rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  required
                />
              </div>

              <div>
                <label htmlFor="event-description" className="block text-sm font-medium text-slate-700 mb-1">
                  Description
                </label>
                <textarea
                  id="event-description"
                  value={newEvent.description}
                  onChange={(e) => setNewEvent(prev => ({ ...prev, description: e.target.value }))}
                  placeholder="Event description..."
                  rows={3}
                  className="w-full border border-slate-300 rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none"
                />
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label htmlFor="start-time" className="block text-sm font-medium text-slate-700 mb-1">
                    Start Time *
                  </label>
                  <input
                    type="datetime-local"
                    id="start-time"
                    value={newEvent.start_time}
                    onChange={(e) => setNewEvent(prev => ({ ...prev, start_time: e.target.value }))}
                    className="w-full border border-slate-300 rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    required
                  />
                </div>
                <div>
                  <label htmlFor="end-time" className="block text-sm font-medium text-slate-700 mb-1">
                    End Time *
                  </label>
                  <input
                    type="datetime-local"
                    id="end-time"
                    value={newEvent.end_time}
                    onChange={(e) => setNewEvent(prev => ({ ...prev, end_time: e.target.value }))}
                    className="w-full border border-slate-300 rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    required
                  />
                </div>
              </div>

              <div>
                <label htmlFor="location" className="block text-sm font-medium text-slate-700 mb-1">
                  Location
                </label>
                <input
                  type="text"
                  id="location"
                  value={newEvent.location}
                  onChange={(e) => setNewEvent(prev => ({ ...prev, location: e.target.value }))}
                  placeholder="Conference room, address, or online"
                  className="w-full border border-slate-300 rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
              </div>

              <div className="flex items-center gap-2">
                <input
                  type="checkbox"
                  id="conference-solution"
                  checked={newEvent.conference_solution}
                  onChange={(e) => setNewEvent(prev => ({ ...prev, conference_solution: e.target.checked }))}
                  className="rounded border-slate-300 text-blue-600 focus:ring-blue-500"
                />
                <label htmlFor="conference-solution" className="text-sm text-slate-700">
                  Add Google Meet link
                </label>
              </div>

              <div className="flex justify-between pt-4">
                <button
                  type="button"
                  onClick={onClose}
                  className="px-4 py-2 text-slate-600 hover:text-slate-800 transition-colors"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={createEventMutation.isPending || !newEvent.title || !newEvent.start_time || !newEvent.end_time}
                  className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-500 disabled:bg-slate-300 disabled:cursor-not-allowed transition-colors flex items-center gap-2"
                >
                  {createEventMutation.isPending && (
                    <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                  )}
                  Create Event
                </button>
              </div>

              {createEventMutation.isError && (
                <div className="bg-red-50 border border-red-200 text-red-800 p-3 rounded-lg text-sm">
                  <p className="font-semibold">Error creating event</p>
                  <p>{createEventMutation.error?.message}</p>
                </div>
              )}

              {createEventMutation.data && (
                <div className="bg-green-50 border border-green-200 text-green-800 p-3 rounded-lg text-sm">
                  <p className="font-semibold">Event created successfully!</p>
                  {createEventMutation.data.event?.html_link && (
                    <a 
                      href={createEventMutation.data.event.html_link} 
                      target="_blank" 
                      rel="noopener noreferrer"
                      className="text-green-600 underline hover:no-underline"
                    >
                      View in Google Calendar
                    </a>
                  )}
                </div>
              )}
            </form>
          )}
        </div>
      </div>
    </div>
  );
};