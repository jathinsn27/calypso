import React, { useState, useMemo, useRef, useCallback } from 'react';
import { Sidebar } from '@/components/Sidebar';
import { Header } from '@/components/Header';
import { CalendarView } from '@/components/CalendarView';
import { DayView } from '@/components/DayView';
import { EventDetailPopover } from '@/components/EventDetailPopover';
import { CalendarSync } from '@/components/CalendarSync';
import { AgentTestPanel } from '@/components/AgentTestPanel';
import { UserProvider } from '@/contexts/UserContext';
import type { CalendarEvent, ViewMode, AnimationDirection } from '@/types';
import { FAMILY_MEMBERS, INITIAL_EVENTS, MIN_SIDEBAR_WIDTH, MAX_SIDEBAR_WIDTH, DEFAULT_SIDEBAR_WIDTH } from '@/constants';

const App: React.FC = () => {
  // Initialize to Saturday Aug 23, 2025 at midnight for consistent date comparisons
  const [currentDate, setCurrentDate] = useState(() => {
    const date = new Date('2025-08-23T00:00:00');
    date.setHours(0, 0, 0, 0);
    return date;
  });
  const [events, setEvents] = useState<CalendarEvent[]>(INITIAL_EVENTS);
  const [selectedMemberIds, setSelectedMemberIds] = useState<string[]>(() => FAMILY_MEMBERS.map(m => m.id));
  const [viewMode, setViewMode] = useState<ViewMode>('week');
  const [animationDirection, setAnimationDirection] = useState<AnimationDirection>('left');
  
  const [selectedEvent, setSelectedEvent] = useState<{event: CalendarEvent, target: HTMLElement} | null>(null);
  const [isCalendarSyncOpen, setIsCalendarSyncOpen] = useState(false);
  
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
    <UserProvider>
      <div className="flex h-full w-full bg-white rounded-xl shadow-sm border border-gray-200/40 overflow-hidden antialiased">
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
          <div className="w-px h-full mx-auto bg-transparent group-hover:bg-gray-300 transition-colors duration-200" />
        </div>
      )}
      <main 
        ref={mainContentRef} 
        className="flex-1 flex flex-col p-6 bg-white overflow-hidden relative" 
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
        <div className="flex-grow mt-4 relative bg-white rounded-xl border border-gray-200/40">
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
      
      {/* Agent Test Panel */}
      <AgentTestPanel />
      </div>
    </UserProvider>
  );
};

export default App;