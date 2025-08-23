import React, { useMemo } from 'react';
import type { CalendarEvent, FamilyMember } from '../types';
import { EventCard } from './EventCard';

interface DayViewProps {
  currentDate: Date;
  events: CalendarEvent[];
  familyMembers: FamilyMember[];
  onSelectEvent: (event: CalendarEvent, target: HTMLElement) => void;
}

// Function to calculate layout for overlapping events
const calculateEventLayout = (events: CalendarEvent[]) => {
    if (!events || events.length === 0) return [];

    const sortedEvents = [...events].sort((a, b) => a.start.getTime() - b.start.getTime() || (b.end.getTime() - a.end.getTime()));
    
    const laidOutEvents: (CalendarEvent & { layout: { col: number; totalCols: number } })[] = [];

    for (const event of sortedEvents) {
        let col = 0;

        const overlapping = laidOutEvents.filter(e => 
            event.start < e.end && event.end > e.start
        );

        if (overlapping.length > 0) {
            const colsTaken = overlapping.map(e => e.layout.col);
            while (colsTaken.includes(col)) {
                col++;
            }
        }
        
        laidOutEvents.push({ ...event, layout: { col, totalCols: 1 } });

        const currentGroup = laidOutEvents.filter(e => 
            event.start < e.end && event.end > e.start
        );
        const maxCols = currentGroup.reduce((max, ev) => Math.max(max, ev.layout.col + 1), 1);
        currentGroup.forEach(e => {
            e.layout.totalCols = maxCols;
        });
    }

    return laidOutEvents;
};


export const DayView: React.FC<DayViewProps> = ({ currentDate, events, familyMembers, onSelectEvent }) => {
  const hours = Array.from({ length: 18 }, (_, i) => i + 7); // 7 AM to 12 AM

  const getEventPositionAndDimensions = (event: CalendarEvent) => {
    const startHour = event.start.getHours();
    const startMinute = event.start.getMinutes();
    const endHour = event.end.getHours();
    const endMinute = event.end.getMinutes();

    const top = ((startHour - 7) * 60 + startMinute) / (18 * 60) * 100;
    const duration = (endHour * 60 + endMinute) - (startHour * 60 + startMinute);
    const height = (duration / (18 * 60)) * 100;

    return { top: `${top}%`, height: `${height}%` };
  };

  const getEventsForDayAndMember = (day: Date, memberId: string) => {
    return events.filter(event => {
      return event.ownerId === memberId &&
             event.start.getFullYear() === day.getFullYear() &&
             event.start.getMonth() === day.getMonth() &&
             event.start.getDate() === day.getDate();
    });
  };

  if (familyMembers.length === 0) {
    return (
      <div className="h-full flex flex-col items-center justify-center p-4">
        <p className="text-slate-500">Select a family member's calendar from the sidebar to view their schedule.</p>
      </div>
    );
  }

  const gridColsClass = `grid-cols-[auto_repeat(${familyMembers.length},1fr)]`;

  return (
    <div className="h-full flex flex-col p-4">
      <div className={`grid ${gridColsClass} flex-shrink-0 mb-4`}>
        <div className="w-16 pr-4"></div>
        {familyMembers.map(member => (
          <div key={member.id} className="flex flex-col items-center justify-center text-center space-y-2 px-2">
            <img src={member.avatarUrl} alt={member.name} className="w-12 h-12 rounded-full" />
            <span className="text-sm font-medium text-slate-600 truncate w-full">{member.name}</span>
          </div>
        ))}
      </div>
      <div className="flex-grow relative">
        <div className={`grid ${gridColsClass} h-full`}>
          {/* Time labels */}
          <div className="w-16 pr-4 relative -top-3">
            {hours.map(hour => (
              <div key={hour} className="h-[60px] text-right text-xs text-slate-400">
                {hour % 12 === 0 ? 12 : hour % 12} {hour < 12 || hour === 24 ? 'AM' : 'PM'}
              </div>
            ))}
          </div>

          {/* Columns for each member */}
          {familyMembers.map(member => {
            const memberEvents = getEventsForDayAndMember(currentDate, member.id);
            const laidOutEvents = calculateEventLayout(memberEvents);

            return (
              <div key={member.id} className="relative border-l border-slate-200">
                {/* Horizontal lines */}
                {hours.map(hour => (
                  <div key={hour} className="h-[60px] border-b border-slate-200"></div>
                ))}
                {/* Events for this member */}
                {laidOutEvents.map(loEvent => {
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
                        owner={member} 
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