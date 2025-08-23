"""CrewAI Tools for FamilyFlow agents"""

from crewai_tools import BaseTool
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from pydantic import Field
import json
import requests
from database import ConvexDatabase
from models import (
    FamilyMember, Activity, Schedule, ScheduleChange, 
    PickupArrangement, AgentMessage, ActivityStatus,
    AvailabilityStatus, Location
)

class ActivityMonitorTool(BaseTool):
    """Tool for monitoring child activity changes"""
    name: str = "Activity Monitor"
    description: str = "Monitor and detect changes in child activities"
    
    db: ConvexDatabase = Field(default_factory=ConvexDatabase)
    
    def _run(self, child_id: str) -> Dict[str, Any]:
        """Check for activity changes for a specific child"""
        activities = self.db.get_activities_by_child(child_id)
        changes = []
        
        for activity in activities:
            if activity.status in [ActivityStatus.CANCELED, ActivityStatus.DELAYED]:
                changes.append({
                    "activity_id": activity.id,
                    "name": activity.name,
                    "status": activity.status.value,
                    "original_time": activity.scheduled_start.isoformat(),
                    "location": activity.location.dict()
                })
        
        return {
            "child_id": child_id,
            "changes_detected": len(changes) > 0,
            "changes": changes
        }

class ScheduleAnalyzerTool(BaseTool):
    """Tool for analyzing family schedules"""
    name: str = "Schedule Analyzer"
    description: str = "Analyze family member schedules and identify conflicts"
    
    db: ConvexDatabase = Field(default_factory=ConvexDatabase)
    
    def _run(self, date: str, family_member_ids: List[str]) -> Dict[str, Any]:
        """Analyze schedules for multiple family members on a given date"""
        target_date = datetime.fromisoformat(date)
        schedules = {}
        conflicts = []
        
        for member_id in family_member_ids:
            schedule = self.db.get_member_schedule(member_id, target_date)
            if schedule:
                schedules[member_id] = {
                    "activities": [a.dict() for a in schedule.activities],
                    "commitments": schedule.commitments,
                    "availability": schedule.availability_windows
                }
                
                # Check for conflicts
                for activity in schedule.activities:
                    if activity.pickup_required and not activity.assigned_pickup:
                        conflicts.append({
                            "type": "unassigned_pickup",
                            "activity": activity.name,
                            "time": activity.scheduled_end.isoformat()
                        })
        
        return {
            "date": date,
            "schedules": schedules,
            "conflicts": conflicts,
            "has_conflicts": len(conflicts) > 0
        }

class ParentAvailabilityTool(BaseTool):
    """Tool for checking parent availability"""
    name: str = "Parent Availability Checker"
    description: str = "Check if a parent is available at a specific time"
    
    db: ConvexDatabase = Field(default_factory=ConvexDatabase)
    
    def _run(self, parent_id: str, datetime_str: str, duration_minutes: int = 30) -> Dict[str, Any]:
        """Check parent availability for a specific time window"""
        check_time = datetime.fromisoformat(datetime_str)
        end_time = check_time + timedelta(minutes=duration_minutes)
        
        schedule = self.db.get_member_schedule(parent_id, check_time)
        
        if not schedule:
            return {
                "parent_id": parent_id,
                "available": True,
                "status": AvailabilityStatus.AVAILABLE.value,
                "conflicts": []
            }
        
        conflicts = []
        is_available = True
        
        # Check against commitments
        for commitment in schedule.commitments:
            commit_start = datetime.fromisoformat(commitment['startTime'])
            commit_end = datetime.fromisoformat(commitment['endTime'])
            
            if not (end_time <= commit_start or check_time >= commit_end):
                is_available = False
                conflicts.append({
                    "type": "commitment",
                    "title": commitment['title'],
                    "priority": commitment['priority'],
                    "can_reschedule": commitment['canReschedule']
                })
        
        # Check availability windows
        availability_status = AvailabilityStatus.UNKNOWN
        for window in schedule.availability_windows:
            window_start = datetime.fromisoformat(window['startTime'])
            window_end = datetime.fromisoformat(window['endTime'])
            
            if window_start <= check_time < window_end:
                availability_status = AvailabilityStatus[window['status'].upper()]
                break
        
        return {
            "parent_id": parent_id,
            "available": is_available and availability_status == AvailabilityStatus.AVAILABLE,
            "status": availability_status.value,
            "conflicts": conflicts,
            "check_time": datetime_str,
            "duration": duration_minutes
        }

class TravelTimeTool(BaseTool):
    """Tool for calculating travel time between locations"""
    name: str = "Travel Time Calculator"
    description: str = "Calculate travel time between two locations"
    
    def _run(self, origin: Dict[str, Any], destination: Dict[str, Any], 
             departure_time: Optional[str] = None) -> Dict[str, Any]:
        """Calculate travel time with traffic consideration"""
        # In production, this would use Google Maps API or similar
        # For now, using a simple distance-based estimation
        
        if 'latitude' in origin and 'longitude' in origin and \
           'latitude' in destination and 'longitude' in destination:
            # Haversine formula for distance
            import math
            R = 6371  # Earth's radius in km
            
            lat1, lon1 = math.radians(origin['latitude']), math.radians(origin['longitude'])
            lat2, lon2 = math.radians(destination['latitude']), math.radians(destination['longitude'])
            
            dlat = lat2 - lat1
            dlon = lon2 - lon1
            
            a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
            c = 2 * math.asin(math.sqrt(a))
            distance = R * c
            
            # Assume average speed of 40 km/h in city
            travel_time_minutes = int((distance / 40) * 60)
            
            # Add traffic factor for peak hours
            if departure_time:
                hour = datetime.fromisoformat(departure_time).hour
                if 7 <= hour <= 9 or 17 <= hour <= 19:
                    travel_time_minutes = int(travel_time_minutes * 1.3)
        else:
            # Default estimation
            travel_time_minutes = 20
        
        return {
            "origin": origin.get('name', 'Unknown'),
            "destination": destination.get('name', 'Unknown'),
            "travel_time_minutes": travel_time_minutes,
            "departure_time": departure_time,
            "traffic_considered": True
        }

class CoordinationDecisionTool(BaseTool):
    """Tool for making coordination decisions"""
    name: str = "Coordination Decision Engine"
    description: str = "Make intelligent decisions for pickup coordination"
    
    db: ConvexDatabase = Field(default_factory=ConvexDatabase)
    
    def _run(self, schedule_change: Dict[str, Any], 
             available_parents: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Make a coordination decision based on available information"""
        
        if not available_parents:
            return {
                "success": False,
                "reason": "No available parents",
                "recommendation": None,
                "alternatives": []
            }
        
        # Score each parent based on various factors
        scored_parents = []
        for parent in available_parents:
            score = 100  # Base score
            
            # Factor in travel time
            if 'travel_time' in parent:
                score -= parent['travel_time'] * 0.5
            
            # Factor in conflicts
            if 'conflicts' in parent:
                score -= len(parent['conflicts']) * 20
            
            # Factor in preference
            if parent.get('is_preferred', False):
                score += 30
            
            scored_parents.append({
                **parent,
                'coordination_score': score
            })
        
        # Sort by score
        scored_parents.sort(key=lambda x: x['coordination_score'], reverse=True)
        
        # Create recommendation
        best_option = scored_parents[0]
        alternatives = scored_parents[1:3] if len(scored_parents) > 1 else []
        
        arrangement = {
            "activity_id": schedule_change.get('activity_id'),
            "assigned_to": best_option['parent_id'],
            "pickup_time": schedule_change.get('pickup_time'),
            "estimated_travel_time": best_option.get('travel_time', 20),
            "confidence_score": min(best_option['coordination_score'] / 100, 1.0)
        }
        
        return {
            "success": True,
            "recommendation": arrangement,
            "alternatives": alternatives,
            "reasoning": f"Selected based on availability and {best_option.get('travel_time', 20)} minute travel time"
        }

class CommunicationTool(BaseTool):
    """Tool for sending messages between agents"""
    name: str = "Agent Communication"
    description: str = "Send messages between agents in the FamilyFlow system"
    
    db: ConvexDatabase = Field(default_factory=ConvexDatabase)
    
    def _run(self, sender_id: str, recipient_id: str, 
             message_type: str, content: Dict[str, Any],
             priority: str = "normal", requires_response: bool = False) -> Dict[str, Any]:
        """Send a message from one agent to another"""
        
        message = AgentMessage(
            sender_id=sender_id,
            recipient_id=recipient_id,
            message_type=message_type,
            content=content,
            priority=priority,
            requires_response=requires_response
        )
        
        message_id = self.db.send_agent_message(message)
        
        return {
            "success": True,
            "message_id": message_id,
            "sent_to": recipient_id,
            "timestamp": message.timestamp.isoformat()
        }

class NotificationTool(BaseTool):
    """Tool for sending notifications to family members"""
    name: str = "Family Notifier"
    description: str = "Send notifications to family members via their preferred channels"
    
    def _run(self, recipient_id: str, notification_type: str, 
             title: str, message: str, priority: str = "normal") -> Dict[str, Any]:
        """Send a notification to a family member"""
        
        # In production, this would integrate with SMS, email, push notifications
        # For now, we'll simulate the notification
        
        notification_channels = []
        success = False
        
        # Simulate sending through different channels based on priority
        if priority == "urgent":
            notification_channels = ["sms", "push", "email"]
            success = True
        elif priority == "high":
            notification_channels = ["push", "email"]
            success = True
        else:
            notification_channels = ["email"]
            success = True
        
        return {
            "success": success,
            "recipient_id": recipient_id,
            "channels_used": notification_channels,
            "title": title,
            "message": message[:200],  # Truncate for response
            "priority": priority,
            "timestamp": datetime.now().isoformat()
        }

class CalendarIntegrationTool(BaseTool):
    """Tool for integrating with calendar systems"""
    name: str = "Calendar Integration"
    description: str = "Read and update calendar events"
    
    def _run(self, action: str, member_id: str, 
             event_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Interact with calendar systems"""
        
        if action == "read":
            # Simulate reading calendar events
            return {
                "success": True,
                "member_id": member_id,
                "events": [
                    {
                        "title": "Team Meeting",
                        "start": "2024-01-15T14:00:00",
                        "end": "2024-01-15T15:00:00",
                        "can_reschedule": False
                    }
                ]
            }
        elif action == "update" and event_data:
            # Simulate updating calendar
            return {
                "success": True,
                "member_id": member_id,
                "action": "updated",
                "event": event_data
            }
        else:
            return {
                "success": False,
                "error": "Invalid action or missing event data"
            }

class BackupOptionsTool(BaseTool):
    """Tool for finding backup pickup options"""
    name: str = "Backup Options Finder"
    description: str = "Find alternative pickup options when parents are unavailable"
    
    db: ConvexDatabase = Field(default_factory=ConvexDatabase)
    
    def _run(self, child_id: str, pickup_time: str, 
             excluded_ids: List[str] = None) -> Dict[str, Any]:
        """Find backup pickup options"""
        
        excluded_ids = excluded_ids or []
        backup_options = []
        
        # Get all potential backup people (other parents, guardians)
        all_members = self.db.get_family_members_by_role("parent")
        all_members.extend(self.db.get_family_members_by_role("guardian"))
        
        for member in all_members:
            if member.id not in excluded_ids:
                # Check if they could be available
                backup_options.append({
                    "member_id": member.id,
                    "name": member.name,
                    "role": member.role.value,
                    "estimated_availability": "unknown",
                    "requires_confirmation": True
                })
        
        # Add ride service as last resort
        backup_options.append({
            "service": "ride_service",
            "name": "Authorized Ride Service",
            "estimated_cost": 25,
            "requires_authorization": True
        })
        
        return {
            "child_id": child_id,
            "pickup_time": pickup_time,
            "backup_options": backup_options,
            "total_options": len(backup_options)
        }