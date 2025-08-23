/**
 * Family Data Types
 * 
 * TypeScript interfaces for family members, activities, and relationships.
 */

export enum WorkSchedule {
  STANDARD_9_5 = "9-5_weekdays",
  FLEXIBLE = "flexible",
  WORK_FROM_HOME = "work_from_home",
  SHIFT_WORK = "shift_work",
  CUSTOM = "custom"
}

export enum PickupPreference {
  AFTER_WORK = "after_work",
  ANYTIME = "anytime",
  LIMITED = "limited",
  EMERGENCY_ONLY = "emergency_only"
}

export interface Activity {
  name: string;
  day: string;
  time: string;
  location: string;
  duration: string;
  cancellation_probability: number;
  emergency_contact: string;
}

export interface Child {
  name: string;
  age: number;
  activities: Activity[];
  preferred_pickup_parent: string | null;
  special_needs: string | null;
  emergency_contact: string;
}

export interface Parent {
  name: string;
  work_schedule: WorkSchedule;
  pickup_preference: PickupPreference;
  work_location: string;
  availability_score: number;
}

export interface FamilyPreferences {
  coordination_time_limit: number;
  prefer_child_preferences: boolean;
  optimize_travel_time: boolean;
  emergency_response_time: number;
}

export interface Family {
  family_id: string;
  family_name: string;
  setup_date: string;
  parents: Parent[];
  children: Child[];
  preferences: FamilyPreferences;
  progressive_scenarios: Record<string, ProgressiveScenario>;
}

export interface ProgressiveScenario {
  name: string;
  description: string;
  complexity: "Basic" | "Moderate" | "Complex";
  week: string;
  setup: {
    type: string;
    child_index?: number;
    activity_index?: number;
    children_involved?: number[];
    crisis_type?: string;
    scenarios?: string[];
  };
}

export interface FamilySetupData {
  parent1Name: string;
  parent1WorkSchedule: WorkSchedule;
  parent1PickupPref: PickupPreference;
  parent1WorkLocation: string;
  parent2Name: string;
  parent2WorkSchedule: WorkSchedule;
  parent2PickupPref: PickupPreference;
  parent2WorkLocation: string;
  numChildren: number;
  children: Partial<Child>[];
  currentChild: number;
}
