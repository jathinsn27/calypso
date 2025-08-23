import type { CalendarEvent } from '@/types';

// Function to calculate layout for overlapping events
export const calculateEventLayout = (events: CalendarEvent[]) => {
  if (!events || events.length === 0) return [];

  const sortedEvents = [...events].sort(
    (a, b) => a.start.getTime() - b.start.getTime() || (b.end.getTime() - a.end.getTime())
  );
  
  const laidOutEvents: (CalendarEvent & { layout: { col: number; totalCols: number } })[] = [];

  for (const event of sortedEvents) {
    let col = 0;
    let totalCols = 1;

    const overlapping = laidOutEvents.filter(e => 
      event.start < e.end && event.end > e.start
    );

    if (overlapping.length > 0) {
      const colsTaken = overlapping.map(e => e.layout.col);
      while (colsTaken.includes(col)) {
        col++;
      }
      totalCols = Math.max(...overlapping.map(e => e.layout.totalCols), overlapping.length) + 1;
    }
    
    laidOutEvents.push({ ...event, layout: { col, totalCols } });

    // Update totalCols for all events in the overlapping group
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

// Get event position and dimensions for calendar grid
export const getEventPositionAndDimensions = (event: CalendarEvent) => {
  const startHour = event.start.getHours();
  const startMinute = event.start.getMinutes();
  const endHour = event.end.getHours();
  const endMinute = event.end.getMinutes();

  const top = ((startHour - 7) * 60 + startMinute) / (18 * 60) * 100;
  const duration = (endHour * 60 + endMinute) - (startHour * 60 + startMinute);
  const height = (duration / (18 * 60)) * 100;
  
  return { top: `${top}%`, height: `${height}%` };
};

// Format time for display
export const formatTime = (date: Date) => 
  date.toLocaleTimeString('en-US', { hour: 'numeric', minute: '2-digit', hour12: false });

// Format date for display
export const formatDate = (date: Date) => 
  date.toLocaleDateString('en-US', { weekday: 'long', month: 'long', day: 'numeric' });

// Check if date is today
export const isToday = (date: Date) => {
  const today = new Date();
  return date.getDate() === today.getDate() &&
         date.getMonth() === today.getMonth() &&
         date.getFullYear() === today.getFullYear();
};