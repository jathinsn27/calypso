import React from 'react';

interface HeaderProps {
    currentDate: Date;
    onDateChange: (date: Date) => void;
    viewMode: 'week' | 'day';
    onViewChange: (view: 'week' | 'day') => void;
    animationDirection: 'left' | 'right';
}

const ChevronLeftIcon: React.FC<{className?: string}> = ({className}) => (
    <svg className={className} width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M15 18L9 12L15 6" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
    </svg>
);

const ChevronRightIcon: React.FC<{className?: string}> = ({className}) => (
    <svg className={className} width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M9 18L15 12L9 6" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
    </svg>
);

export const Header: React.FC<HeaderProps> = ({ currentDate, onDateChange, viewMode, onViewChange, animationDirection }) => {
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

    const isToday = (date: Date) => {
        const today = new Date();
        return date.getDate() === today.getDate() &&
               date.getMonth() === today.getMonth() &&
               date.getFullYear() === today.getFullYear();
    }
    
    const animationClass = animationDirection === 'right' ? 'animate-slide-in-right' : 'animate-slide-in-left';

    return (
        <div className="flex justify-between items-center px-2">
            <div className="flex items-center space-x-4">
                <h2 className="text-xl font-bold text-slate-800">{monthYear}</h2>
                <button onClick={goToToday} className="border border-slate-300 text-slate-600 px-3 py-1.5 rounded-lg text-sm hover:bg-slate-100 hover:border-slate-400 transition-colors">Today</button>
                <div className="flex items-center space-x-1">
                    <button onClick={goToPrevious} className="p-1 text-slate-500 hover:text-slate-900 rounded-full hover:bg-slate-200/60 transition-colors"><ChevronLeftIcon className="w-5 h-5"/></button>
                    <button onClick={goToNext} className="p-1 text-slate-500 hover:text-slate-900 rounded-full hover:bg-slate-200/60 transition-colors"><ChevronRightIcon className="w-5 h-5"/></button>
                </div>
            </div>
            <div key={currentDate.toISOString()} className={`flex-1 flex justify-center items-center space-x-2 ${animationClass}`}>
                {displayedDates.map(date => (
                    <button 
                        key={date.toISOString()} 
                        onClick={() => onDateChange(date)}
                        className={`flex flex-col items-center justify-center p-2 rounded-lg w-16 h-16 transition-all duration-200 relative
                        ${date.toDateString() === currentDate.toDateString() ? 'bg-slate-800 text-white shadow-md' : 'text-slate-600 hover:bg-slate-200/60'}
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
            <div className="flex items-center space-x-1 bg-slate-200/70 p-1 rounded-lg">
                <button 
                    onClick={() => onViewChange('week')}
                    className={`px-3 py-1 text-sm rounded-md transition-all duration-200 ${viewMode === 'week' ? 'bg-white font-semibold text-slate-800 soft-shadow' : 'text-slate-500 hover:text-slate-800'}`}
                >
                    Week
                </button>
                <button 
                    onClick={() => onViewChange('day')}
                    className={`px-3 py-1 text-sm rounded-md transition-all duration-200 ${viewMode === 'day' ? 'bg-white font-semibold text-slate-800 soft-shadow' : 'text-slate-500 hover:text-slate-800'}`}
                >
                    Day
                </button>
            </div>
        </div>
    );
};