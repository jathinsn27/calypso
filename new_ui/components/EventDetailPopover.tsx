import React, { useState, useLayoutEffect, useRef } from 'react';
import type { CalendarEvent, FamilyMember } from '../types';
import { THEME_MAP } from '../constants';

interface EventDetailPopoverProps {
  selection: {
    event: CalendarEvent;
    target: HTMLElement;
  };
  owner: FamilyMember;
  onClose: () => void;
  containerRef: React.RefObject<HTMLElement>;
}

const CloseIcon: React.FC<{ className?: string }> = ({ className }) => (
  <svg className={className} width="24" height="24" viewBox="0 0 24" fill="none" xmlns="http://www.w3.org/2000/svg">
    <path d="M18 6L6 18" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
    <path d="M6 6L18 18" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
  </svg>
);

const ClockIcon: React.FC<{ className?: string }> = ({ className }) => (
    <svg className={className} width="24" height="24" viewBox="0 0 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M12 22C17.5228 22 22 17.5228 22 12C22 6.47715 17.5228 2 12 2C6.47715 2 2 6.47715 2 12C2 17.5228 6.47715 22 12 22Z" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
        <path d="M12 6V12L16 14" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
    </svg>
);

const UsersIcon: React.FC<{ className?: string }> = ({ className }) => (
    <svg className={className} width="24" height="24" viewBox="0 0 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M17 21V19C17 16.7909 15.2091 15 13 15H5C2.79086 15 1 16.7909 1 19V21" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
        <path d="M9 11C11.2091 11 13 9.20914 13 7C13 4.79086 11.2091 3 9 3C6.79086 3 5 4.79086 5 7C5 9.20914 6.79086 11 9 11Z" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
        <path d="M23 21V19C22.9992 17.2953 21.8353 15.8211 20.242 15.284" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
        <path d="M16 3.13C16.9882 3.58751 17.8468 4.31289 18.5 5.2C19.529 6.61 20 8.28 20 10V11" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
    </svg>
);


export const EventDetailPopover: React.FC<EventDetailPopoverProps> = ({ selection, owner, onClose, containerRef }) => {
  const { event, target } = selection;
  const popoverRef = useRef<HTMLDivElement>(null);
  const [style, setStyle] = useState<React.CSSProperties>({ opacity: 0 });

  useLayoutEffect(() => {
    if (!target || !popoverRef.current || !containerRef.current) return;

    const targetRect = target.getBoundingClientRect();
    const containerRect = containerRef.current.getBoundingClientRect();
    const popoverRect = popoverRef.current.getBoundingClientRect();

    const spaceRight = containerRect.right - (targetRect.right + 8);
    const spaceLeft = targetRect.left - containerRect.left - 8;
    
    let left = targetRect.right - containerRect.left + 8; // Position to the right by default
    
    if (spaceRight < popoverRect.width && spaceLeft > spaceRight) {
        left = targetRect.left - containerRect.left - popoverRect.width - 8; // Position to the left if not enough space on right
    }
    
    let top = targetRect.top - containerRect.top;
    // Keep it vertically within the container
    if (top + popoverRect.height > containerRect.height) {
        top = containerRect.height - popoverRect.height - 8;
    }
     if (top < 0) {
        top = 8;
    }
    

    setStyle({
      position: 'absolute',
      top: `${top}px`,
      left: `${left}px`,
      opacity: 1,
    });
  }, [selection, containerRef]);

  const formatDate = (date: Date) => {
    return date.toLocaleDateString('en-US', { weekday: 'long', month: 'long', day: 'numeric' });
  };

  const formatTime = (date: Date) => {
    return date.toLocaleTimeString('en-US', { hour: 'numeric', minute: '2-digit', hour12: true });
  };
  
  const theme = THEME_MAP[owner.color];

  return (
    <div 
        ref={popoverRef}
        style={style}
        className="z-10 bg-slate-50 rounded-2xl shadow-xl shadow-black/15 w-80 transform transition-all duration-200 animate-fade-in-scale-up flex border border-slate-200/80"
        onClick={e => e.stopPropagation()} // Prevent closing when clicking inside
      >
        <div className={`w-1.5 ${theme.main} rounded-l-2xl`}></div>
        <div className="p-6 flex-1">
            <div className="flex justify-between items-start mb-4">
                <h2 className="text-xl font-bold text-slate-800 pr-6">{event.title}</h2>
                <button onClick={onClose} className="text-slate-400 hover:text-slate-800 transition-colors flex-shrink-0">
                    <CloseIcon className="w-5 h-5" />
                </button>
            </div>

            <div className="space-y-4">
                <div className="flex items-center text-slate-600">
                    <ClockIcon className="w-5 h-5 mr-3 text-slate-400 flex-shrink-0"/>
                    <div>
                        <p className="font-medium text-sm text-slate-700">{formatDate(event.start)}</p>
                        <p className="text-xs">{`${formatTime(event.start)} – ${formatTime(event.end)}`}</p>
                    </div>
                </div>

                <div className="flex items-center text-slate-600">
                    <div className="w-5 h-5 mr-3 flex items-center justify-center flex-shrink-0">
                        <img src={owner.avatarUrl} alt={owner.name} className="w-5 h-5 rounded-full" />
                    </div>
                    <p className="font-medium text-sm text-slate-700">{owner.name}</p>
                </div>
                
                {event.participants && event.participants.length > 0 && (
                    <div className="flex items-start text-slate-600">
                        <UsersIcon className="w-5 h-5 mr-3 text-slate-400 mt-0.5 flex-shrink-0"/>
                        <div>
                            <p className="font-medium text-sm mb-2 text-slate-700">Participants</p>
                            <div className="flex flex-wrap items-center gap-2">
                                {event.participants.map(p => (
                                    <img 
                                        key={p.id} 
                                        src={p.avatarUrl} 
                                        alt={p.name}
                                        title={p.name}
                                        className="w-7 h-7 rounded-full border-2 border-white"
                                    />
                                ))}
                            </div>
                        </div>
                    </div>
                )}
            </div>
        </div>
      </div>
  );
};