"""CrewAI Task definitions for FamilyFlow coordination workflows"""

from crewai import Task
from typing import List, Dict, Any, Optional
from datetime import datetime

class FamilyFlowTasks:
    """Factory class for creating FamilyFlow tasks"""
    
    @staticmethod
    def create_schedule_change_detection_task(child_agent, child_name: str) -> Task:
        """Create task for detecting schedule changes"""
        return Task(
            description=f"""Monitor {child_name}'s activities for any changes.
            Check for:
            1. Activity cancellations
            2. Time delays or advances
            3. Location changes
            4. Any unexpected schedule modifications
            
            Report any detected changes immediately with full details including:
            - Activity name and original schedule
            - Type of change (cancellation, delay, etc.)
            - Reason for change if available
            - Impact on pickup arrangements
            """,
            agent=child_agent,
            expected_output="Detailed report of any schedule changes detected"
        )
    
    @staticmethod
    def create_availability_assessment_task(coordinator_agent, parent_agents: List) -> Task:
        """Create task for assessing parent availability"""
        return Task(
            description="""Assess the availability of all parents for the required pickup time.
            Steps:
            1. Query each parent's current schedule
            2. Check for conflicts with existing commitments
            3. Calculate travel time from current/expected location
            4. Consider priority levels of conflicting commitments
            5. Determine availability status (available, maybe, unavailable)
            
            Compile a comprehensive availability report including:
            - Each parent's availability status
            - Any conflicts or constraints
            - Estimated travel times
            - Confidence level in availability
            """,
            agent=coordinator_agent,
            expected_output="Comprehensive parent availability assessment report"
        )
    
    @staticmethod
    def create_coordination_decision_task(coordinator_agent) -> Task:
        """Create task for making coordination decisions"""
        return Task(
            description="""Based on the schedule change and availability assessment, 
            make an optimal coordination decision.
            
            Decision criteria:
            1. Prioritize available parents with shortest travel time
            2. Consider work commitment priorities
            3. Factor in family preferences and rules
            4. Identify backup options if primary choice is uncertain
            5. Calculate confidence score for the recommendation
            
            Generate a coordination plan that includes:
            - Primary pickup assignment
            - Backup options ranked by preference
            - Estimated timeline
            - Any special considerations
            - Confidence level in the plan
            """,
            agent=coordinator_agent,
            expected_output="Detailed coordination plan with primary and backup options"
        )
    
    @staticmethod
    def create_parent_confirmation_task(parent_agent, parent_name: str) -> Task:
        """Create task for parent to confirm availability"""
        return Task(
            description=f"""Review the pickup request for {parent_name}.
            
            Evaluate:
            1. Current location and ability to reach pickup location on time
            2. Any meetings or commitments that would be affected
            3. Ability to reschedule or leave current commitments
            4. Traffic conditions and realistic travel time
            
            Provide response:
            - Confirm availability (yes/no/maybe)
            - If no, provide reason and suggest alternative times
            - If maybe, specify conditions needed for confirmation
            - Suggest any alternative arrangements if helpful
            """,
            agent=parent_agent,
            expected_output="Confirmation response with availability status and any conditions"
        )
    
    @staticmethod
    def create_communication_task(notification_agent) -> Task:
        """Create task for sending family notifications"""
        return Task(
            description="""Send coordinated notifications to all affected family members.
            
            Communication requirements:
            1. Notify assigned parent with pickup details
            2. Confirm with child about pickup arrangement
            3. Inform other parent about the arrangement
            4. Send calendar updates to all parties
            5. Set reminders based on travel time
            
            For each notification:
            - Choose appropriate channel (SMS for urgent, email for details)
            - Craft clear, concise messages
            - Include all relevant details (time, location, person)
            - Request confirmation where needed
            """,
            agent=notification_agent,
            expected_output="Confirmation that all notifications have been sent successfully"
        )
    
    @staticmethod
    def create_traffic_monitoring_task(traffic_agent) -> Task:
        """Create task for monitoring traffic conditions"""
        return Task(
            description="""Monitor real-time traffic conditions for the pickup route.
            
            Analysis needed:
            1. Current traffic conditions on primary route
            2. Alternative routes if main route is congested
            3. Estimated travel time with current conditions
            4. Any accidents or road closures
            5. Parking availability at pickup location
            
            Provide updates if conditions change significantly.
            Alert if travel time increases beyond acceptable threshold.
            """,
            agent=traffic_agent,
            expected_output="Traffic analysis with accurate travel time estimates"
        )
    
    @staticmethod
    def create_backup_coordination_task(backup_agent) -> Task:
        """Create task for arranging backup options"""
        return Task(
            description="""Identify and arrange backup pickup options.
            
            Backup planning:
            1. List all potential backup persons (family, friends, services)
            2. Check their availability
            3. Verify authorization for child pickup
            4. Calculate costs if using services
            5. Rank options by reliability and convenience
            
            Prepare contingency plan with:
            - Primary backup option
            - Secondary backup option  
            - Emergency service option
            - Clear activation triggers
            """,
            agent=backup_agent,
            expected_output="Complete backup plan with multiple contingency options"
        )
    
    @staticmethod
    def create_emergency_response_task(coordinator_agent) -> Task:
        """Create task for handling emergency situations"""
        return Task(
            description="""Handle emergency pickup situation with immediate action required.
            
            Emergency protocol:
            1. Immediately assess all available options
            2. Contact all parents simultaneously
            3. Activate backup options in parallel
            4. Consider emergency services if needed
            5. Maintain calm, clear communication
            
            Priority is child safety and quick resolution.
            Document all actions taken for later review.
            """,
            agent=coordinator_agent,
            expected_output="Emergency response plan with immediate actions taken"
        )
    
    @staticmethod
    def create_schedule_update_task(coordinator_agent) -> Task:
        """Create task for updating all schedules after coordination"""
        return Task(
            description="""Update all family calendars and schedules after coordination.
            
            Updates required:
            1. Mark original activity as handled
            2. Add pickup assignment to parent's calendar
            3. Update child's expected pickup time
            4. Record arrangement in family system
            5. Set appropriate reminders
            
            Ensure all systems are synchronized and accurate.
            """,
            agent=coordinator_agent,
            expected_output="Confirmation that all schedules have been updated"
        )
    
    @staticmethod
    def create_learning_task(coordinator_agent) -> Task:
        """Create task for system learning and improvement"""
        return Task(
            description="""Analyze the coordination event for learning opportunities.
            
            Review:
            1. What worked well in this coordination
            2. Any delays or issues encountered
            3. Accuracy of travel time estimates
            4. Parent response times and patterns
            5. Child communication effectiveness
            
            Generate insights:
            - Patterns in schedule changes
            - Parent availability trends
            - Optimal notification timing
            - Common failure points
            
            Suggest system improvements based on analysis.
            """,
            agent=coordinator_agent,
            expected_output="Learning report with insights and improvement suggestions"
        )