import { mutation, query } from "./_generated/server";
import { v } from "convex/values";

export const createEvent = mutation({
  args: {
    title: v.string(),
    description: v.optional(v.string()),
    startTime: v.string(),
    endTime: v.string(),
    userId: v.id("users"),
    familyId: v.string(),
    location: v.optional(v.string()),
    priority: v.union(v.literal("low"), v.literal("medium"), v.literal("high"), v.literal("critical")),
    type: v.union(v.literal("work"), v.literal("personal"), v.literal("family"), v.literal("emergency")),
    attendees: v.optional(v.array(v.id("users"))),
    recurring: v.optional(v.boolean()),
    recurringPattern: v.optional(v.string()),
  },
  handler: async (ctx, args) => {
    const eventId = await ctx.db.insert("events", {
      title: args.title,
      description: args.description || "",
      startTime: args.startTime,
      endTime: args.endTime,
      userId: args.userId,
      familyId: args.familyId,
      location: args.location || null,
      priority: args.priority,
      type: args.type,
      attendees: args.attendees || [],
      recurring: args.recurring || false,
      recurringPattern: args.recurringPattern || null,
      createdAt: new Date().toISOString(),
      updatedAt: new Date().toISOString(),
      status: "scheduled",
    });
    return eventId;
  },
});

export const updateEvent = mutation({
  args: {
    eventId: v.id("events"),
    updates: v.object({
      title: v.optional(v.string()),
      description: v.optional(v.string()),
      startTime: v.optional(v.string()),
      endTime: v.optional(v.string()),
      location: v.optional(v.string()),
      priority: v.optional(v.union(v.literal("low"), v.literal("medium"), v.literal("high"), v.literal("critical"))),
      type: v.optional(v.union(v.literal("work"), v.literal("personal"), v.literal("family"), v.literal("emergency"))),
      attendees: v.optional(v.array(v.id("users"))),
      status: v.optional(v.union(v.literal("scheduled"), v.literal("in_progress"), v.literal("completed"), v.literal("cancelled"))),
    }),
  },
  handler: async (ctx, args) => {
    await ctx.db.patch(args.eventId, {
      ...args.updates,
      updatedAt: new Date().toISOString(),
    });
  },
});

export const getFamilySchedule = query({
  args: {
    familyId: v.string(),
    startDate: v.string(),
    endDate: v.string(),
  },
  handler: async (ctx, args) => {
    const startDate = new Date(args.startDate);
    const endDate = new Date(args.endDate);
    
    return await ctx.db
      .query("events")
      .withIndex("by_family_date", (q) => 
        q.eq("familyId", args.familyId)
         .gte("startTime", startDate.toISOString())
         .lte("endTime", endDate.toISOString())
      )
      .collect();
  },
});

export const getUserSchedule = query({
  args: {
    userId: v.id("users"),
    startDate: v.string(),
    endDate: v.string(),
  },
  handler: async (ctx, args) => {
    const startDate = new Date(args.startDate);
    const endDate = new Date(args.endDate);
    
    return await ctx.db
      .query("events")
      .withIndex("by_user_date", (q) => 
        q.eq("userId", args.userId)
         .gte("startTime", startDate.toISOString())
         .lte("endTime", endDate.toISOString())
      )
      .collect();
  },
});

export const getConflictingEvents = query({
  args: {
    familyId: v.string(),
    startTime: v.string(),
    endTime: v.string(),
    excludeEventId: v.optional(v.id("events")),
  },
  handler: async (ctx, args) => {
    const startTime = new Date(args.startTime);
    const endTime = new Date(args.endTime);
    
    let query = ctx.db
      .query("events")
      .withIndex("by_family_date", (q) => 
        q.eq("familyId", args.familyId)
         .gte("startTime", startTime.toISOString())
         .lte("endTime", endTime.toISOString())
      );
    
    if (args.excludeEventId) {
      query = query.filter((q) => q.neq(q.field("_id"), args.excludeEventId));
    }
    
    return await query.collect();
  },
});

export const deleteEvent = mutation({
  args: { eventId: v.id("events") },
  handler: async (ctx, args) => {
    await ctx.db.delete(args.eventId);
  },
});
