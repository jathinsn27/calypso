import { mutation, query } from "./_generated/server";
import { v } from "convex/values";

// User schema and types
export const createUser = mutation({
  args: {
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
  },
  handler: async (ctx, args) => {
    const userId = await ctx.db.insert("users", {
      username: args.username,
      email: args.email,
      name: args.name,
      role: args.role,
      familyId: args.familyId,
      age: args.age || null,
      phone: args.phone || null,
      location: args.location || null,
      workloadScore: args.workloadScore || 0,
      preferences: args.preferences || {},
      createdAt: new Date().toISOString(),
      updatedAt: new Date().toISOString(),
    });
    return userId;
  },
});

export const getUserByUsername = query({
  args: { username: v.string() },
  handler: async (ctx, args) => {
    return await ctx.db
      .query("users")
      .withIndex("by_username", (q) => q.eq("username", args.username))
      .first();
  },
});

export const getUserById = query({
  args: { userId: v.id("users") },
  handler: async (ctx, args) => {
    return await ctx.db.get(args.userId);
  },
});

export const listFamilyMembers = query({
  args: { familyId: v.string() },
  handler: async (ctx, args) => {
    return await ctx.db
      .query("users")
      .withIndex("by_family", (q) => q.eq("familyId", args.familyId))
      .collect();
  },
});

export const updateUserLocation = mutation({
  args: {
    userId: v.id("users"),
    location: v.string(),
    timestamp: v.string(),
  },
  handler: async (ctx, args) => {
    await ctx.db.patch(args.userId, {
      location: args.location,
      updatedAt: new Date().toISOString(),
    });
    
    // Log location update
    await ctx.db.insert("locationLogs", {
      userId: args.userId,
      location: args.location,
      timestamp: args.timestamp,
    });
  },
});

export const updateWorkloadScore = mutation({
  args: {
    userId: v.id("users"),
    score: v.number(),
  },
  handler: async (ctx, args) => {
    await ctx.db.patch(args.userId, {
      workloadScore: args.score,
      updatedAt: new Date().toISOString(),
    });
  },
});
