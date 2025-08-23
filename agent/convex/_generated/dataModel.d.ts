// Placeholder types for Convex data model
// These will be auto-generated when you run `npx convex dev`

export type Id<T extends string> = string & { __tableName: T };

export interface Doc {
  _id: Id<any>;
  _creationTime: number;
}