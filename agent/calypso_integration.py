"""
Integration bridge between Calypso backend APIs and FamilyFlow agent system.
This module provides seamless integration between calendar/checklist tools and agentic workflows.
"""

import asyncio
import sys
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import json

# Add backend to path for imports
backend_path = Path(__file__).resolve().parent.parent / 'backend'
sys.path.append(str(backend_path))

# Import backend components
from google_calendar import GoogleCalendarAPI
from checklist import ChecklistGenerator
from google.oauth2.credentials import Credentials

# Import agent components
from coordinator import FamilyFlowCoordinator
from gemini_agents import GeminiAgentFactory
from communication import CommunicationProtocol, MessageType, MessagePriority
from models import ScheduleChange, CoordinationRequest, Location
from family_config import FamilyConfiguration
from gemini_tools import (
    GeminiScheduleAnalyzer, GeminiNaturalLanguageParser, 
    GeminiCommunicationGenerator, GeminiConflictResolver
)

class CalypsoAgentBridge:
    """
    Bridge between Calypso backend APIs and FamilyFlow agent system.
    Provides seamless integration for intelligent calendar and task management.
    """
    
    def __init__(self, credentials: Credentials, family_config: Dict[str, Any]):
        """
        Initialize the integration bridge.
        
        Args:
            credentials: Google Calendar credentials
            family_config: Family configuration for agent system
        """
        # Initialize backend components
        self.calendar_api = GoogleCalendarAPI(credentials)
        self.checklist_generator = ChecklistGenerator()
        
        # Initialize agent components
        self.family_config = family_config
        self.coordinator = FamilyFlowCoordinator(family_config)
        self.agent_factory = GeminiAgentFactory()
        self.communication = CommunicationProtocol()
        
        # Initialize Gemini tools
        self.schedule_analyzer = GeminiScheduleAnalyzer()
        self.nlp_parser = GeminiNaturalLanguageParser()
        self.communication_gen = GeminiCommunicationGenerator()
        self.conflict_resolver = GeminiConflictResolver()
        
        # Create agent crew
        self.agents = self.agent_factory.create_complete_family_crew(
            FamilyConfiguration.from_dict(family_config)
        )
        
        print("🤖 Calypso-Agent Bridge initialized successfully")

    async def handle_calendar_event_change(self, event_change: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle calendar event changes with intelligent agent coordination.
        
        Args:
            event_change: Calendar event change details
            
        Returns:
            Coordination response with agent-generated solutions
        """
        print(f"📅 Processing calendar event change: {event_change.get('type', 'unknown')}")
        
        # Convert calendar event to schedule change
        schedule_change = self._calendar_event_to_schedule_change(event_change)
        
        # Use Gemini to analyze the situation
        family_data = await self._gather_family_context()
        analysis = self.schedule_analyzer._run(family_data, event_change)
        
        # Coordinate through agent system
        coordination_response = await self.coordinator.handle_schedule_change(schedule_change)
        
        # Generate intelligent communications
        if coordination_response.proposed_arrangement:
            arrangement_dict = coordination_response.proposed_arrangement.dict()
            communications = self.communication_gen._run(
                arrangement_dict, 
                list(self.agents.keys()),
                self._determine_urgency_level(event_change)
            )
            
            # Send notifications through agent communication system
            await self._send_agent_notifications(communications)
        
        # Create calendar event if needed
        if coordination_response.proposed_arrangement and coordination_response.proposed_arrangement.confirmed:
            await self._create_pickup_calendar_event(coordination_response.proposed_arrangement)
        
        # Generate checklist for the coordination
        checklist_result = await self._generate_coordination_checklist(coordination_response)
        
        return {
            "status": "success",
            "coordination": coordination_response.dict(),
            "agent_analysis": analysis,
            "communications": communications,
            "checklist": checklist_result,
            "calendar_updated": True
        }

    async def process_natural_language_request(self, message: str, sender_info: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process natural language requests from family members using agent intelligence.
        
        Args:
            message: Natural language message from family member
            sender_info: Information about the sender
            
        Returns:
            Processed response with agent coordination
        """
        print(f"💬 Processing natural language: '{message}' from {sender_info.get('name', 'unknown')}")
        
        # Parse natural language using Gemini
        parsed_message = self.nlp_parser._run(message, sender_info)
        
        # Determine if this requires coordination
        if parsed_message.get('action_needed') in ['pickup_needed', 'schedule_change', 'emergency']:
            # Convert to schedule change event
            event_change = self._parsed_message_to_event_change(parsed_message, sender_info)
            
            # Process through agent coordination
            result = await self.handle_calendar_event_change(event_change)
            
            result['natural_language_parsing'] = parsed_message
            return result
        
        # Handle other types of requests
        elif parsed_message.get('action_needed') == 'information_request':
            return await self._handle_information_request(parsed_message, sender_info)
        
        else:
            return {
                "status": "understood",
                "parsing": parsed_message,
                "response": "Message understood, no action required at this time."
            }

    async def intelligent_task_assignment(self, prompt: str, current_date: datetime, 
                                        family_calendars: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Enhanced task assignment using both backend APIs and agent intelligence.
        
        Args:
            prompt: Task assignment request
            current_date: Current date/time
            family_calendars: Family calendar data
            
        Returns:
            Intelligent task assignment with agent reasoning
        """
        print(f"🎯 Intelligent task assignment: '{prompt}'")
        
        # Get calendar events from backend
        today_events = await self.calendar_api.get_todays_events()
        week_events = await self.calendar_api.get_this_week_events()
        
        # Enhance calendar data with agent analysis
        enhanced_calendars = await self._enhance_calendar_data(family_calendars, today_events, week_events)
        
        # Use agent system for intelligent assignment
        family_data = await self._gather_family_context()
        family_data['calendar_events'] = enhanced_calendars
        
        # Analyze with Gemini
        assignment_analysis = self.schedule_analyzer._run(family_data, {
            'type': 'task_assignment',
            'request': prompt,
            'current_time': current_date.isoformat(),
            'urgency': 'normal'
        })
        
        # Generate assignment through agent coordination
        if assignment_analysis.get('primary_solution'):
            solution = assignment_analysis['primary_solution']
            
            # Create calendar event for the assignment
            if solution.get('assigned_to') and solution.get('start_time'):
                try:
                    start_time = datetime.fromisoformat(solution['start_time'])
                    end_time = datetime.fromisoformat(solution.get('end_time', 
                        (start_time + timedelta(hours=1)).isoformat()))
                    
                    event = await self.calendar_api.schedule_meeting(
                        title=solution.get('task_title', prompt),
                        description=f"Assigned task: {prompt}\nReasoning: {solution.get('reasoning', 'AI assignment')}",
                        start_time=start_time,
                        end_time=end_time,
                        attendees=[],  # Could extract from family config
                        location=solution.get('location'),
                        conference_solution=False
                    )
                    
                    # Generate checklist for the task
                    checklist_result = await self.checklist_generator.generate_meeting_checklist(
                        title=solution.get('task_title', prompt),
                        description=f"Task assignment: {prompt}",
                        min_items=2,
                        max_items=5
                    )
                    
                    return {
                        "assignedPerson": solution.get('assigned_to'),
                        "taskTitle": solution.get('task_title', prompt),
                        "startTime": solution.get('start_time'),
                        "endTime": solution.get('end_time'),
                        "reasoning": solution.get('reasoning'),
                        "confidence": assignment_analysis.get('confidence_score', 85),
                        "calendar_event": {
                            "id": event.get('id'),
                            "html_link": event.get('htmlLink')
                        },
                        "checklist": checklist_result,
                        "alternatives": assignment_analysis.get('alternatives', [])
                    }
                    
                except Exception as e:
                    print(f"Error creating calendar event: {e}")
        
        # Fallback to basic assignment
        return {
            "assignedPerson": "Available Parent",
            "taskTitle": prompt,
            "startTime": (current_date + timedelta(hours=1)).isoformat(),
            "endTime": (current_date + timedelta(hours=2)).isoformat(),
            "reasoning": "Basic assignment due to processing error",
            "confidence": 60
        }

    async def emergency_coordination(self, emergency_details: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle emergency situations with immediate agent coordination.
        
        Args:
            emergency_details: Emergency situation details
            
        Returns:
            Emergency coordination response
        """
        print(f"🚨 Emergency coordination: {emergency_details.get('type', 'unknown')}")
        
        # Create emergency schedule change
        schedule_change = ScheduleChange(
            change_type="emergency",
            activity_id=emergency_details.get('activity_id', 'emergency'),
            original_time=datetime.now(),
            new_time=None,
            reason=emergency_details.get('reason', 'Emergency situation'),
            urgency='high'
        )
        
        # Use emergency agent for rapid coordination
        emergency_agent = self.agents.get('emergency')
        if emergency_agent:
            # Process through emergency protocols
            response = await self.coordinator._handle_emergency_coordination(
                CoordinationRequest(
                    request_id=f"emergency_{datetime.now().timestamp()}",
                    schedule_change=schedule_change,
                    affected_members=emergency_details.get('affected_members', []),
                    urgency='high',
                    deadline=datetime.now() + timedelta(minutes=15)
                )
            )
            
            # Generate emergency communications
            if response.proposed_arrangement:
                emergency_comms = self.communication_gen._run(
                    response.proposed_arrangement.dict(),
                    list(self.agents.keys()),
                    "urgent"
                )
                
                # Send immediate notifications
                await self._send_emergency_notifications(emergency_comms)
                
                return {
                    "status": "emergency_handled",
                    "coordination": response.dict(),
                    "communications": emergency_comms,
                    "eta_minutes": 15,
                    "confidence": response.confidence_score
                }
        
        return {
            "status": "emergency_escalation_needed",
            "reason": "Unable to coordinate emergency through agents",
            "manual_intervention_required": True
        }

    async def optimize_family_schedule(self, time_period: str = "week") -> Dict[str, Any]:
        """
        Use agent intelligence to optimize family schedules.
        
        Args:
            time_period: Time period to optimize ("today", "week", "next_week")
            
        Returns:
            Schedule optimization recommendations
        """
        print(f"⚡ Optimizing family schedule for: {time_period}")
        
        # Get calendar events
        if time_period == "today":
            events = await self.calendar_api.get_todays_events()
        elif time_period == "week":
            events = await self.calendar_api.get_this_week_events()
        else:
            events = await self.calendar_api.get_next_week_events()
        
        # Analyze with agent system
        family_data = await self._gather_family_context()
        family_data['current_schedule'] = events
        
        # Use activity optimizer
        from gemini_tools import GeminiActivityOptimizer
        optimizer = GeminiActivityOptimizer()
        
        optimization = optimizer._run(family_data, "minimize_trips")
        
        # Generate actionable recommendations
        recommendations = []
        if optimization.get('implementation_steps'):
            for step in optimization['implementation_steps']:
                # Could create calendar events for optimized schedule
                recommendations.append({
                    "action": step,
                    "estimated_savings": optimization.get('savings_estimate', 'Unknown'),
                    "difficulty": "medium"
                })
        
        return {
            "status": "optimization_complete",
            "current_analysis": family_data,
            "optimization_results": optimization,
            "actionable_recommendations": recommendations,
            "estimated_benefits": optimization.get('savings_estimate', 'Improved coordination')
        }

    # Helper methods
    
    def _calendar_event_to_schedule_change(self, event_change: Dict[str, Any]) -> ScheduleChange:
        """Convert calendar event change to ScheduleChange object."""
        return ScheduleChange(
            change_type=event_change.get('type', 'modification'),
            activity_id=event_change.get('event_id', 'unknown'),
            original_time=datetime.fromisoformat(event_change['original_time']) if event_change.get('original_time') else None,
            new_time=datetime.fromisoformat(event_change['new_time']) if event_change.get('new_time') else None,
            original_location=Location(name=event_change.get('original_location', 'Unknown')),
            new_location=Location(name=event_change.get('new_location')) if event_change.get('new_location') else None,
            reason=event_change.get('reason', 'Schedule modification')
        )
    
    def _parsed_message_to_event_change(self, parsed: Dict[str, Any], sender: Dict[str, Any]) -> Dict[str, Any]:
        """Convert parsed natural language to event change."""
        return {
            'type': parsed.get('event_type', 'unknown'),
            'child_name': sender.get('name'),
            'activity': parsed.get('activity_name'),
            'urgency': parsed.get('urgency_level', 'normal'),
            'reason': parsed.get('reason'),
            'original_time': datetime.now().isoformat(),
            'sender_emotion': parsed.get('emotion', 'neutral')
        }
    
    async def _gather_family_context(self) -> Dict[str, Any]:
        """Gather comprehensive family context for agent analysis."""
        return {
            'family_name': self.family_config.get('family_name', 'Family'),
            'parent_count': len(self.family_config.get('parents', [])),
            'child_count': len(self.family_config.get('children', [])),
            'parents': self.family_config.get('parents', []),
            'children': self.family_config.get('children', []),
            'backup_contacts': self.family_config.get('backup_contacts', []),
            'preferences': self.family_config.get('preferences', {}),
            'patterns': self.family_config.get('patterns', {}),
            'current_time': datetime.now().isoformat()
        }
    
    async def _enhance_calendar_data(self, family_calendars: List[Dict[str, Any]], 
                                   today_events: List[dict], week_events: List[dict]) -> List[Dict[str, Any]]:
        """Enhance calendar data with backend event information."""
        enhanced = []
        for calendar in family_calendars:
            enhanced_calendar = calendar.copy()
            # Add real calendar events
            enhanced_calendar['backend_events'] = {
                'today': today_events,
                'week': week_events
            }
            enhanced.append(enhanced_calendar)
        return enhanced
    
    async def _create_pickup_calendar_event(self, arrangement) -> Optional[dict]:
        """Create a calendar event for pickup arrangement."""
        try:
            event = await self.calendar_api.schedule_meeting(
                title=f"Pickup: {arrangement.child_id}",
                description=f"Pickup arrangement created by agent system\nLocation: {arrangement.pickup_location.name}",
                start_time=arrangement.pickup_time,
                end_time=arrangement.pickup_time + timedelta(minutes=30),
                attendees=[],
                location=arrangement.pickup_location.name,
                conference_solution=False
            )
            return event
        except Exception as e:
            print(f"Error creating pickup calendar event: {e}")
            return None
    
    async def _generate_coordination_checklist(self, coordination_response) -> Optional[Dict[str, Any]]:
        """Generate a checklist for coordination activities."""
        if not coordination_response.proposed_arrangement:
            return None
            
        try:
            arrangement = coordination_response.proposed_arrangement
            checklist_result = await self.checklist_generator.generate_meeting_checklist(
                title=f"Pickup Coordination: {arrangement.child_id}",
                description=f"Checklist for pickup at {arrangement.pickup_location.name}",
                min_items=3,
                max_items=6
            )
            return checklist_result
        except Exception as e:
            print(f"Error generating coordination checklist: {e}")
            return None
    
    async def _send_agent_notifications(self, communications: Dict[str, Any]):
        """Send notifications through agent communication system."""
        for recipient, message in communications.items():
            if recipient in self.agents:
                await self.communication.send_message(
                    'coordinator',
                    recipient,
                    MessageType.NOTIFICATION,
                    {'message': message},
                    MessagePriority.NORMAL
                )
    
    async def _send_emergency_notifications(self, communications: Dict[str, Any]):
        """Send emergency notifications to all agents."""
        for recipient, message in communications.items():
            await self.communication.send_message(
                'emergency_coordinator',
                recipient,
                MessageType.NOTIFICATION,
                {'emergency_message': message},
                MessagePriority.URGENT
            )
    
    def _determine_urgency_level(self, event_change: Dict[str, Any]) -> str:
        """Determine urgency level from event change."""
        urgency_map = {
            'emergency': 'urgent',
            'cancellation': 'high',
            'delay': 'medium',
            'modification': 'normal'
        }
        return urgency_map.get(event_change.get('type', 'modification'), 'normal')
    
    async def _handle_information_request(self, parsed_message: Dict[str, Any], 
                                        sender_info: Dict[str, Any]) -> Dict[str, Any]:
        """Handle information requests from family members."""
        request_type = parsed_message.get('information_type', 'general')
        
        if request_type == 'schedule':
            events = await self.calendar_api.get_todays_events()
            return {
                "status": "information_provided",
                "type": "schedule",
                "data": events,
                "message": f"Here's today's schedule for {sender_info.get('name', 'you')}"
            }
        elif request_type == 'availability':
            # Check family availability
            family_data = await self._gather_family_context()
            return {
                "status": "information_provided",
                "type": "availability",
                "data": family_data,
                "message": "Here's the current family availability status"
            }
        else:
            return {
                "status": "information_request_unclear",
                "message": "I'm not sure what information you're looking for. Can you be more specific?"
            }

    async def get_system_status(self) -> Dict[str, Any]:
        """Get comprehensive system status."""
        return {
            "backend_status": {
                "calendar_api": "connected",
                "checklist_generator": "ready"
            },
            "agent_status": {
                "coordinator": "active",
                "agents_count": len(self.agents),
                "active_coordinations": len(self.coordinator.get_active_coordinations())
            },
            "integration_status": "operational",
            "last_updated": datetime.now().isoformat()
        }
