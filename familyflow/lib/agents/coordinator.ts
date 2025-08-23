import { Id } from "@/convex/_generated/dataModel";

export interface CoordinationRequest {
  eventId: Id<"coordinationEvents">;
  childId: Id<"familyMembers">;
  activityId: Id<"activities">;
  changeType: "cancellation" | "delay" | "emergency";
  originalTime: string;
  newTime?: string;
  reason: string;
}

export interface CoordinationSolution {
  assignedParent: Id<"familyMembers">;
  parentName: string;
  pickupTime: string;
  estimatedArrival: string;
  alternativeOptions: Array<{
    parentId: Id<"familyMembers">;
    parentName: string;
    availability: number; // 0-100 score
  }>;
  confidence: number; // 0-100
}

export interface ParentAvailability {
  parentId: Id<"familyMembers">;
  isAvailable: boolean;
  availabilityScore: number; // 0-100
  constraints: string[];
  estimatedTravelTime: number; // minutes
  currentLocation?: { lat: number; lng: number };
}

export class FamilyFlowCoordinator {
  private activeRequests: Map<string, CoordinationRequest> = new Map();

  /**
   * Main coordination entry point
   */
  async processScheduleChange(request: CoordinationRequest): Promise<CoordinationSolution> {
    console.log("Processing schedule change:", request);
    
    // Store active request
    this.activeRequests.set(request.eventId, request);

    // Step 1: Analyze the change and its impact
    const impact = await this.analyzeImpact(request);

    // Step 2: Query all parents for availability
    const parentAvailabilities = await this.queryParentAvailability(request);

    // Step 3: Apply decision logic to find best solution
    const solution = await this.findOptimalSolution(
      request,
      parentAvailabilities,
      impact
    );

    // Step 4: Communicate solution to all parties
    await this.communicateSolution(request, solution);

    // Clean up
    this.activeRequests.delete(request.eventId);

    return solution;
  }

  /**
   * Analyze the impact of a schedule change
   */
  private async analyzeImpact(request: CoordinationRequest) {
    return {
      urgency: this.calculateUrgency(request),
      affectedSchedules: await this.getAffectedSchedules(request),
      travelRequirements: await this.calculateTravelRequirements(request),
    };
  }

  /**
   * Calculate urgency score (0-100)
   */
  private calculateUrgency(request: CoordinationRequest): number {
    const now = new Date();
    const eventTime = new Date(request.originalTime);
    const hoursUntilEvent = (eventTime.getTime() - now.getTime()) / (1000 * 60 * 60);

    if (request.changeType === "emergency") return 100;
    if (hoursUntilEvent < 0.5) return 90; // Less than 30 minutes
    if (hoursUntilEvent < 1) return 75;   // Less than 1 hour
    if (hoursUntilEvent < 2) return 50;   // Less than 2 hours
    return 25; // More than 2 hours
  }

  /**
   * Get all schedules affected by this change
   */
  private async getAffectedSchedules(request: CoordinationRequest) {
    // This would query the database for overlapping schedules
    return {
      parentSchedules: [],
      siblingActivities: [],
      conflicts: [],
    };
  }

  /**
   * Calculate travel requirements for pickup
   */
  private async calculateTravelRequirements(request: CoordinationRequest) {
    // This would integrate with mapping service
    return {
      pickupLocation: { lat: 0, lng: 0 },
      estimatedTravelTimes: new Map<Id<"familyMembers">, number>(),
    };
  }

  /**
   * Query all parents for their availability
   */
  private async queryParentAvailability(
    request: CoordinationRequest
  ): Promise<ParentAvailability[]> {
    // This would send queries to all parent agents
    const mockParentAvailabilities: ParentAvailability[] = [
      {
        parentId: "parent1" as Id<"familyMembers">,
        isAvailable: true,
        availabilityScore: 85,
        constraints: [],
        estimatedTravelTime: 15,
        currentLocation: { lat: 37.7749, lng: -122.4194 },
      },
      {
        parentId: "parent2" as Id<"familyMembers">,
        isAvailable: false,
        availabilityScore: 20,
        constraints: ["In meeting until 3:00 PM"],
        estimatedTravelTime: 25,
        currentLocation: { lat: 37.7849, lng: -122.4094 },
      },
    ];

    return mockParentAvailabilities;
  }

  /**
   * Find the optimal solution using multi-criteria decision making
   */
  private async findOptimalSolution(
    request: CoordinationRequest,
    availabilities: ParentAvailability[],
    impact: any
  ): Promise<CoordinationSolution> {
    // Sort parents by composite score
    const scoredParents = availabilities.map(avail => ({
      ...avail,
      totalScore: this.calculateParentScore(avail, impact, request),
    })).sort((a, b) => b.totalScore - a.totalScore);

    // Select best available parent
    const bestParent = scoredParents.find(p => p.isAvailable) || scoredParents[0];

    // Calculate pickup details
    const pickupTime = request.newTime || request.originalTime;
    const estimatedArrival = this.calculateArrivalTime(
      pickupTime,
      bestParent.estimatedTravelTime
    );

    return {
      assignedParent: bestParent.parentId,
      parentName: await this.getParentName(bestParent.parentId),
      pickupTime,
      estimatedArrival,
      alternativeOptions: scoredParents.slice(1, 3).map(p => ({
        parentId: p.parentId,
        parentName: "Parent Name", // Would fetch from DB
        availability: p.availabilityScore,
      })),
      confidence: bestParent.totalScore,
    };
  }

  /**
   * Calculate composite score for parent selection
   */
  private calculateParentScore(
    availability: ParentAvailability,
    impact: any,
    request: CoordinationRequest
  ): number {
    let score = availability.availabilityScore;

    // Factor in travel time (closer is better)
    const travelScore = Math.max(0, 100 - availability.estimatedTravelTime * 2);
    score = score * 0.7 + travelScore * 0.3;

    // Boost score for urgent requests if available
    if (impact.urgency > 75 && availability.isAvailable) {
      score += 10;
    }

    // Penalty for constraints
    score -= availability.constraints.length * 5;

    return Math.max(0, Math.min(100, score));
  }

  /**
   * Calculate estimated arrival time
   */
  private calculateArrivalTime(pickupTime: string, travelMinutes: number): string {
    const pickup = new Date(pickupTime);
    pickup.setMinutes(pickup.getMinutes() - travelMinutes);
    return pickup.toISOString();
  }

  /**
   * Get parent name from ID
   */
  private async getParentName(parentId: Id<"familyMembers">): Promise<string> {
    // Would query database
    return "Dad"; // Placeholder
  }

  /**
   * Communicate solution to all family members
   */
  private async communicateSolution(
    request: CoordinationRequest,
    solution: CoordinationSolution
  ): Promise<void> {
    // Notify assigned parent
    await this.notifyParent(solution.assignedParent, {
      type: "pickup_assignment",
      child: request.childId,
      activity: request.activityId,
      time: solution.pickupTime,
      location: "Activity Location", // Would get from DB
    });

    // Notify child
    await this.notifyChild(request.childId, {
      type: "pickup_confirmed",
      parentName: solution.parentName,
      time: solution.pickupTime,
    });

    // Notify other parents (optional)
    for (const alternative of solution.alternativeOptions) {
      await this.notifyParent(alternative.parentId, {
        type: "pickup_info",
        message: `${solution.parentName} will handle pickup for ${request.childId}`,
      });
    }
  }

  /**
   * Send notification to parent
   */
  private async notifyParent(parentId: Id<"familyMembers">, notification: any): Promise<void> {
    console.log(`Notifying parent ${parentId}:`, notification);
    // Would send via Convex
  }

  /**
   * Send notification to child
   */
  private async notifyChild(childId: Id<"familyMembers">, notification: any): Promise<void> {
    console.log(`Notifying child ${childId}:`, notification);
    // Would send via Convex
  }

  /**
   * Handle emergency scenarios with immediate response
   */
  async handleEmergency(
    childId: Id<"familyMembers">,
    location: { lat: number; lng: number }
  ): Promise<CoordinationSolution> {
    const emergencyRequest: CoordinationRequest = {
      eventId: `emergency_${Date.now()}` as Id<"coordinationEvents">,
      childId,
      activityId: "" as Id<"activities">,
      changeType: "emergency",
      originalTime: new Date().toISOString(),
      reason: "Emergency pickup required",
    };

    // Process with highest priority
    return this.processScheduleChange(emergencyRequest);
  }
}