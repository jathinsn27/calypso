"""Gemini-powered tools for intelligent coordination"""

from crewai_tools import BaseTool
from langchain_google_genai import ChatGoogleGenerativeAI
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import json
import os
from pydantic import Field
from family_config import FamilyConfiguration, ActivityTemplate
from models import ScheduleChange, Location

class GeminiScheduleAnalyzer(BaseTool):
    """Gemini-powered tool for analyzing family logistics"""
    name: str = "Gemini Schedule Analyzer"
    description: str = "Use Gemini's reasoning to analyze complex family scheduling situations"
    
    def __init__(self):
        super().__init__()
        self.gemini = ChatGoogleGenerativeAI(
            model="gemini-pro",
            google_api_key=os.getenv("GEMINI_API_KEY"),
            temperature=0.3
        )
    
    def _run(self, family_data: Dict[str, Any], change_event: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze family logistics using Gemini's intelligence"""
        
        prompt = f"""
        You are an expert family logistics coordinator. Analyze this situation and provide optimal recommendations.
        
        Family Structure:
        - Parents: {family_data.get('parent_count', 2)} working parents
        - Children: {family_data.get('child_count', 1)} children
        - Current Activities: {family_data.get('activities', [])}
        - Backup Contacts: {family_data.get('backup_contacts', [])}
        
        Schedule Change Event:
        - Type: {change_event.get('type', 'cancellation')}
        - Child: {change_event.get('child_name')}
        - Activity: {change_event.get('activity')}
        - Original Time: {change_event.get('original_time')}
        - Urgency: {change_event.get('urgency', 'normal')}
        
        Parent Availability:
        {json.dumps(family_data.get('parent_availability', {}), indent=2)}
        
        Consider:
        1. Parent work schedules and flexibility
        2. Travel time and current locations
        3. Child preferences and comfort levels
        4. Family dynamics and usual patterns
        5. Safety and reliability
        
        Provide:
        1. Best pickup solution with detailed reasoning
        2. Two alternative backup options
        3. Any potential conflicts or concerns
        4. Suggested communication to family members
        5. Confidence score (0-100) for your recommendation
        
        Format your response as JSON with keys: 
        primary_solution, alternatives, conflicts, communication, confidence_score, reasoning
        """
        
        response = self.gemini.invoke(prompt)
        
        try:
            # Parse Gemini's response as JSON
            result = json.loads(response.content)
        except:
            # Fallback if response isn't valid JSON
            result = {
                "primary_solution": response.content,
                "confidence_score": 85,
                "reasoning": "Gemini analysis completed"
            }
        
        return result

class GeminiNaturalLanguageParser(BaseTool):
    """Parse natural language input from family members"""
    name: str = "Natural Language Parser"
    description: str = "Understand casual language from children and parents about schedule changes"
    
    def __init__(self):
        super().__init__()
        self.gemini = ChatGoogleGenerativeAI(
            model="gemini-pro",
            google_api_key=os.getenv("GEMINI_API_KEY"),
            temperature=0.2
        )
    
    def _run(self, message: str, sender_context: Dict[str, Any]) -> Dict[str, Any]:
        """Parse natural language message into structured data"""
        
        prompt = f"""
        Parse this message from a family member about a schedule change.
        
        Message: "{message}"
        
        Sender Context:
        - Role: {sender_context.get('role', 'unknown')}
        - Name: {sender_context.get('name', 'unknown')}
        - Usual Activities: {sender_context.get('activities', [])}
        
        Extract and return as JSON:
        1. event_type: (cancellation, delay, early_dismissal, location_change, other)
        2. activity_name: The activity affected
        3. urgency_level: (high, medium, low)
        4. time_mentioned: Any time mentioned in the message
        5. reason: Why the change occurred
        6. emotion: Detected emotion (stressed, calm, urgent, confused)
        7. action_needed: What action is required
        8. confidence: Your confidence in this interpretation (0-100)
        
        Examples:
        - "Soccer got cancelled" -> cancellation of soccer
        - "Practice ends early today" -> early dismissal
        - "Can someone pick me up? Drama is done" -> pickup needed
        - "Pool closed, no swimming" -> cancellation with reason
        """
        
        response = self.gemini.invoke(prompt)
        
        try:
            result = json.loads(response.content)
        except:
            # Basic parsing fallback
            result = {
                "event_type": "unknown",
                "urgency_level": "medium",
                "action_needed": "investigate",
                "confidence": 50,
                "raw_message": message
            }
        
        return result

class GeminiCommunicationGenerator(BaseTool):
    """Generate family-appropriate communications"""
    name: str = "Communication Generator"
    description: str = "Create clear, contextual messages for family members"
    
    def __init__(self):
        super().__init__()
        self.gemini = ChatGoogleGenerativeAI(
            model="gemini-pro",
            google_api_key=os.getenv("GEMINI_API_KEY"),
            temperature=0.7
        )
    
    def _run(self, pickup_plan: Dict[str, Any], recipients: List[str], 
             urgency: str = "normal") -> Dict[str, Any]:
        """Generate appropriate messages for family members"""
        
        prompt = f"""
        Generate clear, friendly family messages about this pickup arrangement.
        
        Pickup Plan:
        - Child: {pickup_plan.get('child_name')}
        - Assigned Parent: {pickup_plan.get('assigned_to')}
        - Time: {pickup_plan.get('pickup_time')}
        - Location: {pickup_plan.get('location')}
        - Reason: {pickup_plan.get('reason', 'Schedule change')}
        
        Recipients: {recipients}
        Urgency: {urgency}
        
        Create messages for:
        1. The assigned parent (action required)
        2. The other parent (informational)
        3. The child (reassuring and clear)
        4. A group family text (brief summary)
        
        Guidelines:
        - Be concise but complete
        - Use appropriate tone for each recipient
        - Include essential details (time, location, who)
        - Add emoji if appropriate for the family style
        - For urgent: emphasize immediate action needed
        
        Return as JSON with keys:
        assigned_parent_msg, other_parent_msg, child_msg, group_msg
        """
        
        response = self.gemini.invoke(prompt)
        
        try:
            messages = json.loads(response.content)
        except:
            # Fallback messages
            messages = {
                "assigned_parent_msg": f"Please pick up {pickup_plan.get('child_name')} at {pickup_plan.get('pickup_time')}",
                "other_parent_msg": f"FYI - Pickup arranged for {pickup_plan.get('child_name')}",
                "child_msg": f"Your parent will pick you up at {pickup_plan.get('pickup_time')}",
                "group_msg": "Pickup coordination complete"
            }
        
        return messages

class GeminiConflictResolver(BaseTool):
    """Resolve complex scheduling conflicts using AI reasoning"""
    name: str = "Conflict Resolver"
    description: str = "Use Gemini to resolve complex multi-factor scheduling conflicts"
    
    def __init__(self):
        super().__init__()
        self.gemini = ChatGoogleGenerativeAI(
            model="gemini-pro",
            google_api_key=os.getenv("GEMINI_API_KEY"),
            temperature=0.4
        )
    
    def _run(self, conflicts: List[Dict[str, Any]], 
             family_context: Dict[str, Any]) -> Dict[str, Any]:
        """Resolve scheduling conflicts with intelligent reasoning"""
        
        prompt = f"""
        You are resolving scheduling conflicts for a family. Use intelligent reasoning to find the best solution.
        
        Conflicts to Resolve:
        {json.dumps(conflicts, indent=2)}
        
        Family Context:
        - Family Size: {family_context.get('parent_count')} parents, {family_context.get('child_count')} children
        - Usual Patterns: {family_context.get('patterns', 'unknown')}
        - Preferences: {family_context.get('preferences', {})}
        - Available Resources: {family_context.get('resources', [])}
        
        Consider:
        1. Safety and child welfare (highest priority)
        2. Work commitment importance and flexibility
        3. Travel time and logistics feasibility
        4. Family stress and relationship dynamics
        5. Cost implications of different solutions
        6. Long-term vs. short-term impacts
        
        Provide:
        1. Recommended resolution with step-by-step plan
        2. Trade-offs being made
        3. Risk assessment of the solution
        4. Alternative if primary fails
        5. Required actions from each family member
        
        Return as structured JSON.
        """
        
        response = self.gemini.invoke(prompt)
        
        try:
            resolution = json.loads(response.content)
        except:
            resolution = {
                "recommended_solution": response.content,
                "confidence": 75,
                "risks": ["Unable to fully parse conflict resolution"]
            }
        
        return resolution

class GeminiPreferenceL earner(BaseTool):
    """Learn and adapt to family patterns over time"""
    name: str = "Preference Learner"
    description: str = "Analyze patterns and learn family preferences"
    
    def __init__(self):
        super().__init__()
        self.gemini = ChatGoogleGenerativeAI(
            model="gemini-pro",
            google_api_key=os.getenv("GEMINI_API_KEY"),
            temperature=0.3
        )
    
    def _run(self, historical_data: List[Dict[str, Any]], 
             current_situation: Dict[str, Any]) -> Dict[str, Any]:
        """Learn from patterns and suggest improvements"""
        
        prompt = f"""
        Analyze this family's coordination history to identify patterns and preferences.
        
        Historical Coordination Events (last 30 days):
        {json.dumps(historical_data[-10:], indent=2)}  # Last 10 events
        
        Current Situation:
        {json.dumps(current_situation, indent=2)}
        
        Identify:
        1. Pickup patterns (who usually picks up which child)
        2. Time patterns (when are parents most available)
        3. Preference patterns (which parent prefers which activities)
        4. Stress points (what causes coordination failures)
        5. Success patterns (what works well)
        
        Based on patterns, suggest:
        1. Optimal arrangement for current situation
        2. Proactive improvements to prevent future issues
        3. Schedule optimizations
        4. Communication improvements
        
        Return as JSON with:
        patterns_identified, current_recommendation, improvement_suggestions, confidence
        """
        
        response = self.gemini.invoke(prompt)
        
        try:
            insights = json.loads(response.content)
        except:
            insights = {
                "patterns_identified": [],
                "current_recommendation": "Use standard coordination",
                "confidence": 60
            }
        
        return insights

class GeminiEmergencyHandler(BaseTool):
    """Handle emergency situations with rapid decision making"""
    name: str = "Emergency Handler"
    description: str = "Rapid intelligent decision making for urgent pickup situations"
    
    def __init__(self):
        super().__init__()
        self.gemini = ChatGoogleGenerativeAI(
            model="gemini-pro",
            google_api_key=os.getenv("GEMINI_API_KEY"),
            temperature=0.1  # Low temperature for consistent emergency response
        )
    
    def _run(self, emergency: Dict[str, Any], 
             available_options: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Handle emergency pickup with immediate decision"""
        
        prompt = f"""
        URGENT: Emergency pickup coordination needed. Make immediate decision.
        
        Emergency Details:
        - Child: {emergency.get('child_name')}
        - Location: {emergency.get('location')}
        - Time Critical: {emergency.get('time_remaining', 'unknown')} minutes
        - Reason: {emergency.get('reason')}
        
        Available Options:
        {json.dumps(available_options, indent=2)}
        
        Decision Criteria (in order):
        1. Child safety and supervision
        2. Fastest possible pickup
        3. Parent availability certainty
        4. Backup options if primary fails
        
        Provide IMMEDIATE action plan:
        1. Primary assignment (MUST CHOOSE ONE)
        2. Backup if primary fails
        3. Required notifications (who to contact immediately)
        4. ETA for pickup
        5. Any safety concerns
        
        Be decisive. Choose the best available option even if not perfect.
        
        Return as JSON: primary_plan, backup_plan, notifications, eta_minutes, confidence
        """
        
        response = self.gemini.invoke(prompt)
        
        try:
            emergency_plan = json.loads(response.content)
        except:
            # Emergency fallback - choose first available option
            emergency_plan = {
                "primary_plan": available_options[0] if available_options else {"assign": "emergency_contact"},
                "backup_plan": available_options[1] if len(available_options) > 1 else None,
                "notifications": ["all_parents", "school"],
                "eta_minutes": 20,
                "confidence": 70
            }
        
        return emergency_plan

class GeminiActivityOptimizer(BaseTool):
    """Optimize activity schedules and carpooling opportunities"""
    name: str = "Activity Optimizer"
    description: str = "Find efficiencies in family activity schedules"
    
    def __init__(self):
        super().__init__()
        self.gemini = ChatGoogleGenerativeAI(
            model="gemini-pro",
            google_api_key=os.getenv("GEMINI_API_KEY"),
            temperature=0.5
        )
    
    def _run(self, family_schedule: Dict[str, Any], 
             optimization_goal: str = "minimize_trips") -> Dict[str, Any]:
        """Optimize family activity schedules"""
        
        prompt = f"""
        Optimize this family's activity schedule for better coordination.
        
        Current Schedule:
        {json.dumps(family_schedule, indent=2)}
        
        Optimization Goal: {optimization_goal}
        
        Consider:
        1. Grouping nearby activities
        2. Carpooling opportunities with siblings
        3. Parent work schedule alignment
        4. Reducing total driving time
        5. Activity timing flexibility
        6. Child energy levels and age
        
        Suggest:
        1. Schedule rearrangements that would help
        2. Carpooling groups (which kids can share rides)
        3. Parent assignment optimizations
        4. Time savings estimate
        5. Potential challenges with changes
        
        Return as JSON with:
        optimized_schedule, savings_estimate, implementation_steps, challenges
        """
        
        response = self.gemini.invoke(prompt)
        
        try:
            optimization = json.loads(response.content)
        except:
            optimization = {
                "optimized_schedule": family_schedule,
                "savings_estimate": "Unable to calculate",
                "implementation_steps": [],
                "challenges": []
            }
        
        return optimization

class GeminiContextAnalyzer(BaseTool):
    """Analyze context and nuance in family communications"""
    name: str = "Context Analyzer"
    description: str = "Understand context, emotion, and nuance in family situations"
    
    def __init__(self):
        super().__init__()
        self.gemini = ChatGoogleGenerativeAI(
            model="gemini-pro",
            google_api_key=os.getenv("GEMINI_API_KEY"),
            temperature=0.4
        )
    
    def _run(self, communication: str, 
             family_history: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze context and emotional state"""
        
        prompt = f"""
        Analyze the context and emotional undertones in this family communication.
        
        Message: "{communication}"
        
        Family Context:
        - Recent Events: {family_history.get('recent_events', [])}
        - Known Stressors: {family_history.get('stressors', [])}
        - Communication Style: {family_history.get('style', 'unknown')}
        
        Analyze:
        1. Emotional state of sender (stressed, calm, frustrated, worried)
        2. Urgency level (immediate, soon, routine)
        3. Implicit requests (what they're really asking for)
        4. Relationship dynamics (any tension detected)
        5. Support needed beyond logistics
        
        This helps the system respond appropriately to family needs.
        
        Return as JSON with:
        emotional_state, real_urgency, implicit_needs, recommended_response_tone
        """
        
        response = self.gemini.invoke(prompt)
        
        try:
            context = json.loads(response.content)
        except:
            context = {
                "emotional_state": "neutral",
                "real_urgency": "normal",
                "implicit_needs": [],
                "recommended_response_tone": "supportive"
            }
        
        return context