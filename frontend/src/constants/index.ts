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
    id: 'fm1',
    name: 'Sarah',
    avatarUrl: 'https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=150&h=150&fit=crop&crop=faces',
    color: 'violet',
  },
  {
    id: 'fm2',
    name: 'John',
    avatarUrl: 'https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=150&h=150&fit=crop&crop=faces',
    color: 'sky',
  },
  {
    id: 'fm3',
    name: 'Emily',
    avatarUrl: 'https://images.unsplash.com/photo-1438761681033-6461ffad8d80?w=150&h=150&fit=crop&crop=faces',
    color: 'green',
  },
  {
    id: 'fm4',
    name: 'Max',
    avatarUrl: 'https://images.unsplash.com/photo-1547425260-76bcadfb4f2c?w=150&h=150&fit=crop&crop=faces',
    color: 'amber',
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
  // === WEDNESDAY, Aug 20, 2025 ===
  { id: 'evt-wed-1', title: 'Q3 Project Kick-off', start: createDate(wed20, 9, 0), end: createDate(wed20, 10, 30), ownerId: 'fm1' },
  { id: 'evt-wed-2', title: 'Client Call: Acme Corp', start: createDate(wed20, 14, 0), end: createDate(wed20, 15, 0), ownerId: 'fm1' },
  { id: 'evt-wed-3', title: 'Dev Team Sync', start: createDate(wed20, 10, 0), end: createDate(wed20, 11, 0), ownerId: 'fm2' },
  { id: 'evt-wed-4', title: 'Focus: API Integration', start: createDate(wed20, 13, 0), end: createDate(wed20, 16, 0), ownerId: 'fm2' },
  { id: 'evt-wed-5', title: 'Campus Tour', start: createDate(wed20, 11, 0), end: createDate(wed20, 12, 30), ownerId: 'fm3' },
  { id: 'evt-wed-6', title: 'School Orientation', start: createDate(wed20, 9, 0), end: createDate(wed20, 11, 0), ownerId: 'fm4' },
  { id: 'evt-wed-7', title: 'Book Club', start: createDate(wed20, 19, 0), end: createDate(wed20, 20, 30), ownerId: 'fm3' },

  // === THURSDAY, Aug 21, 2025 ===
  { id: 'evt-thu-1', title: 'Marketing Sync', start: createDate(thu21, 11, 0), end: createDate(thu21, 12, 0), ownerId: 'fm1' },
  { id: 'evt-thu-2', title: 'Code Review Session', start: createDate(thu21, 15, 0), end: createDate(thu21, 16, 30), ownerId: 'fm2' },
  { id: 'evt-thu-3', title: 'CHEM101 Lab', start: createDate(thu21, 13, 0), end: createDate(thu21, 15, 0), ownerId: 'fm3' },
  { id: 'evt-thu-4', title: 'Soccer Practice', start: createDate(thu21, 16, 30), end: createDate(thu21, 18, 0), ownerId: 'fm4' },

  // === FRIDAY, Aug 22, 2025 ===
  { id: 'evt-fri-1', title: 'Design Handoff', start: createDate(fri22, 10, 0), end: createDate(fri22, 11, 30), ownerId: 'fm1' },
  { id: 'evt-fri-2', title: 'Team Lunch', start: createDate(fri22, 12, 30), end: createDate(fri22, 14, 0), ownerId: 'fm1', participants: [FAMILY_MEMBERS[0], FAMILY_MEMBERS[1]] },
  { id: 'evt-fri-3', title: 'Sprint Planning', start: createDate(fri22, 9, 0), end: createDate(fri22, 10, 0), ownerId: 'fm2' },
  { id: 'evt-fri-4', title: 'Movie Night with friends', start: createDate(fri22, 19, 0), end: createDate(fri22, 21, 30), ownerId: 'fm3' },
  { id: 'evt-fri-5', title: 'Art Class', start: createDate(fri22, 15, 0), end: createDate(fri22, 16, 30), ownerId: 'fm4' },

  // === SATURDAY, Aug 23, 2025 ===
  { id: 'evt-sat-1', title: 'Farmers Market', start: createDate(sat23, 10, 0), end: createDate(sat23, 11, 30), ownerId: 'fm1', participants: FAMILY_MEMBERS },
  { id: 'evt-sat-2', title: 'Gym Session', start: createDate(sat23, 12, 0), end: createDate(sat23, 13, 30), ownerId: 'fm2' },
  { id: 'evt-sat-3', title: 'Study Group for Midterms', start: createDate(sat23, 14, 0), end: createDate(sat23, 17, 0), ownerId: 'fm3' },
  { id: 'evt-sat-4', title: 'Leo\'s Birthday Party', start: createDate(sat23, 15, 0), end: createDate(sat23, 18, 0), ownerId: 'fm4' },
  { id: 'evt-sat-5', title: 'Date Night', start: createDate(sat23, 20, 0), end: createDate(sat23, 22, 0), ownerId: 'fm1', participants: [FAMILY_MEMBERS[0], FAMILY_MEMBERS[1]] },

  // === SUNDAY, Aug 24, 2025 ===
  { id: 'evt-sun-1', title: 'Family Hike', start: createDate(sun24, 9, 30), end: createDate(sun24, 12, 0), ownerId: 'fm2', participants: FAMILY_MEMBERS },
  { id: 'evt-sun-2', title: 'Meal Prep', start: createDate(sun24, 16, 0), end: createDate(sun24, 18, 0), ownerId: 'fm1' },
  { id: 'evt-sun-3', title: 'Finish Reading Assignment', start: createDate(sun24, 15, 0), end: createDate(sun24, 17, 0), ownerId: 'fm3' },
  { id: 'evt-sun-4', title: 'Visit Grandparents', start: createDate(sun24, 14, 0), end: createDate(sun24, 17, 0), ownerId: 'fm4', participants: FAMILY_MEMBERS },

  // === MONDAY, Aug 25, 2025 ===
  { id: 'evt-mon-1', title: 'Weekly Standup', start: createDate(mon25, 9, 0), end: createDate(mon25, 9, 30), ownerId: 'fm1' },
  { id: 'evt-mon-2', title: 'Focus: Wireframes', start: createDate(mon25, 10, 0), end: createDate(mon25, 12, 30), ownerId: 'fm1' },
  { id: 'evt-mon-3', title: 'Dentist Appointment', start: createDate(mon25, 15, 0), end: createDate(mon25, 15, 45), ownerId: 'fm2' },
  { id: 'evt-mon-4', title: 'LIT-301 Seminar', start: createDate(mon25, 11, 0), end: createDate(mon25, 13, 0), ownerId: 'fm3' },
  { id: 'evt-mon-5', title: 'Piano Lesson', start: createDate(mon25, 17, 0), end: createDate(mon25, 18, 0), ownerId: 'fm4' },

  // === TUESDAY, Aug 26, 2025 ===
  { id: 'evt-tue-1', title: '1-on-1 with Manager', start: createDate(tue26, 14, 30), end: createDate(tue26, 15, 0), ownerId: 'fm1' },
  { id: 'evt-tue-2', title: 'Yoga Class', start: createDate(tue26, 18, 30), end: createDate(tue26, 19, 30), ownerId: 'fm1' },
  { id: 'evt-tue-3', title: 'Pair Programming Session', start: createDate(tue26, 10, 0), end: createDate(tue26, 12, 0), ownerId: 'fm2' },
  { id: 'evt-tue-4', title: 'Office Hours', start: createDate(tue26, 15, 0), end: createDate(tue26, 16, 0), ownerId: 'fm3' },
  { id: 'evt-tue-5', title: 'Library visit', start: createDate(tue26, 16, 0), end: createDate(tue26, 17, 30), ownerId: 'fm4' },
];

// Layout constants
export const MIN_SIDEBAR_WIDTH = 320;
export const MAX_SIDEBAR_WIDTH = 600;
export const DEFAULT_SIDEBAR_WIDTH = 384;

// Time constants
export const CALENDAR_HOURS = Array.from({ length: 18 }, (_, i) => i + 7); // 7 AM to 12 AM