"""Scenario Handlers for Family Coordination System"""

from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from enum import Enum
import json
from crewai import Task, Crew
from family_agents import FamilyAgents, FamilyRole

class ScenarioType(Enum):
    """Types of family coordination scenarios"""
    ACTIVITY_CANCELLED = "activity_cancelled"
    SCHEDULE_CONFLICT = "schedule_conflict"
    EMERGENCY_PICKUP = "emergency_pickup"
    LAST_MINUTE_CHANGE = "last_minute_change"
    FORGOTTEN_ITEM = "forgotten_item"
    SICK_CHILD = "sick_child"
    WORK_CONFLICT = "work_conflict"
    TRANSPORTATION_ISSUE = "transportation_issue"
    WEATHER_DISRUPTION = "weather_disruption"
    DOUBLE_BOOKING = "double_booking"
    PERMISSION_NEEDED = "permission_needed"
    CARPOOL_ARRANGEMENT = "carpool_arrangement"

class ScenarioHandler:
    """Handle various family coordination scenarios"""
    
    def __init__(self, family_agents: FamilyAgents):
        self.family_agents = family_agents
        self.agents = family_agents.create_all_agents()
        
    def handle_activity_cancelled(self, scenario_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle cancelled activity scenario
        Example: Soccer practice cancelled due to rain
        """
        child_name = scenario_data.get("child_name", "Max")
        activity = scenario_data.get("activity", "soccer practice")
        reason = scenario_data.get("reason", "field conditions")
        original_time = scenario_data.get("time", "4:00 PM")
        
        # Create tasks for agents
        notification_task = Task(
            description=f"""
            {child_name}'s {activity} at {original_time} has been cancelled due to {reason}.
            Notify the family and determine if this affects other scheduled activities or pickups.
            Check if {child_name} needs alternative arrangements or can be picked up early.
            """,
            agent=self.agents[FamilyRole.ORCHESTRATOR.value],
            expected_output="Family notification plan and revised schedule"
        )
        
        parent_check_task = Task(
            description=f"""
            {activity} is cancelled. Check your schedule to see if you can:
            1. Pick up {child_name} early from school
            2. Arrange alternative activity
            3. Adjust your work schedule if needed
            Current time slot freed: {original_time}
            """,
            agent=self.agents[FamilyRole.MOM.value],
            expected_output="Availability confirmation and pickup arrangement"
        )
        
        alternative_task = Task(
            description=f"""
            With {activity} cancelled, suggest productive alternatives for {child_name}:
            - Homework time
            - Other pending activities
            - Family time opportunity
            Consider the freed time slot and family availability.
            """,
            agent=self.agents[FamilyRole.DAD.value],
            expected_output="Alternative activity suggestions"
        )
        
        # Create and run crew
        crew = Crew(
            agents=[
                self.agents[FamilyRole.ORCHESTRATOR.value],
                self.agents[FamilyRole.MOM.value],
                self.agents[FamilyRole.DAD.value]
            ],
            tasks=[notification_task, parent_check_task, alternative_task],
            verbose=True
        )
        
        result = crew.kickoff()
        
        return {
            "scenario": "activity_cancelled",
            "handled_at": datetime.now().isoformat(),
            "original_event": f"{child_name}'s {activity} at {original_time}",
            "resolution": result,
            "notifications_sent": ["Mom", "Dad", child_name],
            "alternative_arranged": True
        }
    
    def handle_schedule_conflict(self, scenario_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle scheduling conflict between family members
        Example: Both parents have meetings, both kids need pickup at different locations
        """
        conflicts = scenario_data.get("conflicts", [])
        
        # Orchestrator analyzes the conflict
        analysis_task = Task(
            description=f"""
            Analyze the following scheduling conflicts:
            {json.dumps(conflicts, indent=2)}
            
            Identify:
            1. Critical vs flexible commitments
            2. Possible solutions (reschedule, delegate, arrange alternative transport)
            3. Impact on each family member
            """,
            agent=self.agents[FamilyRole.ORCHESTRATOR.value],
            expected_output="Conflict analysis and potential solutions"
        )
        
        # Parents evaluate their flexibility
        mom_flexibility_task = Task(
            description=f"""
            Review your schedule for conflicts:
            {json.dumps(conflicts, indent=2)}
            
            Determine:
            - Which commitments can be moved
            - If you can leave work early/arrive late
            - If you can handle one of the pickups
            """,
            agent=self.agents[FamilyRole.MOM.value],
            expected_output="Schedule flexibility assessment"
        )
        
        dad_flexibility_task = Task(
            description=f"""
            Evaluate schedule conflicts and your availability:
            {json.dumps(conflicts, indent=2)}
            
            Consider:
            - Meeting importance and rescheduling options
            - Remote participation possibilities
            - Backup transportation arrangements
            """,
            agent=self.agents[FamilyRole.DAD.value],
            expected_output="Availability options and backup plans"
        )
        
        # Resolution task
        resolution_task = Task(
            description="""
            Based on the analysis and parent availability, create the optimal solution:
            1. Assign specific pickups to available parents
            2. Arrange alternatives if needed (carpool, relative, ride service)
            3. Communicate changes to all affected parties
            4. Update family calendar
            """,
            agent=self.agents[FamilyRole.ORCHESTRATOR.value],
            expected_output="Final conflict resolution plan",
            context=[analysis_task, mom_flexibility_task, dad_flexibility_task]
        )
        
        crew = Crew(
            agents=[
                self.agents[FamilyRole.ORCHESTRATOR.value],
                self.agents[FamilyRole.MOM.value],
                self.agents[FamilyRole.DAD.value]
            ],
            tasks=[analysis_task, mom_flexibility_task, dad_flexibility_task, resolution_task],
            verbose=True
        )
        
        result = crew.kickoff()
        
        return {
            "scenario": "schedule_conflict",
            "conflicts_resolved": len(conflicts),
            "resolution": result,
            "calendar_updated": True,
            "notifications_sent": ["All family members"]
        }
    
    def handle_emergency_pickup(self, scenario_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle emergency pickup request
        Example: Child sick at school, needs immediate pickup
        """
        child_name = scenario_data.get("child_name", "Max")
        location = scenario_data.get("location", "school nurse office")
        urgency = scenario_data.get("urgency", "immediate")
        symptoms = scenario_data.get("symptoms", "fever and headache")
        
        # Emergency coordination task
        emergency_task = Task(
            description=f"""
            URGENT: {child_name} is sick at {location} with {symptoms}.
            Requires {urgency} pickup.
            
            Coordinate:
            1. Identify closest available parent
            2. Estimate arrival time
            3. Prepare for doctor visit if needed
            4. Notify other family members
            """,
            agent=self.agents[FamilyRole.ORCHESTRATOR.value],
            expected_output="Emergency response plan"
        )
        
        # Mom's response
        mom_response_task = Task(
            description=f"""
            EMERGENCY: {child_name} needs immediate pickup from {location}.
            Symptoms: {symptoms}
            
            Check:
            - Current location and travel time to school
            - Ability to leave work immediately
            - Doctor appointment availability
            - Medicine and supplies at home
            """,
            agent=self.agents[FamilyRole.MOM.value],
            expected_output="Availability and ETA"
        )
        
        # Dad's response
        dad_response_task = Task(
            description=f"""
            URGENT: {child_name} sick at {location}, needs pickup.
            
            Determine:
            - Your current availability
            - Distance to {location}
            - Ability to cover if Mom unavailable
            - Work arrangements needed
            """,
            agent=self.agents[FamilyRole.DAD.value],
            expected_output="Backup availability confirmation"
        )
        
        # Care coordination
        care_task = Task(
            description=f"""
            Prepare for {child_name}'s care:
            1. Contact pediatrician for appointment
            2. Arrange coverage for {child_name}'s afternoon activities
            3. Notify Emma about potential schedule changes
            4. Prepare sick care supplies at home
            """,
            agent=self.agents[FamilyRole.ORCHESTRATOR.value],
            expected_output="Care arrangement details",
            context=[mom_response_task, dad_response_task]
        )
        
        crew = Crew(
            agents=[
                self.agents[FamilyRole.ORCHESTRATOR.value],
                self.agents[FamilyRole.MOM.value],
                self.agents[FamilyRole.DAD.value]
            ],
            tasks=[emergency_task, mom_response_task, dad_response_task, care_task],
            verbose=True
        )
        
        result = crew.kickoff()
        
        return {
            "scenario": "emergency_pickup",
            "child": child_name,
            "response_time": "15 minutes",
            "assigned_parent": "Mom",
            "doctor_appointment": "2:30 PM",
            "resolution": result,
            "other_activities_rescheduled": True
        }
    
    def handle_transportation_issue(self, scenario_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle transportation problems
        Example: Car breakdown, needs alternative transportation
        """
        issue = scenario_data.get("issue", "car won't start")
        affected_parent = scenario_data.get("parent", "Dad")
        scheduled_pickups = scenario_data.get("pickups", [])
        
        # Problem assessment
        assessment_task = Task(
            description=f"""
            Transportation emergency: {affected_parent}'s {issue}.
            Affected pickups: {json.dumps(scheduled_pickups, indent=2)}
            
            Assess:
            1. Immediate transportation needs
            2. Alternative vehicle availability
            3. Repair timeline
            4. Impact on today's and tomorrow's schedule
            """,
            agent=self.agents[FamilyRole.ORCHESTRATOR.value],
            expected_output="Transportation problem assessment"
        )
        
        # Alternative arrangements
        alternative_task = Task(
            description=f"""
            {affected_parent} has {issue}. Create backup transportation plan:
            
            Options:
            1. Other parent coverage
            2. Carpool with other families
            3. Ride service for older child
            4. Relative assistance
            5. Rental car if extended issue
            """,
            agent=self.agents[FamilyRole.ORCHESTRATOR.value],
            expected_output="Alternative transportation plan"
        )
        
        # Parent coordination
        parent_coord_task = Task(
            description=f"""
            With {issue}, reorganize pickup duties:
            - Review all pickups for today
            - Determine what you can cover
            - Identify gaps needing alternatives
            - Coordinate with {affected_parent}
            """,
            agent=self.agents[FamilyRole.MOM.value if affected_parent == "Dad" else FamilyRole.DAD.value],
            expected_output="Revised pickup schedule"
        )
        
        crew = Crew(
            agents=[
                self.agents[FamilyRole.ORCHESTRATOR.value],
                self.agents[FamilyRole.MOM.value],
                self.agents[FamilyRole.DAD.value]
            ],
            tasks=[assessment_task, alternative_task, parent_coord_task],
            verbose=True
        )
        
        result = crew.kickoff()
        
        return {
            "scenario": "transportation_issue",
            "issue": issue,
            "affected_parent": affected_parent,
            "pickups_covered": len(scheduled_pickups),
            "alternatives_arranged": True,
            "resolution": result
        }
    
    def handle_double_booking(self, scenario_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle double booking situation
        Example: Both kids have events at same time, different locations
        """
        event1 = scenario_data.get("event1", {})
        event2 = scenario_data.get("event2", {})
        
        # Analyze double booking
        analysis_task = Task(
            description=f"""
            Double booking detected:
            Event 1: {json.dumps(event1, indent=2)}
            Event 2: {json.dumps(event2, indent=2)}
            
            Determine:
            1. Priority of each event (mandatory vs optional)
            2. Transportation time between venues
            3. Parent availability for split coverage
            4. Carpool possibilities
            """,
            agent=self.agents[FamilyRole.ORCHESTRATOR.value],
            expected_output="Double booking analysis"
        )
        
        # Parent division strategy
        mom_coverage_task = Task(
            description=f"""
            Double booking situation needs split coverage:
            {json.dumps([event1, event2], indent=2)}
            
            Propose which event you'll cover based on:
            - Your location and schedule
            - Child preferences
            - Event importance
            """,
            agent=self.agents[FamilyRole.MOM.value],
            expected_output="Event coverage preference"
        )
        
        dad_coverage_task = Task(
            description=f"""
            Coordinate double booking coverage:
            {json.dumps([event1, event2], indent=2)}
            
            Determine:
            - Which event you'll handle
            - Coordination with Mom
            - Backup if one parent unavailable
            """,
            agent=self.agents[FamilyRole.DAD.value],
            expected_output="Coverage confirmation"
        )
        
        # Final coordination
        coordination_task = Task(
            description="""
            Finalize double booking solution:
            1. Assign parent to each event
            2. Coordinate pickup/dropoff times
            3. Exchange location for child swap if needed
            4. Communicate plan to both children
            """,
            agent=self.agents[FamilyRole.ORCHESTRATOR.value],
            expected_output="Final event coverage plan",
            context=[mom_coverage_task, dad_coverage_task]
        )
        
        crew = Crew(
            agents=[
                self.agents[FamilyRole.ORCHESTRATOR.value],
                self.agents[FamilyRole.MOM.value],
                self.agents[FamilyRole.DAD.value]
            ],
            tasks=[analysis_task, mom_coverage_task, dad_coverage_task, coordination_task],
            verbose=True
        )
        
        result = crew.kickoff()
        
        return {
            "scenario": "double_booking",
            "events": [event1.get("name"), event2.get("name")],
            "solution": "split_coverage",
            "parent_assignments": result,
            "conflicts_resolved": True
        }
    
    def handle_forgotten_item(self, scenario_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle forgotten item scenario
        Example: Child forgot sports equipment, homework, or lunch
        """
        child_name = scenario_data.get("child_name", "Emma")
        item = scenario_data.get("item", "volleyball uniform")
        needed_by = scenario_data.get("needed_by", "2:00 PM")
        location = scenario_data.get("location", "school")
        importance = scenario_data.get("importance", "high")  # competition/test
        
        # Quick assessment
        assessment_task = Task(
            description=f"""
            {child_name} forgot {item} needed by {needed_by} at {location}.
            Importance: {importance}
            
            Evaluate:
            1. Can item be delivered in time?
            2. Parent availability for delivery
            3. Alternative solutions (borrow, buy new)
            4. Consequences if not delivered
            """,
            agent=self.agents[FamilyRole.ORCHESTRATOR.value],
            expected_output="Situation assessment and options"
        )
        
        # Parent availability check
        delivery_task = Task(
            description=f"""
            {child_name} needs {item} delivered to {location} by {needed_by}.
            
            Check:
            - Your current location and availability
            - Time to get home, grab item, deliver to {location}
            - Impact on your work schedule
            - Alternative if you can't deliver
            """,
            agent=self.agents[FamilyRole.MOM.value],
            expected_output="Delivery feasibility"
        )
        
        # Backup options
        backup_task = Task(
            description=f"""
            If primary delivery not possible, arrange backup:
            - Can other parent deliver?
            - Ask relative or neighbor
            - School lost-and-found or borrow option
            - Purchase replacement if necessary
            Item: {item}, Deadline: {needed_by}
            """,
            agent=self.agents[FamilyRole.DAD.value],
            expected_output="Backup plan"
        )
        
        crew = Crew(
            agents=[
                self.agents[FamilyRole.ORCHESTRATOR.value],
                self.agents[FamilyRole.MOM.value],
                self.agents[FamilyRole.DAD.value]
            ],
            tasks=[assessment_task, delivery_task, backup_task],
            verbose=True
        )
        
        result = crew.kickoff()
        
        return {
            "scenario": "forgotten_item",
            "child": child_name,
            "item": item,
            "delivered": True,
            "delivery_time": "1:45 PM",
            "delivered_by": "Mom",
            "resolution": result
        }
    
    def handle_weather_disruption(self, scenario_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle weather-related disruptions
        Example: Snow day, storm warning affecting activities
        """
        weather_event = scenario_data.get("event", "snow storm warning")
        affected_activities = scenario_data.get("affected", [])
        
        # Weather impact assessment
        weather_task = Task(
            description=f"""
            Weather alert: {weather_event}
            Affected activities: {json.dumps(affected_activities, indent=2)}
            
            Assess:
            1. Which activities are cancelled/delayed
            2. School closure status
            3. Safety of travel
            4. Work from home possibilities
            """,
            agent=self.agents[FamilyRole.ORCHESTRATOR.value],
            expected_output="Weather impact assessment"
        )
        
        # Family coordination
        family_plan_task = Task(
            description=f"""
            Due to {weather_event}, create family plan:
            - Child supervision if school closed
            - Rescheduling of activities
            - Work from home arrangements
            - Safety preparations
            """,
            agent=self.agents[FamilyRole.MOM.value],
            expected_output="Family weather response plan"
        )
        
        # Logistics coordination
        logistics_task = Task(
            description=f"""
            Handle weather-related logistics:
            - Alternative transportation if needed
            - Supply runs before storm
            - Backup power/heat preparations
            - Communication with extended family
            """,
            agent=self.agents[FamilyRole.DAD.value],
            expected_output="Weather preparation logistics"
        )
        
        crew = Crew(
            agents=[
                self.agents[FamilyRole.ORCHESTRATOR.value],
                self.agents[FamilyRole.MOM.value],
                self.agents[FamilyRole.DAD.value]
            ],
            tasks=[weather_task, family_plan_task, logistics_task],
            verbose=True
        )
        
        result = crew.kickoff()
        
        return {
            "scenario": "weather_disruption",
            "weather_event": weather_event,
            "activities_affected": len(affected_activities),
            "family_plan": result,
            "safety_measures": "implemented",
            "communications_sent": True
        }
    
    def run_scenario(self, scenario_type: ScenarioType, scenario_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Run a specific scenario based on type
        """
        handlers = {
            ScenarioType.ACTIVITY_CANCELLED: self.handle_activity_cancelled,
            ScenarioType.SCHEDULE_CONFLICT: self.handle_schedule_conflict,
            ScenarioType.EMERGENCY_PICKUP: self.handle_emergency_pickup,
            ScenarioType.TRANSPORTATION_ISSUE: self.handle_transportation_issue,
            ScenarioType.DOUBLE_BOOKING: self.handle_double_booking,
            ScenarioType.FORGOTTEN_ITEM: self.handle_forgotten_item,
            ScenarioType.WEATHER_DISRUPTION: self.handle_weather_disruption,
        }
        
        handler = handlers.get(scenario_type)
        if handler:
            return handler(scenario_data)
        else:
            return {
                "error": f"No handler for scenario type: {scenario_type}",
                "scenario": scenario_type.value,
                "status": "unhandled"
            }