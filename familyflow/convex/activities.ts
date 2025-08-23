import { v } from "convex/values";
import { mutation, query } from "./_generated/server";
import { Doc, Id } from "./_generated/dataModel";

// Create a new activity
export const createActivity = mutation({
  args: {
    childId: v.id("familyMembers"),
    name: v.string(),
    type: v.string(),
    location: v.object({
      name: v.string(),
      address: v.string(),
      lat: v.optional(v.number()),
      lng: v.optional(v.number()),
    }),
    schedule: v.object({
      dayOfWeek: v.optional(v.array(v.number())),
      startTime: v.string(),
      endTime: v.string(),
      date: v.optional(v.string()),
      recurring: v.boolean(),
    }),
  },
  handler: async (ctx, args) => {
    const activityId = await ctx.db.insert("activities", {
      ...args,
      status: "scheduled",
      assignedPickup: undefined,
    });
    return activityId;
  },
});

// Get activities for a child
export const getChildActivities = query({
  args: {
    childId: v.id("familyMembers"),
  },
  handler: async (ctx, args) => {
    return await ctx.db
      .query("activities")
      .withIndex("by_child", (q) => q.eq("childId", args.childId))
      .collect();
  },
});

// Update activity status
export const updateActivityStatus = mutation({
  args: {
    activityId: v.id("activities"),
    status: v.union(v.literal("scheduled"), v.literal("cancelled"), v.literal("delayed"), v.literal("completed")),
    reason: v.optional(v.string()),
  },
  handler: async (ctx, args) => {
    await ctx.db.patch(args.activityId, {
      status: args.status,
    });

    // Create a coordination event for status changes
    if (args.status === "cancelled" || args.status === "delayed") {
      const activity = await ctx.db.get(args.activityId);
      if (activity) {
        await ctx.db.insert("coordinationEvents", {
          type: "schedule_change",
          triggeredBy: activity.childId,
          affectedActivity: args.activityId,
          status: "pending",
          details: {
            originalSchedule: {
              startTime: activity.schedule.startTime,
              endTime: activity.schedule.endTime,
            },
            reason: args.reason,
          },
          timestamp: Date.now(),
        });
      }
    }
  },
});

// Get today's activities
export const getTodayActivities = query({
  args: {},
  handler: async (ctx) => {
    const today = new Date();
    const dayOfWeek = today.getDay();
    
    const activities = await ctx.db
      .query("activities")
      .withIndex("by_status", (q) => q.eq("status", "scheduled"))
      .collect();

    // Filter for today's activities
    return activities.filter(activity => {
      if (activity.schedule.recurring && activity.schedule.dayOfWeek) {
        return activity.schedule.dayOfWeek.includes(dayOfWeek);
      }
      if (activity.schedule.date) {
        const activityDate = new Date(activity.schedule.date);
        return (
          activityDate.getDate() === today.getDate() &&
          activityDate.getMonth() === today.getMonth() &&
          activityDate.getFullYear() === today.getFullYear()
        );
      }
      return false;
    });
  },
});

// Assign pickup to parent
export const assignPickup = mutation({
  args: {
    activityId: v.id("activities"),
    parentId: v.id("familyMembers"),
  },
  handler: async (ctx, args) => {
    await ctx.db.patch(args.activityId, {
      assignedPickup: args.parentId,
    });
  },
});

// Get upcoming activities needing pickup assignment
export const getUnassignedPickups = query({
  args: {},
  handler: async (ctx) => {
    const activities = await ctx.db
      .query("activities")
      .withIndex("by_status", (q) => q.eq("status", "scheduled"))
      .collect();

    return activities.filter(activity => !activity.assignedPickup);
  },
});