import { defineSchema, defineTable } from "convex/server";
import { v } from "convex/values";

export default defineSchema({
  // Family members (parents and children)
  familyMembers: defineTable({
    name: v.string(),
    role: v.union(v.literal("parent"), v.literal("child")),
    email: v.optional(v.string()),
    phone: v.optional(v.string()),
    preferences: v.object({
      notificationMethod: v.union(v.literal("email"), v.literal("sms"), v.literal("app")),
      defaultPickupLocation: v.optional(v.string()),
      emergencyContact: v.optional(v.boolean()),
    }),
    currentLocation: v.optional(v.object({
      lat: v.number(),
      lng: v.number(),
      timestamp: v.number(),
    })),
  })
    .index("by_role", ["role"]),

  // Activities and schedules
  activities: defineTable({
    childId: v.id("familyMembers"),
    name: v.string(),
    type: v.string(), // soccer, music, school, etc.
    location: v.object({
      name: v.string(),
      address: v.string(),
      lat: v.optional(v.number()),
      lng: v.optional(v.number()),
    }),
    schedule: v.object({
      dayOfWeek: v.optional(v.array(v.number())), // 0-6 for Sunday-Saturday
      startTime: v.string(), // HH:MM format
      endTime: v.string(),
      date: v.optional(v.string()), // For one-time events
      recurring: v.boolean(),
    }),
    status: v.union(v.literal("scheduled"), v.literal("cancelled"), v.literal("delayed"), v.literal("completed")),
    assignedPickup: v.optional(v.id("familyMembers")),
  })
    .index("by_child", ["childId"])
    .index("by_status", ["status"]),

  // Parent availability and schedules
  parentSchedules: defineTable({
    parentId: v.id("familyMembers"),
    title: v.string(),
    startTime: v.string(), // ISO datetime
    endTime: v.string(),
    type: v.union(v.literal("work"), v.literal("meeting"), v.literal("personal"), v.literal("available")),
    location: v.optional(v.string()),
    canInterrupt: v.boolean(),
    priority: v.number(), // 1-5, 5 being highest
  })
    .index("by_parent", ["parentId"])
    .index("by_time", ["startTime", "endTime"]),

  // Coordination events and history
  coordinationEvents: defineTable({
    type: v.union(
      v.literal("schedule_change"),
      v.literal("pickup_request"),
      v.literal("availability_check"),
      v.literal("coordination_complete")
    ),
    triggeredBy: v.id("familyMembers"),
    affectedActivity: v.optional(v.id("activities")),
    status: v.union(v.literal("pending"), v.literal("processing"), v.literal("resolved"), v.literal("failed")),
    details: v.object({
      originalSchedule: v.optional(v.any()),
      newSchedule: v.optional(v.any()),
      reason: v.optional(v.string()),
      proposedSolution: v.optional(v.any()),
    }),
    resolution: v.optional(v.object({
      assignedParent: v.id("familyMembers"),
      pickupTime: v.string(),
      confirmed: v.boolean(),
      notes: v.optional(v.string()),
    })),
    timestamp: v.number(),
  })
    .index("by_status", ["status"])
    .index("by_timestamp", ["timestamp"]),

  // Communication messages between agents
  agentMessages: defineTable({
    fromAgent: v.string(), // "child_agent", "coordinator", "parent_agent_mom", etc.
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
    processed: v.boolean(),
    timestamp: v.number(),
  })
    .index("by_processed", ["processed"])
    .index("by_timestamp", ["timestamp"]),

  // Family rules and preferences
  familyRules: defineTable({
    name: v.string(),
    description: v.string(),
    type: v.union(v.literal("pickup"), v.literal("schedule"), v.literal("emergency")),
    conditions: v.any(), // JSON object with rule conditions
    actions: v.any(), // JSON object with rule actions
    priority: v.number(),
    enabled: v.boolean(),
  })
    .index("by_type", ["type"])
    .index("by_enabled", ["enabled"]),

  // Notifications
  notifications: defineTable({
    recipientId: v.id("familyMembers"),
    type: v.union(v.literal("schedule_change"), v.literal("pickup_assignment"), v.literal("emergency"), v.literal("reminder")),
    title: v.string(),
    message: v.string(),
    priority: v.union(v.literal("low"), v.literal("normal"), v.literal("high"), v.literal("urgent")),
    read: v.boolean(),
    actionRequired: v.boolean(),
    actionUrl: v.optional(v.string()),
    timestamp: v.number(),
  })
    .index("by_recipient", ["recipientId", "read"])
    .index("by_timestamp", ["timestamp"]),
});