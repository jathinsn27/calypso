import { Id } from "@/convex/_generated/dataModel";

export interface ParentAgentConfig {
  parentId: Id<"familyMembers">;
  name: string;
  preferences: {
    maxDrivingDistance: number; // km
    preferredNotificationTime: number; // minutes before event
    workHourStart: string; // HH:MM
    workHourEnd: string; // HH:MM
  };
}

export interface AvailabilityQuery {
  requestId: string;
  pickupTime: string;
  pickupLocation: {
    name: string;
    lat: number;
    lng: number;
  };
  childName: string;
  urgency: number; // 0-100
}

export interface AvailabilityResponse {
  parentId: Id<"familyMembers">;
  isAvailable: boolean;
  availabilityScore: number; // 0-100
  constraints: string[];
  estimatedTravelTime: number;
  canReschedule?: {
    conflictingEvent: string;
    rescheduleOptions: string[];
  };
  alternativeSuggestions?: string[];
}

export interface CalendarEvent {
  id: string;
  title: string;
  startTime: Date;
  endTime: Date;
  location?: string;
  type: "work" | "meeting" | "personal" | "available";
  canInterrupt: boolean;
  priority: number; // 1-5
}

export class ParentAgent {
  private parentId: Id<"familyMembers">;
  private name: string;
  private preferences: ParentAgentConfig["preferences"];
  private calendar: CalendarEvent[] = [];
  private currentLocation: { lat: number; lng: number } | null = null;

  constructor(config: ParentAgentConfig) {
    this.parentId = config.parentId;
    this.name = config.name;
    this.preferences = config.preferences;
  }

  /**
   * Process availability query from coordinator
   */
  async checkAvailability(query: AvailabilityQuery): Promise<AvailabilityResponse> {
    console.log(`${this.name} checking availability for:`, query);

    // Get current time and requested pickup time
    const now = new Date();
    const pickupTime = new Date(query.pickupTime);

    // Check calendar conflicts
    const conflicts = this.checkCalendarConflicts(pickupTime);

    // Calculate travel time
    const travelTime = await this.estimateTravelTime(query.pickupLocation);

    // Calculate availability score
    const availabilityScore = this.calculateAvailabilityScore(
      query,
      conflicts,
      travelTime
    );

    // Determine if available
    const isAvailable = this.determineAvailability(
      availabilityScore,
      conflicts,
      query.urgency
    );

    // Build response
    const response: AvailabilityResponse = {
      parentId: this.parentId,
      isAvailable,
      availabilityScore,
      constraints: this.identifyConstraints(conflicts, travelTime),
      estimatedTravelTime: travelTime,
    };

    // Add rescheduling options if there's a conflict
    if (conflicts.length > 0 && conflicts[0].canInterrupt) {
      response.canReschedule = {
        conflictingEvent: conflicts[0].title,
        rescheduleOptions: this.generateRescheduleOptions(conflicts[0]),
      };
    }

    // Add alternative suggestions
    if (!isAvailable && query.urgency < 75) {
      response.alternativeSuggestions = this.generateAlternatives(query);
    }

    return response;
  }

  /**
   * Check for calendar conflicts
   */
  private checkCalendarConflicts(pickupTime: Date): CalendarEvent[] {
    const bufferTime = 30; // minutes
    const pickupStart = new Date(pickupTime.getTime() - bufferTime * 60000);
    const pickupEnd = new Date(pickupTime.getTime() + bufferTime * 60000);

    return this.calendar.filter(event => {
      return (
        (event.startTime <= pickupEnd && event.endTime >= pickupStart) ||
        (pickupStart <= event.endTime && pickupEnd >= event.startTime)
      );
    });
  }

  /**
   * Estimate travel time to pickup location
   */
  private async estimateTravelTime(
    destination: { lat: number; lng: number }
  ): Promise<number> {
    if (!this.currentLocation) {
      // If location unknown, use default estimate
      return 20; // minutes
    }

    // Calculate distance (simplified - would use real routing API)
    const distance = this.calculateDistance(
      this.currentLocation,
      destination
    );

    // Estimate time based on average speed (40 km/h in city)
    const timeMinutes = (distance / 40) * 60;

    // Add buffer for parking, walking, etc.
    return Math.ceil(timeMinutes + 5);
  }

  /**
   * Calculate distance between two points (Haversine formula)
   */
  private calculateDistance(
    point1: { lat: number; lng: number },
    point2: { lat: number; lng: number }
  ): number {
    const R = 6371; // Earth's radius in km
    const dLat = this.toRad(point2.lat - point1.lat);
    const dLng = this.toRad(point2.lng - point1.lng);
    const a =
      Math.sin(dLat / 2) * Math.sin(dLat / 2) +
      Math.cos(this.toRad(point1.lat)) *
        Math.cos(this.toRad(point2.lat)) *
        Math.sin(dLng / 2) *
        Math.sin(dLng / 2);
    const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
    return R * c;
  }

  private toRad(value: number): number {
    return (value * Math.PI) / 180;
  }

  /**
   * Calculate availability score
   */
  private calculateAvailabilityScore(
    query: AvailabilityQuery,
    conflicts: CalendarEvent[],
    travelTime: number
  ): number {
    let score = 100;

    // Deduct for conflicts
    conflicts.forEach(conflict => {
      if (conflict.priority === 5) score -= 50; // High priority conflict
      else if (conflict.priority >= 3) score -= 30;
      else score -= 15;

      // Bonus if meeting can be interrupted
      if (conflict.canInterrupt) score += 10;
    });

    // Deduct for travel time
    if (travelTime > 30) score -= 20;
    else if (travelTime > 20) score -= 10;
    else if (travelTime > 15) score -= 5;

    // Deduct if during work hours
    const pickupTime = new Date(query.pickupTime);
    if (this.isDuringWorkHours(pickupTime)) {
      score -= 15;
    }

    // Boost for emergency
    if (query.urgency > 80) {
      score += 20;
    }

    return Math.max(0, Math.min(100, score));
  }

  /**
   * Check if time is during work hours
   */
  private isDuringWorkHours(time: Date): boolean {
    const hours = time.getHours();
    const minutes = time.getMinutes();
    const timeString = `${hours.toString().padStart(2, "0")}:${minutes
      .toString()
      .padStart(2, "0")}`;

    return (
      timeString >= this.preferences.workHourStart &&
      timeString <= this.preferences.workHourEnd &&
      time.getDay() >= 1 &&
      time.getDay() <= 5 // Monday to Friday
    );
  }

  /**
   * Determine final availability
   */
  private determineAvailability(
    score: number,
    conflicts: CalendarEvent[],
    urgency: number
  ): boolean {
    // Emergency override
    if (urgency >= 90) return true;

    // No conflicts and good score
    if (conflicts.length === 0 && score >= 60) return true;

    // Has conflicts but can interrupt and good score
    if (
      conflicts.length > 0 &&
      conflicts.every(c => c.canInterrupt) &&
      score >= 70
    ) {
      return true;
    }

    // Default threshold
    return score >= 80;
  }

  /**
   * Identify constraints for response
   */
  private identifyConstraints(
    conflicts: CalendarEvent[],
    travelTime: number
  ): string[] {
    const constraints: string[] = [];

    conflicts.forEach(conflict => {
      constraints.push(`In ${conflict.title} until ${conflict.endTime.toLocaleTimeString()}`);
    });

    if (travelTime > 20) {
      constraints.push(`${travelTime} minutes away from pickup location`);
    }

    if (this.isDuringWorkHours(new Date())) {
      constraints.push("Currently during work hours");
    }

    return constraints;
  }

  /**
   * Generate reschedule options for conflicting events
   */
  private generateRescheduleOptions(conflict: CalendarEvent): string[] {
    const options: string[] = [];

    if (conflict.canInterrupt) {
      options.push(`Can leave ${conflict.title} early`);
      options.push(`Can dial in remotely for remainder of ${conflict.title}`);
    }

    options.push(`Reschedule ${conflict.title} to later today`);
    options.push(`Delegate ${conflict.title} to colleague`);

    return options;
  }

  /**
   * Generate alternative suggestions
   */
  private generateAlternatives(query: AvailabilityQuery): string[] {
    return [
      "Can arrange carpool with another parent",
      "Can pick up 30 minutes later if activity allows waiting",
      "Can arrange for after-school care until available",
      "Partner might be available with schedule adjustment",
    ];
  }

  /**
   * Update calendar from external source
   */
  async syncCalendar(events: CalendarEvent[]): Promise<void> {
    this.calendar = events.sort((a, b) => a.startTime.getTime() - b.startTime.getTime());
    console.log(`${this.name}'s calendar synced with ${events.length} events`);
  }

  /**
   * Update current location
   */
  updateLocation(location: { lat: number; lng: number }): void {
    this.currentLocation = location;
    console.log(`${this.name}'s location updated:`, location);
  }

  /**
   * Accept pickup assignment
   */
  async acceptPickupAssignment(
    childId: Id<"familyMembers">,
    pickupTime: string,
    location: string
  ): Promise<void> {
    // Add to calendar
    const pickupEvent: CalendarEvent = {
      id: `pickup_${Date.now()}`,
      title: `Pick up child`,
      startTime: new Date(pickupTime),
      endTime: new Date(new Date(pickupTime).getTime() + 30 * 60000),
      location,
      type: "personal",
      canInterrupt: false,
      priority: 5,
    };

    this.calendar.push(pickupEvent);

    // Send confirmation
    console.log(`${this.name} accepted pickup assignment for ${pickupTime}`);
  }
}