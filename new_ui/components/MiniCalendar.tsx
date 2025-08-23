import React, { useState } from 'react';

interface MiniCalendarProps {
  selectedDate: Date;
  onDateSelect: (date: Date) => void;
}

const ChevronLeftIcon: React.FC<{className?: string}> = ({className}) => (
    <svg className={className} width="20" height="20" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M15 18L9 12L15 6" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
    </svg>
);

const ChevronRightIcon: React.FC<{className?: string}> = ({className}) => (
    <svg className={className} width="20" height="20" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M9 18L15 12L9 6" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
    </svg>
);

export const MiniCalendar: React.FC<MiniCalendarProps> = ({ selectedDate, onDateSelect }) => {
  const [displayDate, setDisplayDate] = useState(new Date(selectedDate));

  const daysInMonth = (year: number, month: number) => new Date(year, month + 1, 0).getDate();
  const firstDayOfMonth = (year: number, month: number) => new Date(year, month, 1).getDay();

  const year = displayDate.getFullYear();
  const month = displayDate.getMonth();

  const numDays = daysInMonth(year, month);
  const startDay = firstDayOfMonth(year, month);
  const calendarDays = Array(numDays + startDay).fill(null).map((_, i) => i >= startDay ? i - startDay + 1 : null);

  const handlePrevMonth = () => {
    setDisplayDate(new Date(year, month - 1, 1));
  };

  const handleNextMonth = () => {
    setDisplayDate(new Date(year, month + 1, 1));
  };
  
  const handleDayClick = (day: number) => {
    const newSelectedDate = new Date(year, month, day);
    setDisplayDate(newSelectedDate);
    onDateSelect(newSelectedDate);
  }

  const isSelected = (day: number | null) => {
    if (!day) return false;
    return selectedDate.getDate() === day &&
           selectedDate.getMonth() === month &&
           selectedDate.getFullYear() === year;
  }
  
  const isToday = (day: number | null) => {
      const today = new Date();
      if (!day) return false;
      return today.getDate() === day &&
             today.getMonth() === month &&
             today.getFullYear() === year;
  }

  return (
    <div className="p-2">
      <div className="flex justify-between items-center mb-3">
        <span className="font-semibold text-sm text-slate-200">
          {displayDate.toLocaleDateString('en-US', { month: 'long', year: 'numeric' })}
        </span>
        <div className="flex items-center space-x-1">
          <button onClick={handlePrevMonth} className="text-slate-400 hover:text-white p-1 rounded-full"><ChevronLeftIcon /></button>
          <button onClick={handleNextMonth} className="text-slate-400 hover:text-white p-1 rounded-full"><ChevronRightIcon /></button>
        </div>
      </div>
      <div className="grid grid-cols-7 gap-y-2 text-center text-xs text-slate-500">
        {['Su', 'Mo', 'Tu', 'We', 'Th', 'Fr', 'Sa'].map(day => <div key={day}>{day}</div>)}
        {calendarDays.map((day, i) => (
          <button 
            key={i} 
            onClick={() => day && handleDayClick(day)}
            className={`w-8 h-8 flex items-center justify-center rounded-full text-sm transition-colors
            ${day ? 'cursor-pointer' : 'cursor-default'}
            ${isSelected(day) ? 'bg-lime-300 text-slate-900 font-bold' : ''}
            ${!isSelected(day) && isToday(day) ? 'bg-slate-700 text-lime-300' : ''}
            ${!isSelected(day) && !isToday(day) && day ? 'hover:bg-slate-800 text-slate-300' : ''}
            `}
            disabled={!day}
          >
            {day}
          </button>
        ))}
      </div>
    </div>
  );
};