import React from 'react';
import type { CalendarEvent, FamilyMember } from '../types';
import { THEME_MAP } from '../constants';

interface EventCardProps {
  event: CalendarEvent;
  owner: FamilyMember;
  onSelect: (event: CalendarEvent, target: HTMLElement) => void;
  isDimmed?: boolean;
}

export const EventCard: React.FC<EventCardProps> = ({ event, owner, onSelect, isDimmed = false }) => {
  const formatTime = (date: Date) => date.toLocaleTimeString('en-US', { hour: 'numeric', minute: '2-digit', hour12: false });
  const timeRange = `${formatTime(event.start)} - ${formatTime(event.end)}`;
  
  const theme = THEME_MAP[owner.color];

  return (
    <button 
      onClick={(e) => {
        e.stopPropagation();
        onSelect(event, e.currentTarget);
      }} 
      className={`p-2 rounded-md h-full overflow-hidden flex flex-col justify-between w-full text-left cursor-pointer focus:outline-none transition-all duration-200 ease-out transform hover:-translate-y-px hover:shadow-md border-l-4 ${theme.border} ${theme.bg} ${theme.text} ${isDimmed ? 'opacity-70' : ''}`}
    >
      <div>
        <p className="font-semibold text-sm truncate">{event.title}</p>
        <p className="text-xs opacity-70">{timeRange}</p>
      </div>
      {event.participants && event.participants.length > 0 && (
        <div className="flex items-center space-x-[-8px] mt-1">
          {event.participants.slice(0, 3).map(p => (
            <img 
              key={p.id} 
              src={p.avatarUrl} 
              alt={p.name}
              title={p.name}
              className={`w-5 h-5 rounded-full border-2 border-white/80`}
            />
          ))}
          {event.participants.length > 3 && (
            <div className="w-5 h-5 rounded-full bg-gray-200 text-gray-600 text-[10px] flex items-center justify-center border-2 border-white/80">
              +{event.participants.length - 3}
            </div>
          )}
        </div>
      )}
    </button>
  );
};