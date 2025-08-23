import { v } from "convex/values";
import { mutation, query } from "./_generated/server";
import { Doc, Id } from "./_generated/dataModel";

// Create a new family member
export const createFamilyMember = mutation({
  args: {
    name: v.string(),
    role: v.union(v.literal("parent"), v.literal("child")),
    email: v.optional(v.string()),
    phone: v.optional(v.string()),
    preferences: v.object({
      notificationMethod: v.union(v.literal("email"), v.literal("sms"), v.literal("app")),
      defaultPickupLocation: v.optional(v.string()),
      emergencyContact: v.optional(v.boolean()),
    }),
  },
  handler: async (ctx, args) => {
    const memberId = await ctx.db.insert("familyMembers", {
      ...args,
      currentLocation: undefined,
    });
    return memberId;
  },
});

// Get all family members
export const getFamilyMembers = query({
  args: {},
  handler: async (ctx) => {
    return await ctx.db.query("familyMembers").collect();
  },
});

// Get family members by role
export const getFamilyMembersByRole = query({
  args: {
    role: v.union(v.literal("parent"), v.literal("child")),
  },
  handler: async (ctx, args) => {
    return await ctx.db
      .query("familyMembers")
      .withIndex("by_role", (q) => q.eq("role", args.role))
      .collect();
  },
});

// Update family member location
export const updateMemberLocation = mutation({
  args: {
    memberId: v.id("familyMembers"),
    location: v.object({
      lat: v.number(),
      lng: v.number(),
      timestamp: v.number(),
    }),
  },
  handler: async (ctx, args) => {
    await ctx.db.patch(args.memberId, {
      currentLocation: args.location,
    });
  },
});

// Get family member by ID
export const getFamilyMember = query({
  args: {
    memberId: v.id("familyMembers"),
  },
  handler: async (ctx, args) => {
    return await ctx.db.get(args.memberId);
  },
});

// Update family member preferences
export const updateMemberPreferences = mutation({
  args: {
    memberId: v.id("familyMembers"),
    preferences: v.object({
      notificationMethod: v.union(v.literal("email"), v.literal("sms"), v.literal("app")),
      defaultPickupLocation: v.optional(v.string()),
      emergencyContact: v.optional(v.boolean()),
    }),
  },
  handler: async (ctx, args) => {
    await ctx.db.patch(args.memberId, {
      preferences: args.preferences,
    });
  },
});