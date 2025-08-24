/**
 * Multi-Agent Family Coordination System - Main Entry Point
 * Exports all components for easy integration with Calypso application
 */

// Core System
export { AgentSystem } from './AgentSystem';
export { CalypsoIntegration } from './integration/CalypsoIntegration';

// Orchestrator
export { FamilyFlowOrchestrator } from './orchestrator/FamilyFlowOrchestrator';
export { GeminiPrompts } from './orchestrator/prompts/gemini-prompts';

// Agents
export { BaseAgent } from './agents/base/BaseAgent';
export { MomAgent } from './agents/parents/MomAgent';
export { DadAgent } from './agents/parents/DadAgent';
export { EmmaAgent } from './agents/children/EmmaAgent';
export { AlexAgent } from './agents/children/AlexAgent';

// Notifications
export { NotificationManager } from './notifications/NotificationManager';
export { NotificationTemplates } from './notifications/templates/NotificationTemplates';

// Analytics
export { FamilyMetrics } from './analytics/FamilyMetrics';

// Testing and Demo
export { AgentSystemDemo, createAgentDemo } from './test/AgentSystemDemo';

// Types
export * from './types/AgentTypes';

// Utility functions for easy integration
export const createFamilyCoordinationSystem = async (familyMembers: any[], config: any = {}) => {
  const agentSystem = new AgentSystem(config);
  const integration = new CalypsoIntegration(agentSystem, config);
  
  await integration.initialize(familyMembers);
  
  return {
    agentSystem,
    integration,
    
    // Easy-to-use API
    async assignTask(taskData: any) {
      return await agentSystem.assignTask(taskData);
    },
    
    async handleEmergency(emergency: any) {
      return await agentSystem.handleEmergency(emergency);
    },
    
    async processChatMessage(message: string, calendars: any[], date: Date) {
      return await integration.processChatMessage(message, calendars, date);
    },
    
    getFamilyStatus() {
      return integration.getFamilyStatus();
    },
    
    getAnalytics() {
      return agentSystem.getFamilyAnalytics();
    },
    
    cleanup() {
      integration.cleanup();
    }
  };
};

// Export types for TypeScript users
import { 
  Agent, 
  Task, 
  DecisionResult, 
  TaskNotification, 
  FamilyAnalytics 
} from './types/AgentTypes';
import { AgentSystem } from './AgentSystem';
import { CalypsoIntegration } from './integration/CalypsoIntegration';
import { createAgentDemo } from './test/AgentSystemDemo';

export type {
  Agent,
  Task, 
  DecisionResult,
  TaskNotification,
  FamilyAnalytics
};

// Default export for simple usage
export default {
  AgentSystem,
  CalypsoIntegration,
  createFamilyCoordinationSystem,
  createAgentDemo
};