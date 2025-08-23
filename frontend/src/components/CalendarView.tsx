import React, { useMemo, useRef, useEffect, useState } from 'react';
import type { CalendarEvent, FamilyMember, AnimationDirection } from '@/types';
import { EventCard } from '@/components/EventCard';
import { calculateEventLayout } from '@/utils/eventLayout';

interface CalendarViewProps {
  currentDate: Date;
  events: CalendarEvent[];
  familyMembers: FamilyMember[];
  animationDirection: AnimationDirection;
  onSelectEvent: (event: CalendarEvent, target: HTMLElement) => void;
}

export const CalendarView: React.FC<CalendarViewProps> = ({ 
  currentDate, 
  events, 
  familyMembers, 
  animationDirection, 
  onSelectEvent 
}) => {
  const scrollContainerRef = useRef<HTMLDivElement>(null);

  const [isScrolling, setIsScrolling] = useState(false);

  const displayedDays = useMemo(() => {
    return Array.from({ length: 5 }, (_, i) => {
      const day = new Date(currentDate);
      day.setDate(currentDate.getDate() + i - 2);
      return day;
    });
  }, [currentDate]);
  
  const eventsByDay = useMemo(() => {
    const grouped = new Map<string, CalendarEvent[]>();
    displayedDays.forEach(day => {
      const dayStr = day.toDateString();
      const dayEvents = events.filter(event => event.start.toDateString() === dayStr);
      grouped.set(dayStr, dayEvents);
    });
    return grouped;
  }, [events, displayedDays]);

  // Extended hours for full day view (24 hours: 12 AM to 11 PM)
  const allHours = useMemo(() => Array.from({ length: 24 }, (_, i) => i), []);

  // Auto-scroll to current time on mount
  useEffect(() => {
    if (scrollContainerRef.current) {
      const now = new Date();
      const currentHour = now.getHours();
      const scrollPosition = Math.max(0, (currentHour - 2) * 60); // Show 2 hours before current time
      scrollContainerRef.current.scrollTop = scrollPosition;
    }
  }, [currentDate]);



  // Handle smooth scrolling
  useEffect(() => {
    const container = scrollContainerRef.current;
    if (!container) return;

    let scrollTimer: ReturnType<typeof setTimeout>;
    const handleScroll = () => {
      setIsScrolling(true);
      clearTimeout(scrollTimer);
      scrollTimer = setTimeout(() => setIsScrolling(false), 150);
    };

    container.addEventListener('scroll', handleScroll);
    return () => {
      container.removeEventListener('scroll', handleScroll);
      clearTimeout(scrollTimer);
    };
  }, []);

  const animationClass = animationDirection === 'right' ? 'animate-slide-in-right' : 'animate-slide-in-left';

  // Get current time line position for today
  const getCurrentTimeLinePosition = () => {
    const now = new Date();
    if (now.toDateString() !== currentDate.toDateString()) return null;
    
    const hours = now.getHours();
    const minutes = now.getMinutes();
    return (hours * 60) + minutes; // Position in pixels
  };

  const currentTimePosition = getCurrentTimeLinePosition();

  return (
    <div className="h-full flex flex-col bg-white overflow-hidden">
      {/* Header with day names */}
      <div className="grid grid-cols-[80px_repeat(5,1fr)] flex-shrink-0 bg-white border-b border-slate-200 z-10">
        <div className="p-3 text-xs text-slate-400 font-medium flex items-end">TIME</div>
        {displayedDays.map(day => {
          const isToday = day.toDateString() === new Date().toDateString();
          const isSelected = day.toDateString() === currentDate.toDateString();
          return (
            <div key={day.toISOString()} className={`p-3 text-center border-l border-slate-200 ${isSelected ? 'bg-blue-50' : ''}`}>
              <div className={`font-medium text-sm ${isToday ? 'text-blue-600' : 'text-slate-700'}`}>
                {day.toLocaleString('en-US', { weekday: 'short' }).toUpperCase()}
              </div>
              <div className={`text-xl font-bold mt-1 ${isToday ? 'text-blue-600 bg-blue-600 text-white rounded-full w-7 h-7 flex items-center justify-center mx-auto text-sm' : 'text-slate-800'}`}>
                {day.getDate()}
              </div>
            </div>
          );
        })}
      </div>

      {/* Scrollable calendar content */}
      <div 
        ref={scrollContainerRef}
        key={currentDate.toISOString()} 
        className={`flex-1 overflow-y-auto overflow-x-hidden scrollbar-thin scrollbar-thumb-slate-300 scrollbar-track-slate-100 ${animationClass} ${isScrolling ? 'scroll-smooth' : ''}`}
        style={{ maxHeight: 'calc(100vh - 200px)' }}
      >
        <div className="grid grid-cols-[80px_repeat(5,1fr)] relative overflow-hidden" style={{ height: `${24 * 60}px`, maxHeight: `${24 * 60}px` }}>
          {/* Time labels column */}
          <div className="sticky left-0 bg-white border-r border-slate-200 z-20 min-h-full">
            {allHours.map(hour => (
              <div key={hour} className="h-[60px] px-4 flex items-start pt-2 text-xs text-slate-400 font-medium border-b border-slate-100 flex-shrink-0">
                {hour === 0 ? '12 AM' : hour <= 12 ? `${hour} ${hour === 12 ? 'PM' : 'AM'}` : `${hour - 12} PM`}
              </div>
            ))}
          </div>

          {/* Calendar grid for each day */}
          {displayedDays.map((day) => {
            const dayEvents = eventsByDay.get(day.toDateString()) || [];
            const laidOutEvents = calculateEventLayout(dayEvents);
            const isToday = day.toDateString() === new Date().toDateString();

            return (
              <div key={day.toISOString()} className={`relative border-l border-slate-200 hover:bg-slate-50/50 transition-colors ${isToday ? 'bg-blue-50/30' : ''} h-full overflow-hidden`}>
                {/* Hour grid lines */}
                {allHours.map(hour => (
                  <div 
                    key={hour} 
                    className="h-[60px] border-b border-slate-100 hover:bg-blue-50/30 transition-colors cursor-pointer flex-shrink-0"
                    onClick={() => {
                      // Future: Add event creation on click
                      console.log(`Clicked on ${day.toDateString()} at ${hour}:00`);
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

                {/* Events for this day */}
                {laidOutEvents.map(loEvent => {
                  const owner = familyMembers.find(fm => fm.id === loEvent.ownerId);
                  if (!owner) return null;
                  
                  // Ensure event times are within the same day
                  const eventStart = new Date(loEvent.start);
                  const eventEnd = new Date(loEvent.end);
                  const dayStart = new Date(day);
                  dayStart.setHours(0, 0, 0, 0);
                  const dayEnd = new Date(day);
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
                        owner={owner} 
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