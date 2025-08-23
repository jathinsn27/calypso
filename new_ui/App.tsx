import React, { useState, useMemo, useRef, useCallback } from 'react';
import { Sidebar } from './components/Sidebar';
import { Header } from './components/Header';
import { CalendarView } from './components/CalendarView';
import { DayView } from './components/DayView';
import { EventDetailPopover } from './components/EventDetailPopover';
import type { CalendarEvent, FamilyMember } from './types';
import { FAMILY_MEMBERS, INITIAL_EVENTS } from './constants';

const MIN_SIDEBAR_WIDTH = 320; // Increased min width for chat
const MAX_SIDEBAR_WIDTH = 600;

const App: React.FC = () => {
  const [currentDate, setCurrentDate] = useState(new Date('2025-08-23T00:00:00'));
  const [events, setEvents] = useState<CalendarEvent[]>(INITIAL_EVENTS);
  const [selectedMemberIds, setSelectedMemberIds] = useState<string[]>(() => FAMILY_MEMBERS.map(m => m.id));
  const [viewMode, setViewMode] = useState<'week' | 'day'>('week');
  const [animationDirection, setAnimationDirection] = useState<'left' | 'right'>('left');
  
  const [selectedEvent, setSelectedEvent] = useState<{event: CalendarEvent, target: HTMLElement} | null>(null);
  
  const [sidebarWidth, setSidebarWidth] = useState(384); // Default w-96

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
  
  const addEvent = (event: CalendarEvent) => {
      setEvents(prev => [...prev, event]);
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
        onEventCreated={addEvent}
      />
      <div
        className="w-1.5 flex-shrink-0 cursor-col-resize group"
        onMouseDown={startResizing}
        title="Resize sidebar"
      >
        <div className="w-px h-full mx-auto bg-transparent group-hover:bg-slate-300 transition-colors duration-200" />
      </div>
      <main ref={mainContentRef} className="flex-1 flex flex-col p-6 bg-zinc-50 overflow-hidden relative" onClick={() => setSelectedEvent(null)}>
        <div className="flex-shrink-0">
            <Header 
                currentDate={currentDate} 
                onDateChange={handleDateChange}
                viewMode={viewMode}
                onViewChange={setViewMode}
                animationDirection={animationDirection}
            />
        </div>
        <div className="flex-grow mt-4 relative bg-white rounded-xl border border-slate-200/80">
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
    </div>
  );
};

export default App;