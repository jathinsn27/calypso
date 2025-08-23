import { v } from "convex/values";
import { mutation, query } from "./_generated/server";
import { Doc, Id } from "./_generated/dataModel";

// Create a coordination event
export const createCoordinationEvent = mutation({
  args: {
    type: v.union(
      v.literal("schedule_change"),
      v.literal("pickup_request"),
      v.literal("availability_check"),
      v.literal("coordination_complete")
    ),
    triggeredBy: v.id("familyMembers"),
    affectedActivity: v.optional(v.id("activities")),
    details: v.object({
      originalSchedule: v.optional(v.any()),
      newSchedule: v.optional(v.any()),
      reason: v.optional(v.string()),
      proposedSolution: v.optional(v.any()),
    }),
  },
  handler: async (ctx, args) => {
    const eventId = await ctx.db.insert("coordinationEvents", {
      ...args,
      status: "pending",
      timestamp: Date.now(),
    });
    return eventId;
  },
});

// Get pending coordination events
export const getPendingEvents = query({
  args: {},
  handler: async (ctx) => {
    return await ctx.db
      .query("coordinationEvents")
      .withIndex("by_status", (q) => q.eq("status", "pending"))
      .order("desc")
      .collect();
  },
});

// Update coordination event status
export const updateEventStatus = mutation({
  args: {
    eventId: v.id("coordinationEvents"),
    status: v.union(v.literal("pending"), v.literal("processing"), v.literal("resolved"), v.literal("failed")),
    resolution: v.optional(v.object({
      assignedParent: v.id("familyMembers"),
      pickupTime: v.string(),
      confirmed: v.boolean(),
      notes: v.optional(v.string()),
    })),
  },
  handler: async (ctx, args) => {
    await ctx.db.patch(args.eventId, {
      status: args.status,
      resolution: args.resolution,
    });
  },
});

// Send agent message
export const sendAgentMessage = mutation({
  args: {
    fromAgent: v.string(),
    toAgent: v.string(),
    messageType: v.union(
      v.literal("status_update"),
      v.literal("availability_query"),
      v.literal("solution_proposal"),
      v.literal("confirmation"),
      v.literal("alert")
    ),
    content: v.string(),
    metadata: v.optional(v.any()),
  },
  handler: async (ctx, args) => {
    const messageId = await ctx.db.insert("agentMessages", {
      ...args,
      processed: false,
      timestamp: Date.now(),
    });
    return messageId;
  },
});

// Get unprocessed messages for an agent
export const getUnprocessedMessages = query({
  args: {
    agentId: v.string(),
  },
  handler: async (ctx, args) => {
    const messages = await ctx.db
      .query("agentMessages")
      .withIndex("by_processed", (q) => q.eq("processed", false))
      .order("desc")
      .collect();

    return messages.filter(msg => msg.toAgent === args.agentId);
  },
});

// Mark message as processed
export const markMessageProcessed = mutation({
  args: {
    messageId: v.id("agentMessages"),
  },
  handler: async (ctx, args) => {
    await ctx.db.patch(args.messageId, {
      processed: true,
    });
  },
});

// Get coordination history
export const getCoordinationHistory = query({
  args: {
    limit: v.optional(v.number()),
  },
  handler: async (ctx, args) => {
    const limit = args.limit || 50;
    return await ctx.db
      .query("coordinationEvents")
      .withIndex("by_timestamp")
      .order("desc")
      .take(limit);
  },
});

// Check parent availability
export const checkParentAvailability = query({
  args: {
    parentId: v.id("familyMembers"),
    startTime: v.string(),
    endTime: v.string(),
  },
  handler: async (ctx, args) => {
    const schedules = await ctx.db
      .query("parentSchedules")
      .withIndex("by_parent", (q) => q.eq("parentId", args.parentId))
      .collect();

    const requestStart = new Date(args.startTime);
    const requestEnd = new Date(args.endTime);

    // Check for conflicts
    const conflicts = schedules.filter(schedule => {
      const scheduleStart = new Date(schedule.startTime);
      const scheduleEnd = new Date(schedule.endTime);
      
      return (
        (scheduleStart <= requestEnd && scheduleEnd >= requestStart) ||
        (requestStart <= scheduleEnd && requestEnd >= scheduleStart)
      );
    });

    // Calculate availability score
    let availabilityScore = 100;
    conflicts.forEach(conflict => {
      if (conflict.priority === 5) availabilityScore -= 40;
      else if (conflict.priority >= 3) availabilityScore -= 25;
      else availabilityScore -= 10;
      
      if (conflict.canInterrupt) availabilityScore += 15;
    });

    return {
      isAvailable: conflicts.length === 0 || availabilityScore >= 60,
      availabilityScore: Math.max(0, Math.min(100, availabilityScore)),
      conflicts,
    };
  },
});