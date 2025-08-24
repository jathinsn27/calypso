import { mutation, query } from "./_generated/server";
import { v } from "convex/values";
import { ConvexError } from "convex/values";

export const generateAuthToken = mutation({
  args: {
    userId: v.id("users"),
    familyId: v.string(),
    role: v.union(v.literal("parent"), v.literal("child")),
  },
  handler: async (ctx, args) => {
    // In a real implementation, you would use a proper JWT library
    // For now, we'll create a simple token structure
    const tokenData = {
      userId: args.userId,
      familyId: args.familyId,
      role: args.role,
      issuedAt: new Date().toISOString(),
      expiresAt: new Date(Date.now() + 24 * 60 * 60 * 1000).toISOString(), // 24 hours
    };
    
    // Store token in database for validation
    const tokenId = await ctx.db.insert("authTokens", {
      userId: args.userId,
      familyId: args.familyId,
      role: args.role,
      tokenHash: `token_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`,
      issuedAt: tokenData.issuedAt,
      expiresAt: tokenData.expiresAt,
      isActive: true,
    });
    
    return {
      tokenId,
      token: tokenData,
    };
  },
});

export const validateAuthToken = query({
  args: { tokenHash: v.string() },
  handler: async (ctx, args) => {
    const token = await ctx.db
      .query("authTokens")
      .withIndex("by_token_hash", (q) => q.eq("tokenHash", args.tokenHash))
      .first();
    
    if (!token || !token.isActive) {
      return null;
    }
    
    // Check if token is expired
    if (new Date() > new Date(token.expiresAt)) {
      return null;
    }
    
    // Get user details
    const user = await ctx.db.get(token.userId);
    if (!user) {
      return null;
    }
    
    return {
      userId: token.userId,
      familyId: token.familyId,
      role: token.role,
      user: user,
    };
  },
});

export const revokeAuthToken = mutation({
  args: { tokenHash: v.string() },
  handler: async (ctx, args) => {
    const token = await ctx.db
      .query("authTokens")
      .withIndex("by_token_hash", (q) => q.eq("tokenHash", args.tokenHash))
      .first();
    
    if (token) {
      await ctx.db.patch(token._id, {
        isActive: false,
        revokedAt: new Date().toISOString(),
      });
    }
  },
});

export const revokeAllUserTokens = mutation({
  args: { userId: v.id("users") },
  handler: async (ctx, args) => {
    const tokens = await ctx.db
      .query("authTokens")
      .withIndex("by_user", (q) => q.eq("userId", args.userId))
      .filter((q) => q.eq(q.field("isActive"), true))
      .collect();
    
    for (const token of tokens) {
      await ctx.db.patch(token._id, {
        isActive: false,
        revokedAt: new Date().toISOString(),
      });
    }
  },
});

export const getUserActiveTokens = query({
  args: { userId: v.id("users") },
  handler: async (ctx, args) => {
    return await ctx.db
      .query("authTokens")
      .withIndex("by_user", (q) => q.eq("userId", args.userId))
      .filter((q) => q.eq(q.field("isActive"), true))
      .collect();
  },
});

export const cleanupExpiredTokens = mutation({
  handler: async (ctx) => {
    const expiredTokens = await ctx.db
      .query("authTokens")
      .filter((q) => q.lt(q.field("expiresAt"), new Date().toISOString()))
      .collect();
    
    for (const token of expiredTokens) {
      await ctx.db.patch(token._id, {
        isActive: false,
        expiredAt: new Date().toISOString(),
      });
    }
    
    return expiredTokens.length;
  },
});
