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
  onAddEvent?: () => void;
  onOpenEmailPanel?: () => void;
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
  onAddEvent,
  onOpenEmailPanel,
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
    <div className="flex justify-between items-center bg-white border-b border-gray-200">
      <div className="flex items-center space-x-4">
        <div className="flex items-center space-x-3">
          <div className="text-2xl">🏠</div>
          <div>
            <h1 className="text-lg-precise font-semibold text-gray-900 leading-none">Johnson Family</h1>
            <h2 className="text-sm-precise text-gray-600 mt-1">{currentDate.toLocaleDateString('en-US', { month: 'long' })}</h2>
          </div>
        </div>
        <button 
          onClick={goToToday} 
          className="border border-gray-200/40 text-gray-700 px-3 py-1.5 rounded-lg text-sm-precise hover:bg-gray-50/60 hover:border-gray-200 transition-colors"
        >
          Today
        </button>
        {onOpenCalendarSync && (
          <button 
            onClick={onOpenCalendarSync} 
            className="border border-gray-200/40 text-gray-700 p-1.5 rounded-lg text-sm hover:bg-gray-50/60 hover:border-gray-200 transition-colors"
            title="Sync with Google Calendar"
          >
            <CalendarIcon className="w-4 h-4" />
          </button>
        )}
        {onAddEvent && (
          <button 
            onClick={onAddEvent} 
            className="border border-blue-200 bg-blue-50 text-blue-700 px-3 py-1.5 rounded-lg text-sm hover:bg-blue-100 hover:border-blue-300 transition-colors"
            title="Add New Event"
          >
            + Add Event
          </button>
        )}
        {onOpenEmailPanel && (
          <button 
            onClick={onOpenEmailPanel} 
            className="border border-purple-200 bg-purple-50 text-purple-700 px-3 py-1.5 rounded-lg text-sm hover:bg-purple-100 hover:border-purple-300 transition-colors"
            title="Family Email Center"
          >
            📧 Email Center
          </button>
        )}
        <div className="flex items-center space-x-1">
          <button 
            onClick={goToPrevious} 
            className="p-1 text-gray-500 hover:text-gray-900 rounded-full hover:bg-gray-100/60 transition-colors"
          >
            <ChevronLeftIcon className="w-5 h-5"/>
          </button>
          <button 
            onClick={goToNext} 
            className="p-1 text-gray-500 hover:text-gray-900 rounded-full hover:bg-gray-100/60 transition-colors"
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
              ? 'bg-gray-900 text-white' 
              : 'text-gray-600 hover:bg-gray-100/60'}
            `}
          >
            <span className="text-base font-semibold uppercase">{date.toLocaleDateString('en-US', { weekday: 'short' })}</span>
            <span className="text-xs">{date.getDate()}</span>
            {isToday(date) && date.toDateString() !== currentDate.toDateString() && (
              <div className="absolute bottom-1.5 w-1.5 h-1.5 bg-gray-900 rounded-full"></div>
            )}
          </button>
        ))}
      </div>
      <div className="flex items-center space-x-4">
        {/* Current User Profile */}
        <div className="relative">
          <button 
            onClick={() => setShowUserMenu(!showUserMenu)}
            className="flex items-center space-x-2 bg-gray-100/60 px-3 py-2 rounded-lg hover:bg-gray-100 transition-colors"
          >
            <img 
              src={currentUser.avatarUrl} 
              alt={currentUser.name}
              className="w-6 h-6 rounded-full object-cover"
            />
            <div className="text-sm-precise">
              <span className="font-semibold text-gray-900">
                {currentUser.role === 'parent' ? `${currentUser.name.split(' ')[0]}'s View` : `${currentUser.name}'s View`}
              </span>
            </div>
            <ChevronRightIcon className={`w-4 h-4 text-gray-500 transition-transform ${showUserMenu ? 'rotate-90' : ''}`} />
          </button>
          
          {/* User Menu Dropdown */}
          {showUserMenu && (
            <div className="absolute top-full right-0 mt-2 w-48 bg-white rounded-lg shadow-sm border border-gray-200/40 py-2 z-50">
              {FAMILY_MEMBERS.map(member => (
                <button
                  key={member.id}
                  onClick={() => {
                    setCurrentUser(member);
                    setShowUserMenu(false);
                  }}
                  className={`w-full flex items-center space-x-3 px-4 py-2 text-left hover:bg-gray-50/60 transition-colors ${
                    currentUser.id === member.id ? 'bg-gray-100 text-gray-900' : 'text-gray-700'
                  }`}
                >
                  <img 
                    src={member.avatarUrl} 
                    alt={member.name}
                    className="w-6 h-6 rounded-full object-cover"
                  />
                  <div className="flex-1">
                    <div className="font-medium">{member.name}</div>
                    <div className="text-xs text-gray-500">{member.role} • {member.age}y</div>
                  </div>
                  {member.emoji && <span className="text-sm">{member.emoji}</span>}
                </button>
              ))}
            </div>
          )}
        </div>

        {/* View Toggle */}
        <div className="flex items-center space-x-1 bg-gray-100/60 p-1 rounded-lg">
          <button 
            onClick={() => onViewChange('week')}
            className={`px-3 py-1 text-sm-precise rounded-md transition-all duration-200 ${
              viewMode === 'week' 
                ? 'bg-white font-medium text-gray-900' 
                : 'text-gray-600 hover:text-gray-900'
            }`}
          >
            Week
          </button>
          <button 
            onClick={() => onViewChange('day')}
            className={`px-3 py-1 text-sm-precise rounded-md transition-all duration-200 ${
              viewMode === 'day' 
                ? 'bg-white font-medium text-gray-900' 
                : 'text-gray-600 hover:text-gray-900'
            }`}
          >
            Day
          </button>
        </div>
      </div>
    </div>
  );
};