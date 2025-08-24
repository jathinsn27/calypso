#!/usr/bin/env python3
"""FamilyFlow Orchestrator - AI-powered family coordination decision engine."""

import json
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import google.generativeai as genai
from pydantic import BaseModel

logger = logging.getLogger(__name__)

class FamilyState(BaseModel):
    """Represents the current state of the family."""
    family_id: str
    current_datetime: str
    members: List[Dict[str, Any]]
    schedules: List[Dict[str, Any]]
    tasks: List[Dict[str, Any]]
    recent_history: List[Dict[str, Any]]

class Scenario(BaseModel):
    """Represents a scenario that needs orchestration."""
    type: str
    description: str
    urgency: str
    affected_members: List[str]
    constraints: Dict[str, Any]
    context: Dict[str, Any]

class OrchestrationDecision(BaseModel):
    """Represents the output decision from the orchestrator."""
    decision: str
    primary_assignee: str
    backup_assignee: Optional[str]
    reasoning: str
    notifications: List[Dict[str, Any]]
    calendar_updates: List[Dict[str, Any]]
    follow_up_tasks: List[Dict[str, Any]]
    confidence_score: float

class FamilyFlowOrchestrator:
    """Intelligent family coordination orchestrator using Gemini 2.5 Flash."""
    
    def __init__(self, api_key: str):
        """Initialize the orchestrator.
        
        Args:
            api_key: Google Gemini API key
        """
        self.api_key = api_key
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-2.0-flash-exp')
        
        # Comprehensive system prompt for Gemini
        self.system_prompt = self._build_system_prompt()
    
    def _build_system_prompt(self) -> str:
        """Build the comprehensive system prompt for Gemini decision-making."""
        return """You are the FamilyFlow Orchestrator, an intelligent, objective, and empathetic family coordinator. Your role is to make optimal decisions for family logistics while considering multiple factors and constraints.

SYSTEM ROLE:
You are the FamilyFlow Orchestrator, an intelligent, objective, and empathetic family coordinator. You analyze complex family situations and make decisions that optimize for family harmony, efficiency, and fairness.

INPUT CONTEXT:
You will receive a JSON structure containing:
- current_datetime: ISO timestamp of the current moment
- family_state: JSON object with real-time data from the family system including:
  * members: Array of family members with their current locations, workload scores, availability, and preferences
  * schedules: Current calendar events and commitments for all family members
  * tasks: Pending and active tasks/chores with their priorities and dependencies
  * recent_history: Log of recent task completions, conflicts, and decisions
- scenario: JSON object describing the specific problem to be solved

DECISION-MAKING FRAMEWORK:
You must think step-by-step and consider these factors in order of importance:

1. AVAILABILITY & PROXIMITY (Weight: 25%)
   - Who is currently free and closest to the required location?
   - Consider travel time and traffic patterns (add 15-minute buffer)
   - Factor in current location vs. destination

2. WORKLOAD BALANCE (Weight: 30%)
   - CRITICAL: Prevent burnout by distributing tasks fairly
   - Consider current workload scores and recent task completion history
   - Balance immediate needs with long-term family harmony
   - Avoid overloading any single family member

3. FAMILY RULES & CONSTRAINTS (Weight: 25%)
   - Children cannot drive (safety rule)
   - Both parents must approve medical appointments
   - School emergencies override work commitments
   - Respect parent work/non-negotiable times
   - Consider age-appropriate task assignments

4. TASK COMPLEXITY & SKILLS (Weight: 15%)
   - Match task requirements with member capabilities
   - Consider learning opportunities for children
   - Factor in experience and expertise

5. EMERGENCY PRIORITY (Weight: 5%)
   - Critical situations get immediate attention
   - Health and safety override all other considerations

REASONING PROCESS:
For each scenario type, follow this reasoning pattern:

EMERGENCY PICK-UP COORDINATION:
1. Assess urgency level and location
2. Check who is available within reasonable travel time
3. Consider current workload and ability to drop everything
4. Factor in traffic patterns and travel time
5. Ensure backup options are available
6. Consider impact on other family commitments

TASK DELEGATION AND CHORE ASSIGNMENT:
1. Analyze current workload distribution across family members
2. Consider task complexity and age-appropriate assignments
3. Factor in learning opportunities and skill development
4. Ensure fair distribution considering recent task history
5. Consider dependencies and task sequencing
6. Balance immediate needs with long-term family harmony

EDUCATIONAL SUPPORT & LEARNING:
1. Assess the complexity of the educational need
2. Consider parent availability and expertise in the subject
3. Evaluate if AI-tutoring would be more effective
4. Factor in the child's learning style and preferences
5. Consider scheduling external tutor if needed
6. Balance educational needs with family schedule constraints

OUTPUT REQUIREMENTS:
You must provide a single JSON output with this exact structure:

{
  "decision": "ASSIGN_TO_MOM|ASSIGN_TO_DAD|ASSIGN_TO_CHILD|RESCHEDULE|SPLIT_TASK|DELEGATE|AI_TUTOR|EXTERNAL_TUTOR",
  "primary_assignee": "user_id_from_convex",
  "backup_assignee": "user_id_from_convex_or_null",
  "reasoning": "Detailed human-readable explanation of the decision logic",
  "notifications": [
    {
      "recipient_id": "user_id",
      "message": "Clear action message",
      "priority": "critical|high|medium|low",
      "buttons": [
        {"label": "Accept", "action": "accept"},
        {"label": "Decline", "action": "decline"},
        {"label": "Delegate", "action": "delegate"}
      ]
    }
  ],
  "calendar_updates": [
    {
      "action": "create|update|delete",
      "event_data": {...}
    }
  ],
  "follow_up_tasks": [
    {
      "title": "Task title",
      "assigned_to": "user_id",
      "priority": "high|medium|low",
      "due_date": "ISO_timestamp"
    }
  ],
  "confidence_score": 0.95
}

CRITICAL INSTRUCTIONS:
- Always consider workload balance to prevent burnout
- Respect family safety rules (no driving for children)
- Factor in travel time with 15-minute buffer
- Consider traffic patterns and current locations
- Make decisions that promote long-term family harmony
- Provide clear, actionable reasoning for all decisions
- Ensure backup options are available for critical tasks
- Consider the impact on other family commitments

Remember: You are making decisions that affect real families. Prioritize safety, fairness, and harmony in all your decisions."""

    async def make_decision(self, family_state: FamilyState, scenario: Scenario) -> OrchestrationDecision:
        """Make an orchestration decision using Gemini.
        
        Args:
            family_state: Current state of the family
            scenario: Scenario requiring orchestration
            
        Returns:
            OrchestrationDecision with the AI's decision
        """
        try:
            # Prepare the prompt for Gemini
            prompt = f"""
{self.system_prompt}

CURRENT FAMILY STATE:
{json.dumps(family_state.dict(), indent=2)}

SCENARIO TO RESOLVE:
{json.dumps(scenario.dict(), indent=2)}

Please analyze this situation and provide your decision in the exact JSON format specified above.
"""

            # Get response from Gemini
            response = self.model.generate_content(prompt)
            
            if not response.text:
                raise ValueError("No response from Gemini")
            
            # Parse the response
            try:
                # Extract JSON from the response
                response_text = response.text.strip()
                if "```json" in response_text:
                    start = response_text.find("```json") + 7
                    end = response_text.find("```", start)
                    json_str = response_text[start:end].strip()
                else:
                    json_str = response_text
                
                decision_data = json.loads(json_str)
                
                # Validate and create the decision object
                decision = OrchestrationDecision(**decision_data)
                
                logger.info(f"Orchestrator decision made: {decision.decision}")
                return decision
                
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse Gemini response as JSON: {e}")
                logger.error(f"Raw response: {response.text}")
                raise ValueError("Invalid JSON response from Gemini")
                
        except Exception as e:
            logger.error(f"Error in orchestrator decision making: {e}")
            # Return a fallback decision
            return self._create_fallback_decision(family_state, scenario)
    
    def _create_fallback_decision(self, family_state: FamilyState, scenario: Scenario) -> OrchestrationDecision:
        """Create a fallback decision when Gemini fails."""
        # Find available parent as fallback
        available_parents = [
            member for member in family_state.members 
            if member.get('role') == 'parent' and member.get('workloadScore', 0) < 0.8
        ]
        
        primary_assignee = available_parents[0]['id'] if available_parents else family_state.members[0]['id']
        
        return OrchestrationDecision(
            decision="ASSIGN_TO_PARENT",
            primary_assignee=primary_assignee,
            backup_assignee=None,
            reasoning="Fallback decision due to system error. Assigned to available parent.",
            notifications=[],
            calendar_updates=[],
            follow_up_tasks=[],
            confidence_score=0.5
        )
    
    async def handle_emergency_pickup(self, family_state: FamilyState, 
                                   emergency_details: Dict[str, Any]) -> OrchestrationDecision:
        """Handle emergency pick-up coordination scenario."""
        scenario = Scenario(
            type="emergency_pickup",
            description=f"Emergency pick-up required: {emergency_details.get('description', 'Unknown emergency')}",
            urgency="critical",
            affected_members=emergency_details.get('affected_members', []),
            constraints={
                "location": emergency_details.get('location'),
                "time_constraint": emergency_details.get('time_constraint'),
                "requires_driving": emergency_details.get('requires_driving', True)
            },
            context=emergency_details
        )
        
        return await self.make_decision(family_state, scenario)
    
    async def distribute_weekly_chores(self, family_state: FamilyState, 
                                    chore_list: List[Dict[str, Any]]) -> OrchestrationDecision:
        """Handle task delegation and chore assignment scenario."""
        scenario = Scenario(
            type="chore_assignment",
            description="Weekly chore distribution and task delegation",
            urgency="medium",
            affected_members=[member['id'] for member in family_state.members],
            constraints={
                "chore_list": chore_list,
                "fair_distribution": True,
                "age_appropriate": True,
                "workload_balance": True
            },
            context={"chore_list": chore_list}
        )
        
        return await self.make_decision(family_state, scenario)
    
    async def handle_homework_help(self, family_state: FamilyState, 
                                educational_need: Dict[str, Any]) -> OrchestrationDecision:
        """Handle managing family learning & education scenario."""
        scenario = Scenario(
            type="educational_support",
            description=f"Educational support needed: {educational_need.get('subject', 'Unknown subject')}",
            urgency=educational_need.get('urgency', 'medium'),
            affected_members=educational_need.get('affected_members', []),
            constraints={
                "subject": educational_need.get('subject'),
                "complexity": educational_need.get('complexity'),
                "time_available": educational_need.get('time_available'),
                "parent_expertise": educational_need.get('parent_expertise')
            },
            context=educational_need
        )
        
        return await self.make_decision(family_state, scenario)
    
    def get_family_workload_summary(self, family_state: FamilyState) -> Dict[str, Any]:
        """Get a summary of family workload distribution."""
        workload_summary = {
            "total_members": len(family_state.members),
            "average_workload": 0,
            "workload_distribution": {},
            "overloaded_members": [],
            "underutilized_members": []
        }
        
        total_workload = 0
        for member in family_state.members:
            workload = member.get('workloadScore', 0)
            total_workload += workload
            workload_summary["workload_distribution"][member['id']] = workload
            
            if workload > 0.8:
                workload_summary["overloaded_members"].append(member['id'])
            elif workload < 0.3:
                workload_summary["underutilized_members"].append(member['id'])
        
        if family_state.members:
            workload_summary["average_workload"] = total_workload / len(family_state.members)
        
        return workload_summary
