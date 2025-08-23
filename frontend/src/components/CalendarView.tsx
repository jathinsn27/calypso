import React, { useMemo } from 'react';
import type { CalendarEvent, FamilyMember, AnimationDirection } from '@/types';
import { EventCard } from '@/components/EventCard';
import { calculateEventLayout, getEventPositionAndDimensions } from '@/utils/eventLayout';
import { CALENDAR_HOURS } from '@/constants';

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

  const animationClass = animationDirection === 'right' ? 'animate-slide-in-right' : 'animate-slide-in-left';

  return (
    <div className="h-full flex flex-col">
      <div className="grid grid-cols-[auto_repeat(5,1fr)] flex-shrink-0">
        <div className="w-16 pr-4"></div>
        {displayedDays.map(day => (
          <div key={day.toISOString()} className="text-center font-medium text-slate-500 text-sm">
            {day.toLocaleString('en-US', { weekday: 'short' }).toUpperCase()}
          </div>
        ))}
      </div>
      <div key={currentDate.toISOString()} className={`flex-grow relative ${animationClass}`}>
        <div className="grid grid-cols-[auto_repeat(5,1fr)] h-full">
          {/* Time labels */}
          <div className="w-16 pr-4 relative -top-3">
            {CALENDAR_HOURS.map(hour => (
              <div key={hour} className="h-[60px] text-right text-xs text-slate-400">
                {hour % 12 === 0 ? 12 : hour % 12} {hour < 12 || hour === 24 ? 'AM' : 'PM'}
              </div>
            ))}
          </div>

          {/* Calendar grid */}
          {displayedDays.map(day => {
            const dayEvents = eventsByDay.get(day.toDateString()) || [];
            const laidOutEvents = calculateEventLayout(dayEvents);

            return (
              <div key={day.toISOString()} className="relative border-l border-slate-200">
                {/* Horizontal lines */}
                {CALENDAR_HOURS.map(hour => (
                  <div key={hour} className="h-[60px] border-b border-slate-200"></div>
                ))}
                {/* Events for this day */}
                {laidOutEvents.map(loEvent => {
                  const owner = familyMembers.find(fm => fm.id === loEvent.ownerId);
                  if (!owner) return null;
                  const { top, height } = getEventPositionAndDimensions(loEvent);
                  const widthPercentage = 100 / loEvent.layout.totalCols;

                  const style = {
                    top,
                    height,
                    left: `calc(${loEvent.layout.col * widthPercentage}% + 4px)`,
                    width: `calc(${widthPercentage}% - 8px)`,
                    zIndex: loEvent.layout.col,
                  };

                  return (
                    <div key={loEvent.id} className="absolute" style={style}>
                      <EventCard 
                        event={loEvent} 
                        owner={owner} 
                        onSelect={onSelectEvent}
                        isDimmed={loEvent.layout.col > 0}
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