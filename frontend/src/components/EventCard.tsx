import React from 'react';
import type { CalendarEvent, FamilyMember } from '@/types';
import { THEME_MAP } from '@/constants';
import { formatTime } from '@/utils/eventLayout';

interface EventCardProps {
  event: CalendarEvent;
  owner: FamilyMember;
  onSelect: (event: CalendarEvent, target: HTMLElement) => void;
  isDimmed?: boolean;
}

export const EventCard: React.FC<EventCardProps> = ({ event, owner, onSelect, isDimmed = false }) => {
  const timeRange = `${formatTime(event.start)} - ${formatTime(event.end)}`;
  const theme = THEME_MAP[owner.color];
  
  // Extract emoji from title if present
  const titleParts = event.title.split(' ');
  const hasEmoji = titleParts[0] && /\p{Emoji}/u.test(titleParts[0]);
  const emoji = hasEmoji ? titleParts[0] : '';
  const title = hasEmoji ? titleParts.slice(1).join(' ') : event.title;

  // Determine if it's a family event
  const isFamilyEvent = event.participants && event.participants.length > 1;
  
  return (
    <button 
      onClick={(e) => {
        e.stopPropagation();
        onSelect(event, e.currentTarget);
      }} 
      className={`p-2 rounded-lg h-full overflow-hidden flex flex-col justify-between w-full text-left cursor-pointer focus:outline-none transition-all duration-200 ease-out transform hover:-translate-y-px hover:shadow-lg border-l-4 ${theme.border} ${theme.bg} ${theme.text} ${isDimmed ? 'opacity-70' : ''} ${isFamilyEvent ? 'ring-2 ring-yellow-400/30' : ''}`}
    >
      <div className="flex items-start justify-between">
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-1 mb-1">
            {emoji && <span className="text-sm">{emoji}</span>}
            <p className="font-semibold text-sm truncate">{title}</p>
          </div>
          <p className="text-xs opacity-70">{timeRange}</p>
          {owner.role === 'child' && (
            <div className="flex items-center gap-1 mt-1">
              <span className="text-xs">{owner.emoji}</span>
              <span className="text-xs opacity-60">{owner.name.split(' ')[0]}</span>
            </div>
          )}
        </div>
        {isFamilyEvent && (
          <div className="text-xs text-yellow-600 font-medium">👨‍👩‍👧‍👦</div>
        )}
      </div>
      {event.participants && event.participants.length > 0 && (
        <div className="flex items-center justify-between mt-2">
          <div className="flex items-center space-x-[-8px]">
            {event.participants.slice(0, 3).map(p => (
              <img 
                key={p.id} 
                src={p.avatarUrl} 
                alt={p.name}
                title={p.name}
                className="w-5 h-5 rounded-full border-2 border-white/80 shadow-sm"
              />
            ))}
            {event.participants.length > 3 && (
              <div className="w-5 h-5 rounded-full bg-gray-200 text-gray-600 text-[10px] flex items-center justify-center border-2 border-white/80 shadow-sm">
                +{event.participants.length - 3}
              </div>
            )}
          </div>
          {event.participants.length === 1 && owner.age && (
            <div className="text-xs text-slate-500 opacity-60">
              Age {owner.age}
            </div>
          )}
        </div>
      )}
    </button>
  );
};