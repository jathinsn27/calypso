import { Id } from "@/convex/_generated/dataModel";

export interface ChildAgentConfig {
  childId: Id<"familyMembers">;
  name: string;
}

export interface ActivityStatus {
  activityId: Id<"activities">;
  status: "scheduled" | "cancelled" | "delayed" | "completed";
  reason?: string;
  newTime?: string;
}

export class ChildAgent {
  private childId: Id<"familyMembers">;
  private name: string;

  constructor(config: ChildAgentConfig) {
    this.childId = config.childId;
    this.name = config.name;
  }

  /**
   * Process natural language input from child
   */
  async processInput(input: string): Promise<ActivityStatus | null> {
    const lowerInput = input.toLowerCase();
    
    // Detect cancellation patterns
    const cancellationPatterns = [
      /(?:soccer|practice|class|lesson|activity) (?:is |was |got )?cancel/i,
      /cancel(?:l)?ed (?:soccer|practice|class|lesson|activity)/i,
      /no (?:soccer|practice|class|lesson|activity) today/i,
    ];

    // Detect delay patterns
    const delayPatterns = [
      /(?:soccer|practice|class|lesson|activity) (?:is |was |got )?delay/i,
      /running late/i,
      /(?:starts|starting) (?:at|in) (\d{1,2}(?::\d{2})?)/i,
    ];

    // Check for cancellation
    if (cancellationPatterns.some(pattern => pattern.test(input))) {
      return {
        activityId: await this.getCurrentActivity(),
        status: "cancelled",
        reason: this.extractReason(input),
      };
    }

    // Check for delay
    const delayMatch = input.match(/(?:starts|starting) (?:at|in) (\d{1,2}(?::\d{2})?)/i);
    if (delayPatterns.some(pattern => pattern.test(input)) || delayMatch) {
      return {
        activityId: await this.getCurrentActivity(),
        status: "delayed",
        reason: this.extractReason(input),
        newTime: delayMatch ? delayMatch[1] : undefined,
      };
    }

    // Check for completion
    if (/(?:done|finished|over|ended)/i.test(input)) {
      return {
        activityId: await this.getCurrentActivity(),
        status: "completed",
      };
    }

    return null;
  }

  /**
   * Extract reason from input text
   */
  private extractReason(input: string): string {
    const reasonPatterns = [
      /because (.+)/i,
      /due to (.+)/i,
      /reason:? (.+)/i,
    ];

    for (const pattern of reasonPatterns) {
      const match = input.match(pattern);
      if (match) {
        return match[1].trim();
      }
    }

    return "No specific reason provided";
  }

  /**
   * Get current or next scheduled activity for the child
   */
  private async getCurrentActivity(): Promise<Id<"activities">> {
    // This would query the database for the child's current/next activity
    // For now, returning a placeholder
    return "" as Id<"activities">;
  }

  /**
   * Send status update to coordinator
   */
  async sendStatusUpdate(status: ActivityStatus): Promise<void> {
    const message = {
      fromAgent: `child_agent_${this.childId}`,
      toAgent: "coordinator",
      messageType: "status_update" as const,
      content: `Activity ${status.activityId} is now ${status.status}. ${status.reason || ""}`,
      metadata: {
        childId: this.childId,
        activityStatus: status,
      },
      processed: false,
      timestamp: Date.now(),
    };

    // This would send the message to the coordinator via Convex
    console.log("Sending status update:", message);
  }

  /**
   * Handle voice input (future enhancement)
   */
  async handleVoiceInput(audioData: ArrayBuffer): Promise<string> {
    // This would integrate with speech-to-text service
    // For now, returning placeholder
    return "Voice input processing not yet implemented";
  }

  /**
   * Get child-friendly confirmation message
   */
  generateConfirmationMessage(status: ActivityStatus, solution?: any): string {
    const messages = {
      cancelled: `Got it! Your activity is cancelled. ${solution ? `${solution.parentName} will pick you up at ${solution.time}.` : "We're finding someone to pick you up."}`,
      delayed: `Okay! Your activity is delayed. ${solution ? `New pickup time is ${solution.time}.` : "We're updating the pickup time."}`,
      completed: `Great job! ${solution ? `${solution.parentName} is on the way to pick you up.` : "Someone will pick you up soon."}`,
      scheduled: "Your activity is still on schedule.",
    };

    return messages[status.status] || "Update received. We're working on it!";
  }
}