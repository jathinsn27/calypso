import React, { useState, useMemo, useRef, useCallback, useEffect } from 'react';
import { Sidebar } from '@/components/Sidebar';
import { Header } from '@/components/Header';
import { CalendarView } from '@/components/CalendarView';
import { DayView } from '@/components/DayView';
import { EventDetailPopover } from '@/components/EventDetailPopover';
import { CalendarSync } from '@/components/CalendarSync';
import FamilySetupWizard from '@/components/FamilySetupWizard';
import FamilyManagement from '@/components/FamilyManagement';
import CoordinationPanel from '@/components/CoordinationPanel';
import EnhancedAIChat from '@/components/EnhancedAIChat';
import type { CalendarEvent, FamilyMember, ViewMode, AnimationDirection } from '@/types';
import { FAMILY_MEMBERS, INITIAL_EVENTS, MIN_SIDEBAR_WIDTH, MAX_SIDEBAR_WIDTH, DEFAULT_SIDEBAR_WIDTH } from '@/constants';
import { setupFamily, getFamilyEvents, getFamilyTodayEvents } from '@/services/api';

const App: React.FC = () => {
  // Initialize to Saturday Aug 23, 2025 at midnight for consistent date comparisons
  const [currentDate, setCurrentDate] = useState(() => {
    const date = new Date('2025-08-23T00:00:00');
    date.setHours(0, 0, 0, 0);
    return date;
  });
  const [events, setEvents] = useState<CalendarEvent[]>(INITIAL_EVENTS);
  const [selectedMemberIds, setSelectedMemberIds] = useState<string[]>(() => FAMILY_MEMBERS.map(m => m.id));
  const [viewMode, setViewMode] = useState<ViewMode>('coordination');
  const [animationDirection, setAnimationDirection] = useState<AnimationDirection>('left');
  
  const [selectedEvent, setSelectedEvent] = useState<{event: CalendarEvent, target: HTMLElement} | null>(null);
  const [isCalendarSyncOpen, setIsCalendarSyncOpen] = useState(false);
  
  // Family management state
  const [currentFamily, setCurrentFamily] = useState<any>(null);
  const [showFamilySetup, setShowFamilySetup] = useState(false);
  const [showCoordination, setShowCoordination] = useState(false);
  const [showAIChat, setShowAIChat] = useState(false);
  
  const [sidebarWidth, setSidebarWidth] = useState(DEFAULT_SIDEBAR_WIDTH);
  const [isSidebarCollapsed, setIsSidebarCollapsed] = useState(false);

  const mainContentRef = useRef<HTMLElement>(null);

  const startResizing = useCallback((mouseDownEvent: React.MouseEvent) => {
    mouseDownEvent.preventDefault();
    const startSize = sidebarWidth;
    const startPosition = mouseDownEvent.clientX;

    function onMouseMove(mouseMoveEvent: MouseEvent) {
      let newWidth = startSize + mouseMoveEvent.clientX - startPosition;
      if (newWidth < MIN_SIDEBAR_WIDTH) newWidth = MIN_SIDEBAR_WIDTH;
      if (newWidth > MAX_SIDEBAR_WIDTH) newWidth = MAX_SIDEBAR_WIDTH;
      setSidebarWidth(newWidth);
    }
    function onMouseUp() {
      document.body.style.cursor = '';
      document.body.style.userSelect = '';
      window.removeEventListener("mousemove", onMouseMove);
      window.removeEventListener("mouseup", onMouseUp);
    }

    document.body.style.cursor = 'col-resize';
    document.body.style.userSelect = 'none';
    window.addEventListener("mousemove", onMouseMove);
    window.addEventListener("mouseup", onMouseUp);
  }, [sidebarWidth]);

  const handleDateChange = (newDate: Date) => {
    if (newDate.toDateString() === currentDate.toDateString()) return;
    setAnimationDirection(newDate > currentDate ? 'right' : 'left');
    setCurrentDate(newDate);
    setSelectedEvent(null);
  };

  const handleImportEvents = (importedEvents: CalendarEvent[]) => {
    setEvents(prev => [...prev, ...importedEvents]);
  };

  const handleFamilySetup = async (familyData: any) => {
    try {
      const response = await setupFamily(familyData);
      setCurrentFamily({ ...familyData, family_id: response.family_id });
      setShowFamilySetup(false);
      
      // Load family events after setup
      loadFamilyEvents(response.family_id);
    } catch (error) {
      console.error('Failed to setup family:', error);
    }
  };

  const loadFamilyEvents = async (familyId: string) => {
    try {
      const familyEvents = await getFamilyEvents(familyId);
      if (familyEvents.events_by_member) {
        // Convert family events to CalendarEvent format
        const convertedEvents: CalendarEvent[] = [];
        Object.entries(familyEvents.events_by_member).forEach(([member, memberEvents]: [string, any]) => {
          (memberEvents as any[]).forEach(event => {
            convertedEvents.push({
              id: event.id,
              title: event.summary,
              start: new Date(event.start.dateTime),
              end: new Date(event.end.dateTime),
              ownerId: member.toLowerCase(),
              color: '#3b82f6', // Default blue
              type: event.event_type as any
            });
          });
        });
        setEvents(prev => [...prev, ...convertedEvents]);
      }
    } catch (error) {
      console.error('Failed to load family events:', error);
    }
  };

  // Load demo family on startup
  useEffect(() => {
    // Set up demo family automatically
    const demoFamily = {
      family_id: 'demo-family',
      family_name: 'Demo Family',
      parents: [
        {
          name: 'Sarah',
          work_schedule: '9-5_weekdays',
          pickup_preference: 'after_work',
          work_location: 'Downtown Office'
        },
        {
          name: 'John',
          work_schedule: 'flexible',
          pickup_preference: 'anytime',
          work_location: 'Home Office'
        }
      ],
      children: [
        { name: 'Max', age: 8 },
        { name: 'Emma', age: 10 }
      ]
    };
    setCurrentFamily(demoFamily);
  }, []);

  const handleMemberToggle = (memberId: string | 'all') => {
    if (memberId === 'all') {
      if (selectedMemberIds.length === FAMILY_MEMBERS.length) {
        setSelectedMemberIds([]); // Deselect all
      } else {
        setSelectedMemberIds(FAMILY_MEMBERS.map(m => m.id)); // Select all
      }
    } else {
      setSelectedMemberIds(prev =>
        prev.includes(memberId)
          ? prev.filter(id => id !== memberId)
          : [...prev, memberId]
      );
    }
  };

  const handleAddEvent = useCallback((event: CalendarEvent) => {
    setEvents(prev => [...prev, event]);
  }, []);

  const toggleSidebar = useCallback(() => {
    setIsSidebarCollapsed(prev => !prev);
  }, []);

  const filteredEvents = useMemo(() => {
    return events.filter(event => selectedMemberIds.includes(event.ownerId));
  }, [events, selectedMemberIds]);

  const visibleFamilyMembers = useMemo(() => {
    return FAMILY_MEMBERS.filter(fm => selectedMemberIds.includes(fm.id));
  }, [selectedMemberIds]);

  return (
    <div className="flex h-full w-full bg-white rounded-2xl shadow-xl shadow-black/15 overflow-hidden border border-slate-200/80 antialiased">
      <Sidebar 
        width={sidebarWidth}
        familyMembers={FAMILY_MEMBERS} 
        selectedMemberIds={selectedMemberIds}
        onMemberToggle={handleMemberToggle}
        events={events}
        currentDate={currentDate}
        onEventCreated={handleAddEvent}
        isCollapsed={isSidebarCollapsed}
        onToggleSidebar={toggleSidebar}
      />
      {!isSidebarCollapsed && (
        <div
          className="w-1.5 flex-shrink-0 cursor-col-resize group"
          onMouseDown={startResizing}
          title="Resize sidebar"
        >
          <div className="w-px h-full mx-auto bg-transparent group-hover:bg-slate-300 transition-colors duration-200" />
        </div>
      )}
      <main 
        ref={mainContentRef} 
        className="flex-1 flex flex-col p-6 bg-zinc-50 overflow-hidden relative" 
        onClick={() => setSelectedEvent(null)}
      >
        <div className="flex-shrink-0">
          <Header 
            currentDate={currentDate} 
            onDateChange={handleDateChange}
            viewMode={viewMode}
            onViewChange={setViewMode}
            animationDirection={animationDirection}
            onOpenCalendarSync={() => setIsCalendarSyncOpen(true)}
            isSidebarCollapsed={isSidebarCollapsed}
            onToggleSidebar={toggleSidebar}
          />
        </div>
        <div className="flex-grow mt-4 space-y-4">
          {viewMode === 'coordination' ? (
            /* Coordination Mode - Family Management and Coordination Features */
            <>
              {/* Family Management Panel */}
              <div className="bg-white rounded-xl border border-slate-200/80">
                <FamilyManagement
                  currentFamily={currentFamily}
                  onFamilyChange={setCurrentFamily}
                  onShowSetupWizard={() => setShowFamilySetup(true)}
                />
              </div>

              {/* Coordination Panels */}
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
                {/* Coordination Panel */}
                <div className="bg-white rounded-xl border border-slate-200/80">
                  {currentFamily ? (
                    <CoordinationPanel familyId={currentFamily.family_id} />
                  ) : (
                    <div className="p-6 text-center text-gray-500">
                      <p>Set up your family profile to enable coordination features</p>
                    </div>
                  )}
                </div>

                {/* AI Chat Panel */}
                <div className="bg-white rounded-xl border border-slate-200/80">
                  <EnhancedAIChat
                    currentFamily={currentFamily}
                    calendars={events}
                    onTaskAssignment={(assignment) => {
                      console.log('Task assigned:', assignment);
                      // Handle task assignment feedback
                    }}
                  />
                </div>
              </div>
            </>
          ) : (
            /* Calendar Mode - Week and Day Views */
            <div className="bg-white rounded-xl border border-slate-200/80">
              {viewMode === 'week' ? (
                <CalendarView
                  currentDate={currentDate}
                  events={filteredEvents}
                  familyMembers={FAMILY_MEMBERS}
                  animationDirection={animationDirection}
                  onSelectEvent={(event, target) => setSelectedEvent({ event, target })}
                />
              ) : (
                <DayView
                  currentDate={currentDate}
                  events={filteredEvents}
                  familyMembers={visibleFamilyMembers}
                  onSelectEvent={(event, target) => setSelectedEvent({ event, target })}
                />
              )}
            </div>
          )}
        </div>

        {selectedEvent && (
          <EventDetailPopover
            selection={selectedEvent}
            owner={FAMILY_MEMBERS.find(fm => fm.id === selectedEvent.event.ownerId)!}
            onClose={() => setSelectedEvent(null)}
            containerRef={mainContentRef}
          />
        )}
      </main>
      
      <CalendarSync
        isOpen={isCalendarSyncOpen}
        onClose={() => setIsCalendarSyncOpen(false)}
        onEventsImported={handleImportEvents}
      />

      {/* Family Setup Wizard */}
      {showFamilySetup && (
        <FamilySetupWizard
          onComplete={handleFamilySetup}
          onClose={() => setShowFamilySetup(false)}
        />
      )}
    </div>
  );
};

export default App;