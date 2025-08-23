import React, { useRef, useEffect } from 'react';
import type { CalendarEvent, FamilyMember } from '@/types';
import { EventCard } from '@/components/EventCard';
import { calculateEventLayout } from '@/utils/eventLayout';
import { THEME_MAP } from '@/constants';

interface DayViewProps {
  currentDate: Date;
  events: CalendarEvent[];
  familyMembers: FamilyMember[];
  onSelectEvent: (event: CalendarEvent, target: HTMLElement) => void;
}

export const DayView: React.FC<DayViewProps> = ({ 
  currentDate, 
  events, 
  familyMembers, 
  onSelectEvent 
}) => {
  const scrollContainerRef = useRef<HTMLDivElement>(null);

  const getEventsForDayAndMember = (day: Date, memberId: string) => {
    // Simple date string comparison for reliability - consistent with CalendarView
    const dayStr = day.toDateString();
    
    return events.filter(event => {
      return event.ownerId === memberId && event.start.toDateString() === dayStr;
    });
  };

  // Auto-scroll to current time on mount
  useEffect(() => {
    if (scrollContainerRef.current) {
      const now = new Date();
      const currentHour = now.getHours();
      const scrollPosition = Math.max(0, (currentHour - 2) * 60); // Show 2 hours before current time
      scrollContainerRef.current.scrollTop = scrollPosition;
    }
  }, [currentDate]);

  if (familyMembers.length === 0) {
    return (
      <div className="h-full flex flex-col items-center justify-center p-4">
        <div className="text-6xl mb-4">👨‍👩‍👧‍👦</div>
        <p className="text-slate-500 text-center">Select family members from the sidebar to view their schedules.</p>
      </div>
    );
  }

  // Use inline styles for dynamic grid columns
  const gridStyle = {
    display: 'grid',
    gridTemplateColumns: `80px repeat(${familyMembers.length}, 1fr)`,
  };

  // Extended hours for full day view (24 hours)
  const allHours = Array.from({ length: 24 }, (_, i) => i);

  // Get current time line position for today
  const getCurrentTimeLinePosition = () => {
    const now = new Date();
    if (now.toDateString() !== currentDate.toDateString()) return null;
    
    const hours = now.getHours();
    const minutes = now.getMinutes();
    return (hours * 60) + minutes; // Position in pixels
  };

  const currentTimePosition = getCurrentTimeLinePosition();
  const isToday = currentDate.toDateString() === new Date().toDateString();

  return (
    <div className="h-full flex flex-col bg-white overflow-hidden">
      {/* Header row with avatars */}
      <div style={gridStyle} className="flex-shrink-0 py-4 border-b border-slate-200 bg-white z-10">
        <div className="p-4 text-xs text-slate-400 font-medium flex items-end">TIME</div>
        {familyMembers.map(member => (
          <div key={member.id} className="flex flex-col items-center justify-center text-center space-y-2 px-2 py-2">
            <div className="relative">
              <img 
                src={member.avatarUrl} 
                alt={member.name} 
                className="w-12 h-12 rounded-full shadow-md object-cover border-2 border-white" 
              />
              <div className={`absolute -bottom-0.5 -right-0.5 w-3 h-3 ${THEME_MAP[member.color].main} rounded-full border-2 border-white`}></div>
            </div>
            <div>
              <span className="text-sm font-semibold text-slate-800 block">{member.name.split(' ')[0]}</span>
            </div>
          </div>
        ))}
      </div>
      
      {/* Scrollable calendar grid */}
      <div 
        ref={scrollContainerRef}
        className="flex-1 overflow-y-auto overflow-x-hidden scrollbar-thin scrollbar-thumb-slate-300 scrollbar-track-slate-100"
        style={{ maxHeight: 'calc(100vh - 200px)' }}
      >
        <div className="relative overflow-hidden" style={{ ...gridStyle, height: `${24 * 60}px`, maxHeight: `${24 * 60}px` }}>
          {/* Time labels column */}
          <div className="sticky left-0 bg-white border-r border-slate-200 z-20 min-h-full">
            {allHours.map(hour => (
              <div key={hour} className="h-[60px] px-4 flex items-start pt-2 text-xs text-slate-400 font-medium border-b border-slate-100 flex-shrink-0">
                {hour === 0 ? '12 AM' : hour <= 12 ? `${hour} ${hour === 12 ? 'PM' : 'AM'}` : `${hour - 12} PM`}
              </div>
            ))}
          </div>

          {/* Columns for each member */}
          {familyMembers.map((member) => {
            const memberEvents = getEventsForDayAndMember(currentDate, member.id);
            const laidOutEvents = calculateEventLayout(memberEvents);

            return (
              <div key={member.id} className={`relative border-l border-slate-200 hover:bg-slate-50/50 transition-colors ${isToday ? 'bg-blue-50/20' : ''} h-full overflow-hidden`}>
                {/* Hour grid lines */}
                {allHours.map(hour => (
                  <div 
                    key={hour} 
                    className="h-[60px] border-b border-slate-100 hover:bg-blue-50/30 transition-colors cursor-pointer flex-shrink-0"
                    onClick={() => {
                      // Future: Add event creation on click
                      console.log(`Clicked on ${member.name} at ${hour}:00`);
                    }}
                  />
                ))}

                {/* Current time line (only for today) */}
                {isToday && currentTimePosition && (
                  <div 
                    className="absolute left-0 right-0 z-30 pointer-events-none"
                    style={{ top: `${currentTimePosition}px` }}
                  >
                    <div className="flex items-center">
                      <div className="w-3 h-3 bg-red-500 rounded-full -ml-1.5 border-2 border-white shadow-md"></div>
                      <div className="h-0.5 bg-red-500 flex-grow shadow-sm"></div>
                    </div>
                  </div>
                )}

                {/* Events for this member */}
                {laidOutEvents.map(loEvent => {
                  // Ensure event times are within the same day - consistent with CalendarView
                  const eventStart = new Date(loEvent.start);
                  const eventEnd = new Date(loEvent.end);
                  const dayStart = new Date(currentDate);
                  dayStart.setHours(0, 0, 0, 0);
                  const dayEnd = new Date(currentDate);
                  dayEnd.setHours(23, 59, 59, 999);
                  
                  // Clamp event times to the current day
                  const clampedStart = eventStart < dayStart ? dayStart : eventStart;
                  const clampedEnd = eventEnd > dayEnd ? dayEnd : eventEnd;
                  
                  // Skip if event doesn't occur on this day
                  if (clampedStart > dayEnd || clampedEnd < dayStart) return null;
                  
                  const startMinutes = clampedStart.getHours() * 60 + clampedStart.getMinutes();
                  const endMinutes = clampedEnd.getHours() * 60 + clampedEnd.getMinutes();
                  const duration = Math.max(endMinutes - startMinutes, 30); // Minimum 30 minutes
                  const widthPercentage = 100 / (loEvent.layout.totalCols || 1);

                  // Ensure the event stays within the 24-hour bounds (0-1440 minutes)
                  const boundedTop = Math.max(0, Math.min(startMinutes, 23 * 60 + 59));
                  const maxHeight = (24 * 60) - boundedTop;
                  const boundedHeight = Math.min(duration, maxHeight);

                  const style = {
                    position: 'absolute' as const,
                    top: `${boundedTop}px`,
                    height: `${boundedHeight}px`,
                    left: `calc(${(loEvent.layout.col || 0) * widthPercentage}% + 4px)`,
                    right: `calc(${100 - ((loEvent.layout.col || 0) + 1) * widthPercentage}% + 4px)`,
                    zIndex: 10 + (loEvent.layout.col || 0),
                  };

                  return (
                    <div key={loEvent.id} style={style}>
                      <EventCard 
                        event={loEvent} 
                        owner={member} 
                        onSelect={onSelectEvent}
                        isDimmed={(loEvent.layout.col || 0) > 0}
                      />
                    </div>
                  );
                })}
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};