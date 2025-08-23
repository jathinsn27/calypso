import React, { useState } from 'react';
import { ChevronLeftIcon, ChevronRightIcon, CalendarIcon, SidebarIcon } from '@/components/Icons';
import { useUser } from '@/contexts/UserContext';
import { FAMILY_MEMBERS } from '@/constants';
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
  const { currentUser, setCurrentUser } = useUser();
  const [showUserMenu, setShowUserMenu] = useState(false);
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
        <div className="flex items-center space-x-3">
          <div className="text-2xl">🏠</div>
          <div>
            <h1 className="text-lg font-bold text-slate-800">Johnson Family</h1>
            <h2 className="text-sm text-slate-600">{currentDate.toLocaleDateString('en-US', { month: 'long' })}</h2>
          </div>
        </div>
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
      </div>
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
      <div className="flex items-center space-x-4">
        {/* Current User Profile */}
        <div className="relative">
          <button 
            onClick={() => setShowUserMenu(!showUserMenu)}
            className="flex items-center space-x-2 bg-slate-100 px-3 py-2 rounded-lg hover:bg-slate-200 transition-colors"
          >
            <img 
              src={currentUser.avatarUrl} 
              alt={currentUser.name}
              className="w-6 h-6 rounded-full object-cover"
            />
            <div className="text-sm">
              <span className="font-semibold text-slate-800">
                {currentUser.role === 'parent' ? `${currentUser.name.split(' ')[0]}'s View` : `${currentUser.name}'s View`}
              </span>
            </div>
            <ChevronRightIcon className={`w-4 h-4 text-slate-500 transition-transform ${showUserMenu ? 'rotate-90' : ''}`} />
          </button>
          
          {/* User Menu Dropdown */}
          {showUserMenu && (
            <div className="absolute top-full right-0 mt-2 w-48 bg-white rounded-lg shadow-lg border border-slate-200 py-2 z-50">
              {FAMILY_MEMBERS.map(member => (
                <button
                  key={member.id}
                  onClick={() => {
                    setCurrentUser(member);
                    setShowUserMenu(false);
                  }}
                  className={`w-full flex items-center space-x-3 px-4 py-2 text-left hover:bg-slate-50 transition-colors ${
                    currentUser.id === member.id ? 'bg-blue-50 text-blue-700' : 'text-slate-700'
                  }`}
                >
                  <img 
                    src={member.avatarUrl} 
                    alt={member.name}
                    className="w-6 h-6 rounded-full object-cover"
                  />
                  <div className="flex-1">
                    <div className="font-medium">{member.name}</div>
                    <div className="text-xs text-slate-500">{member.role} • {member.age}y</div>
                  </div>
                  {member.emoji && <span className="text-sm">{member.emoji}</span>}
                </button>
              ))}
            </div>
          )}
        </div>

        {/* View Toggle */}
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
        </div>
      </div>
    </div>
  );
};