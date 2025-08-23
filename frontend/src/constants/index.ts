import type { CalendarEvent, FamilyMember, ThemeConfig } from '@/types';

export const THEME_MAP: Record<string, ThemeConfig> = {
  violet: {
    bg: 'bg-violet-100/60',
    text: 'text-violet-900',
    border: 'border-violet-400',
    main: 'bg-violet-500',
  },
  sky: {
    bg: 'bg-sky-100/60',
    text: 'text-sky-900',
    border: 'border-sky-400',
    main: 'bg-sky-500',
  },
  green: {
    bg: 'bg-green-100/60',
    text: 'text-green-900',
    border: 'border-green-400',
    main: 'bg-green-500',
  },
  amber: {
    bg: 'bg-amber-100/60',
    text: 'text-amber-900',
    border: 'border-amber-400',
    main: 'bg-amber-500',
  },
};

export const FAMILY_MEMBERS: FamilyMember[] = [
  {
    id: 'dad',
    name: 'Dad (Mike)',
    role: 'parent',
    avatarUrl: 'https://images.unsplash.com/photo-1472099645785-5658abf4ff4e?w=150&h=150&fit=crop&crop=faces',
    color: 'sky',
    age: 42,
    emoji: '👨‍💼'
  },
  {
    id: 'mom',
    name: 'Mom (Sarah)',
    role: 'parent', 
    avatarUrl: 'https://images.unsplash.com/photo-1607746882042-944635dfe10e?w=150&h=150&fit=crop&crop=faces',
    color: 'violet',
    age: 39,
    emoji: '👩‍💻'
  },
  {
    id: 'emma',
    name: 'Emma',
    role: 'child',
    avatarUrl: 'https://images.unsplash.com/photo-1581833971358-2c8b550f87b3?w=150&h=150&fit=crop&crop=faces',
    color: 'green',
    age: 12,
    emoji: '👧'
  },
  {
    id: 'alex',
    name: 'Alex',
    role: 'child',
    avatarUrl: 'https://images.unsplash.com/photo-1519340241574-2cec6aef0c01?w=150&h=150&fit=crop&crop=faces',
    color: 'amber',
    age: 8,
    emoji: '👦'
  },
];

// Helper to create date objects for events
const createDate = (baseDate: Date, hour: number, minute: number = 0) => {
  const newDate = new Date(baseDate);
  newDate.setHours(hour, minute, 0, 0);
  return newDate;
};

// Define the base dates for the sample events (same as new_ui)
const wed20 = new Date('2025-08-20T00:00:00');
const thu21 = new Date('2025-08-21T00:00:00');
const fri22 = new Date('2025-08-22T00:00:00');
const sat23 = new Date('2025-08-23T00:00:00');
const sun24 = new Date('2025-08-24T00:00:00');
const mon25 = new Date('2025-08-25T00:00:00');
const tue26 = new Date('2025-08-26T00:00:00');

export const INITIAL_EVENTS: CalendarEvent[] = [
  // === TODAY: SATURDAY, Aug 23, 2025 (Current Date) ===
  { id: 'evt-today-1', title: '☕ Morning Coffee', start: createDate(sat23, 8, 0), end: createDate(sat23, 8, 30), ownerId: 'dad' },
  { id: 'evt-today-2', title: '🛒 Farmers Market', start: createDate(sat23, 9, 0), end: createDate(sat23, 11, 0), ownerId: 'mom', participants: FAMILY_MEMBERS },
  { id: 'evt-today-3', title: '🏠 Home Improvement', start: createDate(sat23, 14, 0), end: createDate(sat23, 17, 0), ownerId: 'dad' },
  { id: 'evt-today-4', title: '🎂 Birthday Party - Lily', start: createDate(sat23, 15, 0), end: createDate(sat23, 18, 0), ownerId: 'alex' },
  { id: 'evt-today-5', title: '📚 Study Time', start: createDate(sat23, 10, 0), end: createDate(sat23, 12, 0), ownerId: 'emma' },
  { id: 'evt-today-6', title: '🍽️ Date Night', start: createDate(sat23, 19, 30), end: createDate(sat23, 22, 0), ownerId: 'dad', participants: [FAMILY_MEMBERS[0], FAMILY_MEMBERS[1]] },

  // === WEDNESDAY, Aug 20, 2025 ===
  { id: 'evt-wed-1', title: '💼 Work Meeting', start: createDate(wed20, 9, 0), end: createDate(wed20, 10, 30), ownerId: 'dad' },
  { id: 'evt-wed-2', title: '💻 Client Presentation', start: createDate(wed20, 14, 0), end: createDate(wed20, 15, 0), ownerId: 'mom' },
  { id: 'evt-wed-3', title: '🎨 Art Club', start: createDate(wed20, 15, 30), end: createDate(wed20, 16, 30), ownerId: 'emma' },
  { id: 'evt-wed-4', title: '⚽ Soccer Practice', start: createDate(wed20, 16, 0), end: createDate(wed20, 17, 30), ownerId: 'alex' },
  { id: 'evt-wed-5', title: '🍕 Family Pizza Night', start: createDate(wed20, 18, 30), end: createDate(wed20, 20, 0), ownerId: 'mom', participants: FAMILY_MEMBERS },

  // === THURSDAY, Aug 21, 2025 ===
  { id: 'evt-thu-1', title: '🏢 Team Meeting', start: createDate(thu21, 11, 0), end: createDate(thu21, 12, 0), ownerId: 'dad' },
  { id: 'evt-thu-2', title: '🏋️‍♀️ Gym Session', start: createDate(thu21, 17, 0), end: createDate(thu21, 18, 30), ownerId: 'mom' },
  { id: 'evt-thu-3', title: '📚 Math Tutoring', start: createDate(thu21, 16, 0), end: createDate(thu21, 17, 0), ownerId: 'emma' },
  { id: 'evt-thu-4', title: '🎵 Piano Lesson', start: createDate(thu21, 15, 30), end: createDate(thu21, 16, 30), ownerId: 'alex' },

  // === FRIDAY, Aug 22, 2025 ===
  { id: 'evt-fri-1', title: '📊 Project Review', start: createDate(fri22, 10, 0), end: createDate(fri22, 11, 30), ownerId: 'dad' },
  { id: 'evt-fri-2', title: '🧘‍♀️ Yoga Class', start: createDate(fri22, 18, 0), end: createDate(fri22, 19, 0), ownerId: 'mom' },
  { id: 'evt-fri-3', title: '👥 Sleepover at Maya\'s', start: createDate(fri22, 18, 0), end: createDate(sat23, 10, 0), ownerId: 'emma' },
  { id: 'evt-fri-4', title: '🎮 Gaming with Friends', start: createDate(fri22, 19, 0), end: createDate(fri22, 21, 0), ownerId: 'alex' },

  // === SUNDAY, Aug 24, 2025 ===
  { id: 'evt-sun-1', title: '🥾 Family Hike', start: createDate(sun24, 10, 0), end: createDate(sun24, 13, 0), ownerId: 'dad', participants: FAMILY_MEMBERS },
  { id: 'evt-sun-2', title: '🍳 Meal Prep Sunday', start: createDate(sun24, 15, 0), end: createDate(sun24, 17, 0), ownerId: 'mom' },
  { id: 'evt-sun-3', title: '📖 Reading Time', start: createDate(sun24, 16, 0), end: createDate(sun24, 17, 0), ownerId: 'emma' },
  { id: 'evt-sun-4', title: '👴👵 Visit Grandparents', start: createDate(sun24, 14, 0), end: createDate(sun24, 17, 0), ownerId: 'alex', participants: FAMILY_MEMBERS },

  // === MONDAY, Aug 25, 2025 ===
  { id: 'evt-mon-1', title: '💼 Morning Standup', start: createDate(mon25, 9, 0), end: createDate(mon25, 9, 30), ownerId: 'dad' },
  { id: 'evt-mon-2', title: '💻 Design Review', start: createDate(mon25, 14, 0), end: createDate(mon25, 15, 30), ownerId: 'mom' },
  { id: 'evt-mon-3', title: '🦷 Dentist Checkup', start: createDate(mon25, 16, 0), end: createDate(mon25, 17, 0), ownerId: 'emma' },
  { id: 'evt-mon-4', title: '🎵 Piano Practice', start: createDate(mon25, 17, 0), end: createDate(mon25, 18, 0), ownerId: 'alex' },
  { id: 'evt-mon-5', title: '🍝 Family Dinner', start: createDate(mon25, 18, 30), end: createDate(mon25, 19, 30), ownerId: 'mom', participants: FAMILY_MEMBERS },

  // === TUESDAY, Aug 26, 2025 ===
  { id: 'evt-tue-1', title: '🤝 Client Meeting', start: createDate(tue26, 10, 0), end: createDate(tue26, 11, 0), ownerId: 'dad' },
  { id: 'evt-tue-2', title: '🏃‍♀️ Running Club', start: createDate(tue26, 18, 0), end: createDate(tue26, 19, 0), ownerId: 'mom' },
  { id: 'evt-tue-3', title: '📚 Study Group', start: createDate(tue26, 16, 0), end: createDate(tue26, 17, 30), ownerId: 'emma' },
  { id: 'evt-tue-4', title: '⚽ Soccer Game', start: createDate(tue26, 17, 0), end: createDate(tue26, 18, 30), ownerId: 'alex' },
  { id: 'evt-tue-5', title: '🎬 Movie Night', start: createDate(tue26, 20, 0), end: createDate(tue26, 22, 0), ownerId: 'dad', participants: FAMILY_MEMBERS },
];

// Layout constants
export const MIN_SIDEBAR_WIDTH = 320;
export const MAX_SIDEBAR_WIDTH = 600;
export const DEFAULT_SIDEBAR_WIDTH = 384;

// Time constants
export const CALENDAR_HOURS = Array.from({ length: 18 }, (_, i) => i + 7); // 7 AM to 12 AM