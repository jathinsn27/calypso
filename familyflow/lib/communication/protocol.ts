import { Id } from "@/convex/_generated/dataModel";

/**
 * Message types for inter-agent communication
 */
export enum MessageType {
  // Child -> Coordinator
  STATUS_UPDATE = "status_update",
  EMERGENCY_ALERT = "emergency_alert",
  LOCATION_UPDATE = "location_update",

  // Coordinator -> Parents
  AVAILABILITY_QUERY = "availability_query",
  PICKUP_ASSIGNMENT = "pickup_assignment",
  SCHEDULE_UPDATE = "schedule_update",

  // Parents -> Coordinator
  AVAILABILITY_RESPONSE = "availability_response",
  ASSIGNMENT_CONFIRMATION = "assignment_confirmation",
  CONSTRAINT_UPDATE = "constraint_update",

  // Coordinator -> Child
  SOLUTION_NOTIFICATION = "solution_notification",
  STATUS_ACKNOWLEDGMENT = "status_acknowledgment",

  // System-wide
  BROADCAST_ALERT = "broadcast_alert",
  SYNC_REQUEST = "sync_request",
}

/**
 * Base message structure
 */
export interface Message<T = any> {
  id: string;
  fromAgent: string;
  toAgent: string | string[]; // Can be broadcast to multiple agents
  type: MessageType;
  priority: "low" | "normal" | "high" | "urgent";
  timestamp: number;
  payload: T;
  requiresAck: boolean;
  expiresAt?: number;
}

/**
 * Message payloads for different message types
 */
export interface StatusUpdatePayload {
  childId: Id<"familyMembers">;
  activityId: Id<"activities">;
  previousStatus: string;
  newStatus: string;
  reason?: string;
  location?: { lat: number; lng: number };
}

export interface AvailabilityQueryPayload {
  requestId: string;
  childId: Id<"familyMembers">;
  activityId: Id<"activities">;
  pickupTime: string;
  pickupLocation: {
    name: string;
    address: string;
    lat: number;
    lng: number;
  };
  urgency: number;
  alternativeWindows?: string[];
}

export interface AvailabilityResponsePayload {
  requestId: string;
  parentId: Id<"familyMembers">;
  isAvailable: boolean;
  availabilityScore: number;
  constraints: string[];
  estimatedArrival: string;
  conditions?: string[];
}

export interface PickupAssignmentPayload {
  assignmentId: string;
  parentId: Id<"familyMembers">;
  childId: Id<"familyMembers">;
  activityId: Id<"activities">;
  pickupTime: string;
  pickupLocation: {
    name: string;
    address: string;
    lat: number;
    lng: number;
  };
  instructions?: string;
  contactInfo?: {
    phone: string;
    alternatePhone?: string;
  };
}

/**
 * Communication Protocol Manager
 */
export class CommunicationProtocol {
  private messageQueue: Map<string, Message> = new Map();
  private acknowledgments: Map<string, boolean> = new Map();
  private handlers: Map<MessageType, ((message: Message) => Promise<void>)[]> = new Map();

  /**
   * Send a message through the protocol
   */
  async sendMessage<T>(message: Message<T>): Promise<void> {
    // Validate message
    this.validateMessage(message);

    // Add to queue
    this.messageQueue.set(message.id, message);

    // Route message based on priority
    if (message.priority === "urgent") {
      await this.sendImmediate(message);
    } else {
      await this.queueForDelivery(message);
    }

    // Track acknowledgment if required
    if (message.requiresAck) {
      this.trackAcknowledgment(message);
    }
  }

  /**
   * Register a handler for a specific message type
   */
  registerHandler(
    type: MessageType,
    handler: (message: Message) => Promise<void>
  ): void {
    if (!this.handlers.has(type)) {
      this.handlers.set(type, []);
    }
    this.handlers.get(type)!.push(handler);
  }

  /**
   * Process incoming message
   */
  async processMessage(message: Message): Promise<void> {
    console.log(`Processing message ${message.id} of type ${message.type}`);

    // Get handlers for this message type
    const handlers = this.handlers.get(message.type) || [];

    // Execute all handlers
    await Promise.all(handlers.map(handler => handler(message)));

    // Send acknowledgment if required
    if (message.requiresAck) {
      await this.sendAcknowledgment(message);
    }
  }

  /**
   * Validate message structure
   */
  private validateMessage(message: Message): void {
    if (!message.id || !message.fromAgent || !message.toAgent) {
      throw new Error("Invalid message structure: missing required fields");
    }

    if (!Object.values(MessageType).includes(message.type)) {
      throw new Error(`Invalid message type: ${message.type}`);
    }

    // Check expiration
    if (message.expiresAt && message.expiresAt < Date.now()) {
      throw new Error("Message has already expired");
    }
  }

  /**
   * Send message immediately (for urgent messages)
   */
  private async sendImmediate(message: Message): Promise<void> {
    console.log(`Sending urgent message ${message.id} immediately`);
    
    // In production, this would use WebSocket or push notification
    // For now, simulate immediate delivery
    await this.deliverMessage(message);
  }

  /**
   * Queue message for batch delivery
   */
  private async queueForDelivery(message: Message): Promise<void> {
    console.log(`Queueing message ${message.id} for delivery`);
    
    // In production, this would batch messages for efficiency
    // For now, deliver after short delay
    setTimeout(() => this.deliverMessage(message), 100);
  }

  /**
   * Actually deliver the message to recipient(s)
   */
  private async deliverMessage(message: Message): Promise<void> {
    const recipients = Array.isArray(message.toAgent) 
      ? message.toAgent 
      : [message.toAgent];

    for (const recipient of recipients) {
      console.log(`Delivering message ${message.id} to ${recipient}`);
      // This would integrate with Convex real-time updates
      // For now, just log delivery
    }

    // Remove from queue after delivery
    this.messageQueue.delete(message.id);
  }

  /**
   * Track acknowledgment requirement
   */
  private trackAcknowledgment(message: Message): void {
    this.acknowledgments.set(message.id, false);

    // Set timeout for acknowledgment
    setTimeout(() => {
      if (!this.acknowledgments.get(message.id)) {
        console.warn(`No acknowledgment received for message ${message.id}`);
        // Could trigger retry or escalation here
      }
    }, 30000); // 30 second timeout
  }

  /**
   * Send acknowledgment for a message
   */
  private async sendAcknowledgment(message: Message): Promise<void> {
    const ackMessage: Message = {
      id: `ack_${message.id}`,
      fromAgent: message.toAgent as string,
      toAgent: message.fromAgent,
      type: MessageType.STATUS_ACKNOWLEDGMENT,
      priority: "normal",
      timestamp: Date.now(),
      payload: {
        originalMessageId: message.id,
        status: "received",
      },
      requiresAck: false,
    };

    await this.sendMessage(ackMessage);
  }

  /**
   * Handle received acknowledgment
   */
  handleAcknowledgment(originalMessageId: string): void {
    this.acknowledgments.set(originalMessageId, true);
    console.log(`Acknowledgment received for message ${originalMessageId}`);
  }

  /**
   * Get message queue status
   */
  getQueueStatus(): {
    pending: number;
    awaitingAck: number;
  } {
    const awaitingAck = Array.from(this.acknowledgments.values())
      .filter(acked => !acked).length;

    return {
      pending: this.messageQueue.size,
      awaitingAck,
    };
  }

  /**
   * Clear expired messages from queue
   */
  cleanupExpiredMessages(): void {
    const now = Date.now();
    const expiredMessages: string[] = [];

    this.messageQueue.forEach((message, id) => {
      if (message.expiresAt && message.expiresAt < now) {
        expiredMessages.push(id);
      }
    });

    expiredMessages.forEach(id => {
      this.messageQueue.delete(id);
      console.log(`Removed expired message ${id}`);
    });
  }
}

/**
 * Message builder utility
 */
export class MessageBuilder {
  static createStatusUpdate(
    fromChild: Id<"familyMembers">,
    payload: StatusUpdatePayload
  ): Message<StatusUpdatePayload> {
    return {
      id: `msg_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`,
      fromAgent: `child_${fromChild}`,
      toAgent: "coordinator",
      type: MessageType.STATUS_UPDATE,
      priority: payload.newStatus === "cancelled" ? "high" : "normal",
      timestamp: Date.now(),
      payload,
      requiresAck: true,
    };
  }

  static createAvailabilityQuery(
    parentIds: Id<"familyMembers">[],
    payload: AvailabilityQueryPayload
  ): Message<AvailabilityQueryPayload> {
    return {
      id: `query_${payload.requestId}`,
      fromAgent: "coordinator",
      toAgent: parentIds.map(id => `parent_${id}`),
      type: MessageType.AVAILABILITY_QUERY,
      priority: payload.urgency > 75 ? "urgent" : "high",
      timestamp: Date.now(),
      payload,
      requiresAck: true,
      expiresAt: Date.now() + 5 * 60 * 1000, // 5 minute expiry
    };
  }

  static createPickupAssignment(
    parentId: Id<"familyMembers">,
    payload: PickupAssignmentPayload
  ): Message<PickupAssignmentPayload> {
    return {
      id: `assignment_${payload.assignmentId}`,
      fromAgent: "coordinator",
      toAgent: `parent_${parentId}`,
      type: MessageType.PICKUP_ASSIGNMENT,
      priority: "high",
      timestamp: Date.now(),
      payload,
      requiresAck: true,
    };
  }
}