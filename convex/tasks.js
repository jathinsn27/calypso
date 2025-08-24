import { mutation, query } from "./_generated/server";
import { v } from "convex/values";

export const createTask = mutation({
  args: {
    title: v.string(),
    description: v.optional(v.string()),
    assignedTo: v.id("users"),
    assignedBy: v.id("users"),
    familyId: v.string(),
    priority: v.union(v.literal("low"), v.literal("medium"), v.literal("high"), v.literal("critical")),
    category: v.union(v.literal("chore"), v.literal("homework"), v.literal("errand"), v.literal("maintenance"), v.literal("other")),
    dueDate: v.optional(v.string()),
    estimatedDuration: v.optional(v.number()), // in minutes
    points: v.optional(v.number()), // gamification points
    dependencies: v.optional(v.array(v.id("tasks"))),
    recurring: v.optional(v.boolean()),
    recurringPattern: v.optional(v.string()),
  },
  handler: async (ctx, args) => {
    const taskId = await ctx.db.insert("tasks", {
      title: args.title,
      description: args.description || "",
      assignedTo: args.assignedTo,
      assignedBy: args.assignedBy,
      familyId: args.familyId,
      priority: args.priority,
      category: args.category,
      dueDate: args.dueDate || null,
      estimatedDuration: args.estimatedDuration || null,
      points: args.points || 0,
      dependencies: args.dependencies || [],
      recurring: args.recurring || false,
      recurringPattern: args.recurringPattern || null,
      status: "pending",
      createdAt: new Date().toISOString(),
      updatedAt: new Date().toISOString(),
      startedAt: null,
      completedAt: null,
    });
    return taskId;
  },
});

export const updateTaskStatus = mutation({
  args: {
    taskId: v.id("tasks"),
    status: v.union(v.literal("pending"), v.literal("in_progress"), v.literal("completed"), v.literal("cancelled"), v.literal("delegated")),
    notes: v.optional(v.string()),
    timeSpent: v.optional(v.number()), // in minutes
  },
  handler: async (ctx, args) => {
    const updates = {
      status: args.status,
      updatedAt: new Date().toISOString(),
    };
    
    if (args.notes) {
      updates.notes = args.notes;
    }
    
    if (args.status === "in_progress" && !updates.startedAt) {
      updates.startedAt = new Date().toISOString();
    }
    
    if (args.status === "completed") {
      updates.completedAt = new Date().toISOString();
    }
    
    if (args.timeSpent) {
      updates.timeSpent = args.timeSpent;
    }
    
    await ctx.db.patch(args.taskId, updates);
  },
});

export const listUserTasks = query({
  args: {
    userId: v.id("users"),
    status: v.optional(v.union(v.literal("pending"), v.literal("in_progress"), v.literal("completed"), v.literal("cancelled"))),
    category: v.optional(v.union(v.literal("chore"), v.literal("homework"), v.literal("errand"), v.literal("maintenance"), v.literal("other"))),
  },
  handler: async (ctx, args) => {
    let query = ctx.db
      .query("tasks")
      .withIndex("by_assigned_user", (q) => q.eq("assignedTo", args.userId));
    
    if (args.status) {
      query = query.filter((q) => q.eq(q.field("status"), args.status));
    }
    
    if (args.category) {
      query = query.filter((q) => q.eq(q.field("category"), args.category));
    }
    
    return await query.collect();
  },
});

export const getFamilyTasks = query({
  args: {
    familyId: v.string(),
    status: v.optional(v.union(v.literal("pending"), v.literal("in_progress"), v.literal("completed"), v.literal("cancelled"))),
  },
  handler: async (ctx, args) => {
    let query = ctx.db
      .query("tasks")
      .withIndex("by_family", (q) => q.eq("familyId", args.familyId));
    
    if (args.status) {
      query = query.filter((q) => q.eq(q.field("status"), args.status));
    }
    
    return await query.collect();
  },
});

export const delegateTask = mutation({
  args: {
    taskId: v.id("tasks"),
    newAssignee: v.id("users"),
    reason: v.optional(v.string()),
  },
  handler: async (ctx, args) => {
    await ctx.db.patch(args.taskId, {
      assignedTo: args.newAssignee,
      status: "delegated",
      updatedAt: new Date().toISOString(),
      delegationReason: args.reason || "",
    });
  },
});

export const getTaskDependencies = query({
  args: { taskId: v.id("tasks") },
  handler: async (ctx, args) => {
    const task = await ctx.db.get(args.taskId);
    if (!task || !task.dependencies) return [];
    
    const dependencyTasks = [];
    for (const depId of task.dependencies) {
      const depTask = await ctx.db.get(depId);
      if (depTask) {
        dependencyTasks.push(depTask);
      }
    }
    
    return dependencyTasks;
  },
});

export const addTaskNote = mutation({
  args: {
    taskId: v.id("tasks"),
    note: v.string(),
    authorId: v.id("users"),
  },
  handler: async (ctx, args) => {
    await ctx.db.insert("taskNotes", {
      taskId: args.taskId,
      note: args.note,
      authorId: args.authorId,
      createdAt: new Date().toISOString(),
    });
  },
});

export const getTaskNotes = query({
  args: { taskId: v.id("tasks") },
  handler: async (ctx, args) => {
    return await ctx.db
      .query("taskNotes")
      .withIndex("by_task", (q) => q.eq("taskId", args.taskId))
      .collect();
  },
});
