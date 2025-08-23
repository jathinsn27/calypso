import React from 'react';
import { ChevronLeftIcon, ChevronRightIcon, CalendarIcon, SidebarIcon } from '@/components/Icons';
import type { ViewMode, AnimationDirection } from '@/types';
import { isToday } from '@/utils/eventLayout';

interface HeaderProps {
  currentDate: Date;
  onDateChange: (date: Date) => void;
  viewMode: ViewMode;
  onViewChange: (view: ViewMode) => void;
  animationDirection: AnimationDirection;
  onOpenCalendarSync?: () => void;
  isSidebarCollapsed: boolean;
  onToggleSidebar: () => void;
}

export const Header: React.FC<HeaderProps> = ({ 
  currentDate, 
  onDateChange, 
  viewMode, 
  onViewChange, 
  animationDirection,
  onOpenCalendarSync,
  isSidebarCollapsed,
  onToggleSidebar
}) => {
  const monthYear = currentDate.toLocaleDateString('en-US', { month: 'long', year: 'numeric' });
  
  const displayedDates = Array.from({ length: 5 }).map((_, i) => {
    const date = new Date(currentDate);
    date.setDate(date.getDate() + i - 2); // Center on current date
    return date;
  });

  const goToPrevious = () => {
    const newDate = new Date(currentDate);
    const step = viewMode === 'week' ? 7 : 1;
    newDate.setDate(newDate.getDate() - step);
    onDateChange(newDate);
  };

  const goToNext = () => {
    const newDate = new Date(currentDate);
    const step = viewMode === 'week' ? 7 : 1;
    newDate.setDate(newDate.getDate() + step);
    onDateChange(newDate);
  };

  const goToToday = () => {
    onDateChange(new Date());
  };
  
  const animationClass = animationDirection === 'right' ? 'animate-slide-in-right' : 'animate-slide-in-left';

  return (
    <div className="flex justify-between items-center px-2">
      <div className="flex items-center space-x-4">
        <h2 className="text-xl font-bold text-slate-800">{monthYear}</h2>
        <button 
          onClick={goToToday} 
          className="border border-slate-300 text-slate-600 px-3 py-1.5 rounded-lg text-sm hover:bg-slate-100 hover:border-slate-400 transition-colors"
        >
          Today
        </button>
        {onOpenCalendarSync && (
          <button 
            onClick={onOpenCalendarSync} 
            className="border border-slate-300 text-slate-600 p-1.5 rounded-lg text-sm hover:bg-slate-100 hover:border-slate-400 transition-colors"
            title="Sync with Google Calendar"
          >
            <CalendarIcon className="w-4 h-4" />
          </button>
        )}
        {viewMode !== 'coordination' && (
          <div className="flex items-center space-x-1">
            <button 
              onClick={goToPrevious} 
              className="p-1 text-slate-500 hover:text-slate-900 rounded-full hover:bg-slate-200/60 transition-colors"
            >
              <ChevronLeftIcon className="w-5 h-5"/>
            </button>
            <button 
              onClick={goToNext} 
              className="p-1 text-slate-500 hover:text-slate-900 rounded-full hover:bg-slate-200/60 transition-colors"
            >
              <ChevronRightIcon className="w-5 h-5"/>
            </button>
          </div>
        )}
      </div>
{viewMode !== 'coordination' ? (
        <div key={currentDate.toISOString()} className={`flex-1 flex justify-center items-center space-x-2 ${animationClass}`}>
          {displayedDates.map(date => (
            <button 
              key={date.toISOString()} 
              onClick={() => onDateChange(date)}
              className={`flex flex-col items-center justify-center p-2 rounded-lg w-16 h-16 transition-all duration-200 relative
              ${date.toDateString() === currentDate.toDateString() 
                ? 'bg-slate-800 text-white shadow-md' 
                : 'text-slate-600 hover:bg-slate-200/60'}
              `}
            >
              <span className="text-xs uppercase">{date.toLocaleDateString('en-US', { weekday: 'short' })}</span>
              <span className="text-2xl font-bold">{date.getDate()}</span>
              {isToday(date) && date.toDateString() !== currentDate.toDateString() && (
                <div className="absolute bottom-1.5 w-1.5 h-1.5 bg-violet-500 rounded-full"></div>
              )}
            </button>
          ))}
        </div>
      ) : (
        <div className="flex-1 flex justify-center items-center">
          <h3 className="text-lg font-semibold text-slate-800">Family Coordination Dashboard</h3>
        </div>
      )}
      <div className="flex items-center space-x-1 bg-slate-200/70 p-1 rounded-lg">
        <button 
          onClick={() => onViewChange('week')}
          className={`px-3 py-1 text-sm rounded-md transition-all duration-200 ${
            viewMode === 'week' 
              ? 'bg-white font-semibold text-slate-800 soft-shadow' 
              : 'text-slate-500 hover:text-slate-800'
          }`}
        >
          Week
        </button>
        <button 
          onClick={() => onViewChange('day')}
          className={`px-3 py-1 text-sm rounded-md transition-all duration-200 ${
            viewMode === 'day' 
              ? 'bg-white font-semibold text-slate-800 soft-shadow' 
              : 'text-slate-500 hover:text-slate-800'
          }`}
        >
          Day
        </button>
        <button 
          onClick={() => onViewChange('coordination')}
          className={`px-3 py-1 text-sm rounded-md transition-all duration-200 ${
            viewMode === 'coordination' 
              ? 'bg-white font-semibold text-slate-800 soft-shadow' 
              : 'text-slate-500 hover:text-slate-800'
          }`}
        >
          Coordination
        </button>
      </div>
    </div>
  );
};