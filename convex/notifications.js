import { mutation, query } from "./_generated/server";
import { v } from "convex/values";

export const createNotification = mutation({
  args: {
    recipientId: v.id("users"),
    senderId: v.id("users"),
    familyId: v.string(),
    title: v.string(),
    message: v.string(),
    type: v.union(v.literal("task"), v.literal("event"), v.literal("emergency"), v.literal("reminder"), v.literal("system")),
    priority: v.union(v.literal("low"), v.literal("medium"), v.literal("high"), v.literal("critical")),
    actionable: v.boolean(),
    buttons: v.optional(v.array(v.object({
      label: v.string(),
      action: v.string(),
      value: v.optional(v.any()),
    }))),
    relatedEntityId: v.optional(v.string()), // ID of related task, event, etc.
    relatedEntityType: v.optional(v.string()), // "task", "event", etc.
    expiresAt: v.optional(v.string()),
  },
  handler: async (ctx, args) => {
    const notificationId = await ctx.db.insert("notifications", {
      recipientId: args.recipientId,
      senderId: args.senderId,
      familyId: args.familyId,
      title: args.title,
      message: args.message,
      type: args.type,
      priority: args.priority,
      actionable: args.actionable,
      buttons: args.buttons || [],
      relatedEntityId: args.relatedEntityId || null,
      relatedEntityType: args.relatedEntityType || null,
      expiresAt: args.expiresAt || null,
      status: "unread",
      createdAt: new Date().toISOString(),
      updatedAt: new Date().toISOString(),
      readAt: null,
      respondedAt: null,
      response: null,
    });
    return notificationId;
  },
});

export const getUserNotifications = query({
  args: {
    userId: v.id("users"),
    status: v.optional(v.union(v.literal("unread"), v.literal("read"), v.literal("responded"))),
    type: v.optional(v.union(v.literal("task"), v.literal("event"), v.literal("emergency"), v.literal("reminder"), v.literal("system"))),
    limit: v.optional(v.number()),
  },
  handler: async (ctx, args) => {
    let query = ctx.db
      .query("notifications")
      .withIndex("by_recipient", (q) => q.eq("recipientId", args.userId));
    
    if (args.status) {
      query = query.filter((q) => q.eq(q.field("status"), args.status));
    }
    
    if (args.type) {
      query = query.filter((q) => q.eq(q.field("type"), args.type));
    }
    
    query = query.order("desc");
    
    if (args.limit) {
      query = query.take(args.limit);
    }
    
    return await query.collect();
  },
});

export const getFamilyNotifications = query({
  args: {
    familyId: v.string(),
    priority: v.optional(v.union(v.literal("high"), v.literal("critical"))),
    limit: v.optional(v.number()),
  },
  handler: async (ctx, args) => {
    let query = ctx.db
      .query("notifications")
      .withIndex("by_family", (q) => q.eq("familyId", args.familyId));
    
    if (args.priority) {
      query = query.filter((q) => q.eq(q.field("priority"), args.priority));
    }
    
    query = query.order("desc");
    
    if (args.limit) {
      query = query.take(args.limit);
    }
    
    return await query.collect();
  },
});

export const markNotificationRead = mutation({
  args: { notificationId: v.id("notifications") },
  handler: async (ctx, args) => {
    await ctx.db.patch(args.notificationId, {
      status: "read",
      readAt: new Date().toISOString(),
      updatedAt: new Date().toISOString(),
    });
  },
});

export const respondToNotification = mutation({
  args: {
    notificationId: v.id("notifications"),
    response: v.string(),
    responseValue: v.optional(v.any()),
  },
  handler: async (ctx, args) => {
    await ctx.db.patch(args.notificationId, {
      status: "responded",
      response: args.response,
      responseValue: args.responseValue || null,
      respondedAt: new Date().toISOString(),
      updatedAt: new Date().toISOString(),
    });
  },
});

export const createBulkNotifications = mutation({
  args: {
    notifications: v.array(v.object({
      recipientId: v.id("users"),
      senderId: v.id("users"),
      familyId: v.string(),
      title: v.string(),
      message: v.string(),
      type: v.union(v.literal("task"), v.literal("event"), v.literal("emergency"), v.literal("reminder"), v.literal("system")),
      priority: v.union(v.literal("low"), v.literal("medium"), v.literal("high"), v.literal("critical")),
      actionable: v.boolean(),
      buttons: v.optional(v.array(v.object({
        label: v.string(),
        action: v.string(),
        value: v.optional(v.any()),
      }))),
      relatedEntityId: v.optional(v.string()),
      relatedEntityType: v.optional(v.string()),
    })),
  },
  handler: async (ctx, args) => {
    const notificationIds = [];
    for (const notification of args.notifications) {
      const notificationId = await ctx.db.insert("notifications", {
        ...notification,
        buttons: notification.buttons || [],
        relatedEntityId: notification.relatedEntityId || null,
        relatedEntityType: notification.relatedEntityType || null,
        expiresAt: null,
        status: "unread",
        createdAt: new Date().toISOString(),
        updatedAt: new Date().toISOString(),
        readAt: null,
        respondedAt: null,
        response: null,
      });
      notificationIds.push(notificationId);
    }
    return notificationIds;
  },
});

export const deleteNotification = mutation({
  args: { notificationId: v.id("notifications") },
  handler: async (ctx, args) => {
    await ctx.db.delete(args.notificationId);
  },
});

export const getUnreadCount = query({
  args: { userId: v.id("users") },
  handler: async (ctx, args) => {
    const unreadNotifications = await ctx.db
      .query("notifications")
      .withIndex("by_recipient", (q) => q.eq("recipientId", args.userId))
      .filter((q) => q.eq(q.field("status"), "unread"))
      .collect();
    
    return unreadNotifications.length;
  },
});
