import { defineSchema, defineTable } from "convex/server";
import { v } from "convex/values";

export default defineSchema({
  users: defineTable({
    username: v.string(),
    email: v.string(),
    name: v.string(),
    role: v.union(v.literal("parent"), v.literal("child")),
    familyId: v.string(),
    age: v.optional(v.number()),
    phone: v.optional(v.string()),
    location: v.optional(v.string()),
    workloadScore: v.optional(v.number()),
    preferences: v.optional(v.any()),
    createdAt: v.string(),
    updatedAt: v.string(),
  })
    .index("by_username", ["username"])
    .index("by_family", ["familyId"])
    .index("by_role", ["role"]),

  events: defineTable({
    title: v.string(),
    description: v.optional(v.string()),
    startTime: v.string(),
    endTime: v.string(),
    userId: v.id("users"),
    familyId: v.string(),
    location: v.optional(v.string()),
    priority: v.union(v.literal("low"), v.literal("medium"), v.literal("high"), v.literal("critical")),
    type: v.union(v.literal("work"), v.literal("personal"), v.literal("family"), v.literal("emergency")),
    attendees: v.array(v.id("users")),
    recurring: v.boolean(),
    recurringPattern: v.optional(v.string()),
    createdAt: v.string(),
    updatedAt: v.string(),
    status: v.union(v.literal("scheduled"), v.literal("in_progress"), v.literal("completed"), v.literal("cancelled")),
  })
    .index("by_family_date", ["familyId", "startTime", "endTime"])
    .index("by_user_date", ["userId", "startTime", "endTime"])
    .index("by_type", ["type"])
    .index("by_priority", ["priority"]),

  tasks: defineTable({
    title: v.string(),
    description: v.optional(v.string()),
    assignedTo: v.id("users"),
    assignedBy: v.id("users"),
    familyId: v.string(),
    priority: v.union(v.literal("low"), v.literal("medium"), v.literal("high"), v.literal("critical")),
    category: v.union(v.literal("chore"), v.literal("homework"), v.literal("errand"), v.literal("maintenance"), v.literal("other")),
    dueDate: v.optional(v.string()),
    estimatedDuration: v.optional(v.number()),
    points: v.optional(v.number()),
    dependencies: v.array(v.id("tasks")),
    recurring: v.boolean(),
    recurringPattern: v.optional(v.string()),
    status: v.union(v.literal("pending"), v.literal("in_progress"), v.literal("completed"), v.literal("cancelled"), v.literal("delegated")),
    createdAt: v.string(),
    updatedAt: v.string(),
    startedAt: v.optional(v.string()),
    completedAt: v.optional(v.string()),
    timeSpent: v.optional(v.number()),
    notes: v.optional(v.string()),
    delegationReason: v.optional(v.string()),
  })
    .index("by_assigned_user", ["assignedTo"])
    .index("by_family", ["familyId"])
    .index("by_status", ["status"])
    .index("by_category", ["category"])
    .index("by_priority", ["priority"]),

  notifications: defineTable({
    recipientId: v.id("users"),
    senderId: v.id("users"),
    familyId: v.string(),
    title: v.string(),
    message: v.string(),
    type: v.union(v.literal("task"), v.literal("event"), v.literal("emergency"), v.literal("reminder"), v.literal("system")),
    priority: v.union(v.literal("low"), v.literal("medium"), v.literal("high"), v.literal("critical")),
    actionable: v.boolean(),
    buttons: v.array(v.object({
      label: v.string(),
      action: v.string(),
      value: v.optional(v.any()),
    })),
    relatedEntityId: v.optional(v.string()),
    relatedEntityType: v.optional(v.string()),
    expiresAt: v.optional(v.string()),
    status: v.union(v.literal("unread"), v.literal("read"), v.literal("responded")),
    createdAt: v.string(),
    updatedAt: v.string(),
    readAt: v.optional(v.string()),
    respondedAt: v.optional(v.string()),
    response: v.optional(v.string()),
  })
    .index("by_recipient", ["recipientId", "status"])
    .index("by_family", ["familyId", "priority"])
    .index("by_type", ["type"])
    .index("by_priority", ["priority"]),

  authTokens: defineTable({
    userId: v.id("users"),
    familyId: v.string(),
    role: v.union(v.literal("parent"), v.literal("child")),
    tokenHash: v.string(),
    issuedAt: v.string(),
    expiresAt: v.string(),
    isActive: v.boolean(),
    revokedAt: v.optional(v.string()),
    expiredAt: v.optional(v.string()),
  })
    .index("by_token_hash", ["tokenHash"])
    .index("by_user", ["userId"])
    .index("by_family", ["familyId"]),

  taskNotes: defineTable({
    taskId: v.id("tasks"),
    note: v.string(),
    authorId: v.id("users"),
    createdAt: v.string(),
  })
    .index("by_task", ["taskId"])
    .index("by_author", ["authorId"]),

  locationLogs: defineTable({
    userId: v.id("users"),
    location: v.string(),
    timestamp: v.string(),
  })
    .index("by_user", ["userId"])
    .index("by_timestamp", ["timestamp"]),

  familyMetrics: defineTable({
    familyId: v.string(),
    date: v.string(),
    totalTasksCompleted: v.number(),
    totalPointsEarned: v.number(),
    averageWorkloadScore: v.number(),
    emergencyEvents: v.number(),
    conflictsResolved: v.number(),
    createdAt: v.string(),
  })
    .index("by_family_date", ["familyId", "date"])
    .index("by_date", ["date"]),
});
