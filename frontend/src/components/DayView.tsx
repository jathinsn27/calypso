import React from 'react';
import type { CalendarEvent, FamilyMember } from '@/types';
import { EventCard } from '@/components/EventCard';
import { calculateEventLayout, getEventPositionAndDimensions } from '@/utils/eventLayout';
import { CALENDAR_HOURS, THEME_MAP } from '@/constants';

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
  const getEventsForDayAndMember = (day: Date, memberId: string) => {
    // Simple date string comparison for reliability
    const dayString = day.toDateString();
    
    return events.filter(event => {
      const eventDayString = event.start.toDateString();
      return event.ownerId === memberId && eventDayString === dayString;
    });
  };

  if (familyMembers.length === 0) {
    return (
      <div className="h-full flex flex-col items-center justify-center p-4">
        <p className="text-slate-500">Select a family member's calendar from the sidebar to view their schedule.</p>
      </div>
    );
  }

  // Use inline styles for dynamic grid columns
  const gridStyle = {
    display: 'grid',
    gridTemplateColumns: `80px repeat(${familyMembers.length}, 1fr)`,
  };

  return (
    <div className="h-full flex flex-col p-4">
      {/* Header row with avatars */}
      <div style={gridStyle} className="flex-shrink-0 pb-3 mb-3 border-b border-slate-100">
        <div></div> {/* Empty space for time column */}
        {familyMembers.map(member => (
          <div key={member.id} className="flex flex-col items-center justify-center text-center space-y-2 px-2">
            <div className="relative">
              <img 
                src={member.avatarUrl} 
                alt={member.name} 
                className="w-14 h-14 rounded-full shadow-md ring-2 ring-white object-cover" 
              />
              <div className={`absolute -bottom-1 -right-1 w-4 h-4 ${THEME_MAP[member.color].main} rounded-full border-2 border-white`}></div>
            </div>
            <span className="text-sm font-medium text-slate-800">{member.name}</span>
          </div>
        ))}
      </div>
      
      {/* Calendar grid */}
      <div className="flex-grow relative overflow-auto bg-white rounded-lg">
        <div style={gridStyle} className="h-full min-h-[1080px]">
          {/* Time labels column */}
          <div className="pr-2">
            {CALENDAR_HOURS.map(hour => (
              <div key={hour} className="h-[60px] flex items-center justify-end text-xs text-slate-400">
                {hour === 12 ? '12 PM' : hour > 12 ? `${hour - 12} PM` : hour === 0 ? '12 AM' : `${hour} AM`}
              </div>
            ))}
          </div>

          {/* Columns for each member */}
          {familyMembers.map(member => {
            const memberEvents = getEventsForDayAndMember(currentDate, member.id);
            const laidOutEvents = calculateEventLayout(memberEvents);

            return (
              <div key={member.id} className="relative border-l border-slate-200/50">
                {/* Background grid lines */}
                {CALENDAR_HOURS.map(hour => (
                  <div key={hour} className="h-[60px] border-b border-slate-100"></div>
                ))}
                {/* Events for this member */}
                {laidOutEvents.map(loEvent => {
                  const { top, height } = getEventPositionAndDimensions(loEvent);
                  const widthPercentage = 100 / loEvent.layout.totalCols;

                  const style = {
                    top,
                    height,
                    left: `${loEvent.layout.col * widthPercentage}%`,
                    width: `${widthPercentage}%`,
                    padding: '0 2px',
                    zIndex: loEvent.layout.col + 1,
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