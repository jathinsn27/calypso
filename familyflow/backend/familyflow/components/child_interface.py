#!/usr/bin/env python3
"""
ChildInterface Backend Handler

Handles child-specific operations, schedule management, and communication.
"""

import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import asdict, dataclass
from pathlib import Path

from ..models.family import Family, Parent, Child, Activity
from ..models.communication import Message, MessageType, MessageStatus
from ..config.family_config import FamilyConfigManager
from ..core.coordinator import FamilyCoordinator


@dataclass
class ChildInterfaceRequest:
    """Request for child interface data."""
    family_id: str
    child_name: str
    view_type: str = "overview"  # overview, schedule, communication, emergency
    date: Optional[str] = None  # ISO date string, defaults to today


@dataclass
class ChildInterfaceResponse:
    """Response containing child interface data."""
    success: bool
    family_id: str
    child_name: str
    data: Optional[Dict[str, Any]] = None
    message: str = ""
    errors: Optional[List[str]] = None


@dataclass
class ChildStatus:
    """Child status and activity information."""
    name: str
    age: int
    activities_count: int
    preferred_pickup_parent: Optional[str]
    special_needs: Optional[str]
    emergency_contact: str
    current_status: str  # at_home, at_activity, in_transit, emergency
    location: str
    next_activity: Optional[Dict[str, Any]] = None


@dataclass
class ChildSchedule:
    """Child's schedule information."""
    today_activities: List[Dict[str, Any]]
    weekly_overview: Dict[str, int]
    upcoming_activities: List[Dict[str, Any]]
    conflicts: List[Dict[str, Any]]


@dataclass
class CommunicationData:
    """Communication information for a child."""
    messages: List[Dict[str, Any]]
    emergency_contacts: List[Dict[str, Any]]
    communication_preferences: Dict[str, Any]


@dataclass
class EmergencyData:
    """Emergency information for a child."""
    emergency_contacts: List[Dict[str, Any]]
    medical_info: Dict[str, Any]
    safety_protocols: List[Dict[str, Any]]
    emergency_history: List[Dict[str, Any]]


class ChildInterfaceHandler:
    """
    Backend handler for the ChildInterface component.
    
    Handles:
    - Child-specific data and status
    - Schedule management and activity tracking
    - Communication and messaging
    - Emergency information and safety protocols
    """
    
    def __init__(self, config_dir: str = "configs"):
        """Initialize the child interface handler."""
        self.config_manager = FamilyConfigManager(config_dir)
        self.coordinator = None  # Will be initialized when family is loaded
    
    def get_child_data(self, request: ChildInterfaceRequest) -> ChildInterfaceResponse:
        """Get comprehensive data for a specific child."""
        try:
            # Load family configuration
            family = self.config_manager.load_family_config(request.family_id)
            if not family:
                return ChildInterfaceResponse(
                    success=False,
                    family_id=request.family_id,
                    child_name=request.child_name,
                    message="Family configuration not found",
                    errors=["Family ID not found"]
                )
            
            # Find the specified child
            child = None
            for c in family.children:
                if c.name == request.child_name:
                    child = c
                    break
            
            if not child:
                return ChildInterfaceResponse(
                    success=False,
                    family_id=request.family_id,
                    child_name=request.child_name,
                    message="Child not found in family",
                    errors=["Child name not found"]
                )
            
            # Initialize coordinator if not already done
            if self.coordinator is None or self.coordinator.family.family_id != request.family_id:
                self.coordinator = FamilyCoordinator(family)
            
            # Get data based on view type
            if request.view_type == "overview":
                data = self._get_child_overview(family, child)
            elif request.view_type == "schedule":
                data = self._get_child_schedule(family, child, request.date)
            elif request.view_type == "communication":
                data = self._get_child_communication(family, child)
            elif request.view_type == "emergency":
                data = self._get_child_emergency(family, child)
            else:
                return ChildInterfaceResponse(
                    success=False,
                    family_id=request.family_id,
                    child_name=request.child_name,
                    message="Invalid view type",
                    errors=["Unsupported view type"]
                )
            
            return ChildInterfaceResponse(
                success=True,
                family_id=family.family_id,
                child_name=child.name,
                data=data,
                message="Child data retrieved successfully"
            )
            
        except Exception as e:
            return ChildInterfaceResponse(
                success=False,
                family_id=request.family_id,
                child_name=request.child_name,
                message=f"Error retrieving child data: {str(e)}",
                errors=[str(e)]
            )
    
    def _get_child_overview(self, family: Family, child: Child) -> Dict[str, Any]:
        """Get child overview data."""
        # Get child status
        child_status = self._get_child_status(family, child)
        
        # Get today's activities
        today_activities = self._get_child_activities_for_date(family, child, datetime.now().strftime("%Y-%m-%d"))
        
        # Get quick stats
        quick_stats = self._get_child_quick_stats(family, child)
        
        # Get safety alerts
        safety_alerts = self._get_safety_alerts(family, child)
        
        return {
            "child_status": asdict(child_status),
            "today_activities": today_activities,
            "quick_stats": quick_stats,
            "safety_alerts": safety_alerts
        }
    
    def _get_child_schedule(self, family: Family, child: Child, date: Optional[str]) -> Dict[str, Any]:
        """Get child schedule data."""
        target_date = date or datetime.now().strftime("%Y-%m-%d")
        
        # Get today's activities
        today_activities = self._get_child_activities_for_date(family, child, target_date)
        
        # Get weekly overview
        weekly_overview = self._get_child_weekly_overview(family, child)
        
        # Get upcoming activities
        upcoming_activities = self._get_upcoming_activities(family, child)
        
        # Get conflicts
        conflicts = self._detect_child_conflicts(family, child)
        
        return {
            "today_activities": today_activities,
            "weekly_overview": weekly_overview,
            "upcoming_activities": upcoming_activities,
            "conflicts": conflicts
        }
    
    def _get_child_communication(self, family: Family, child: Child) -> Dict[str, Any]:
        """Get child communication data."""
        # Get messages
        messages = self._get_child_messages(family, child)
        
        # Get emergency contacts
        emergency_contacts = self._get_emergency_contacts(family, child)
        
        # Get communication preferences
        communication_preferences = self._get_communication_preferences(family, child)
        
        return {
            "messages": messages,
            "emergency_contacts": emergency_contacts,
            "communication_preferences": communication_preferences
        }
    
    def _get_child_emergency(self, family: Family, child: Child) -> Dict[str, Any]:
        """Get child emergency data."""
        # Get emergency contacts
        emergency_contacts = self._get_emergency_contacts(family, child)
        
        # Get medical information
        medical_info = self._get_medical_info(family, child)
        
        # Get safety protocols
        safety_protocols = self._get_safety_protocols(family, child)
        
        # Get emergency history
        emergency_history = self._get_emergency_history(family, child)
        
        return {
            "emergency_contacts": emergency_contacts,
            "medical_info": medical_info,
            "safety_protocols": safety_protocols,
            "emergency_history": emergency_history
        }
    
    def _get_child_status(self, family: Family, child: Child) -> ChildStatus:
        """Get current status of a child."""
        # Mock status based on current time and activities
        current_hour = datetime.now().hour
        current_time = datetime.now().strftime("%H:%M")
        
        # Determine current status based on time and activities
        if current_hour < 7 or current_hour > 21:
            status = "at_home"
            location = "Home"
        elif 8 <= current_hour <= 16:
            # Check if child has activities during school hours
            if any(activity.day.lower() == datetime.now().strftime("%A").lower() for activity in child.activities):
                status = "at_activity"
                location = "School/Activity"
            else:
                status = "at_home"
                location = "Home"
        else:
            status = "at_home"
            location = "Home"
        
        # Get next activity
        next_activity = self._get_next_activity(family, child)
        
        return ChildStatus(
            name=child.name,
            age=child.age,
            activities_count=len(child.activities),
            preferred_pickup_parent=child.preferred_pickup_parent,
            special_needs=child.special_needs,
            emergency_contact=child.emergency_contact,
            current_status=status,
            location=location,
            next_activity=next_activity
        )
    
    def _get_child_activities_for_date(self, family: Family, child: Child, date_str: str) -> List[Dict[str, Any]]:
        """Get activities for a specific date for a specific child."""
        try:
            target_date = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
            day_name = target_date.strftime("%A")
            
            activities = []
            for activity in child.activities:
                if activity.day.lower() == day_name.lower():
                    # Get assigned parent
                    assigned_parent = self._get_assigned_parent(family, child, activity)
                    
                    activities.append({
                        "name": activity.name,
                        "time": activity.time,
                        "location": activity.location,
                        "duration": activity.duration,
                        "emergency_contact": activity.emergency_contact,
                        "cancellation_probability": activity.cancellation_probability,
                        "assigned_parent": assigned_parent,
                        "status": "scheduled"
                    })
            
            return activities
            
        except Exception:
            return []
    
    def _get_child_weekly_overview(self, family: Family, child: Child) -> Dict[str, int]:
        """Get weekly activity overview for a specific child."""
        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        weekly_overview = {}
        
        for day in days:
            count = 0
            for activity in child.activities:
                if activity.day.lower() == day.lower():
                    count += 1
            weekly_overview[day] = count
        
        return weekly_overview
    
    def _get_upcoming_activities(self, family: Family, child: Child) -> List[Dict[str, Any]]:
        """Get upcoming activities for a child."""
        upcoming = []
        current_date = datetime.now()
        
        # Get activities for the next 7 days
        for i in range(7):
            future_date = current_date + timedelta(days=i)
            day_name = future_date.strftime("%A")
            
            for activity in child.activities:
                if activity.day.lower() == day_name.lower():
                    upcoming.append({
                        "name": activity.name,
                        "day": day_name,
                        "date": future_date.strftime("%Y-%m-%d"),
                        "time": activity.time,
                        "location": activity.location,
                        "duration": activity.duration,
                        "days_until": i
                    })
        
        # Sort by days until
        upcoming.sort(key=lambda x: x["days_until"])
        return upcoming[:5]  # Return only next 5 activities
    
    def _detect_child_conflicts(self, family: Family, child: Child) -> List[Dict[str, Any]]:
        """Detect conflicts for a specific child."""
        conflicts = []
        
        # Check for overlapping activities on the same day
        activities_by_day = {}
        for activity in child.activities:
            day = activity.day.lower()
            if day not in activities_by_day:
                activities_by_day[day] = []
            activities_by_day[day].append(activity)
        
        for day, activities in activities_by_day.items():
            if len(activities) > 1:
                # Simple time conflict detection (in real app, would parse actual times)
                for i, activity1 in enumerate(activities):
                    for activity2 in activities[i+1:]:
                        if activity1.time == activity2.time:
                            conflicts.append({
                                "type": "time_conflict",
                                "description": f"Overlapping activities: {activity1.name} and {activity2.name}",
                                "day": day.capitalize(),
                                "time": activity1.time,
                                "severity": "high"
                            })
        
        # Check for too many activities
        if len(child.activities) > 4:
            conflicts.append({
                "type": "over_scheduled",
                "description": f"{child.name} has {len(child.activities)} activities - consider reducing",
                "severity": "medium"
            })
        
        return conflicts
    
    def _get_child_messages(self, family: Family, child: Child) -> List[Dict[str, Any]]:
        """Get messages for a specific child."""
        # Mock messages (in real app, would query message database)
        messages = []
        
        # Generate mock messages based on child activities
        for activity in child.activities:
            # Mock activity reminder
            messages.append({
                "id": f"msg_{len(messages) + 1}",
                "type": "reminder",
                "title": f"Activity Reminder: {activity.name}",
                "content": f"Don't forget your {activity.name} today at {activity.time}",
                "sender": "FamilyFlow System",
                "timestamp": "2 hours ago",
                "status": "read",
                "priority": "medium"
            })
            
            # Mock coordination message
            if activity.cancellation_probability > 0.1:
                messages.append({
                    "id": f"msg_{len(messages) + 1}",
                    "type": "coordination",
                    "title": f"Pickup Coordination for {activity.name}",
                    "content": f"Your {activity.name} pickup has been coordinated",
                    "sender": "Mom",
                    "timestamp": "1 day ago",
                    "status": "unread",
                    "priority": "high"
                })
        
        # Sort by timestamp (most recent first)
        messages.sort(key=lambda x: x["id"], reverse=True)
        return messages[:10]  # Return only 10 most recent messages
    
    def _get_emergency_contacts(self, family: Family, child: Child) -> List[Dict[str, Any]]:
        """Get emergency contacts for a specific child."""
        contacts = []
        
        # Add primary emergency contact
        contacts.append({
            "name": "Emergency Services",
            "phone": "911",
            "type": "emergency",
            "priority": "high",
            "description": "Primary emergency contact"
        })
        
        # Add child's emergency contact if different from 911
        if child.emergency_contact != "911":
            contacts.append({
                "name": "Child Emergency Contact",
                "phone": child.emergency_contact,
                "type": "emergency",
                "priority": "high",
                "description": "Child's designated emergency contact"
            })
        
        # Add parents as emergency contacts
        for parent in family.parents:
            contacts.append({
                "name": f"{parent.name} (Parent)",
                "phone": "Parent Phone",  # In real app, would have actual phone numbers
                "type": "parent",
                "priority": "high",
                "description": f"Primary parent - {parent.work_schedule.value} schedule"
            })
        
        # Add activity emergency contacts
        for activity in child.activities:
            if activity.emergency_contact and activity.emergency_contact != "Coach/Instructor":
                contacts.append({
                    "name": f"{activity.emergency_contact} ({activity.name})",
                    "phone": "Activity Phone",  # In real app, would have actual phone numbers
                    "type": "activity",
                    "priority": "medium",
                    "description": f"Emergency contact for {activity.name}"
                })
        
        return contacts
    
    def _get_medical_info(self, family: Family, child: Child) -> Dict[str, Any]:
        """Get medical information for a specific child."""
        medical_info = {
            "age": child.age,
            "allergies": [],
            "medications": [],
            "medical_conditions": [],
            "blood_type": "Unknown",
            "insurance": "Family Insurance"
        }
        
        # Add special needs as medical conditions
        if child.special_needs:
            medical_info["medical_conditions"].append(child.special_needs)
        
        # Mock additional medical info based on age
        if child.age < 5:
            medical_info["vaccinations"] = "Up to date"
            medical_info["pediatrician"] = "Dr. Smith"
        elif child.age < 12:
            medical_info["vaccinations"] = "Up to date"
            medical_info["pediatrician"] = "Dr. Johnson"
        else:
            medical_info["vaccinations"] = "Up to date"
            medical_info["pediatrician"] = "Dr. Williams"
        
        return medical_info
    
    def _get_safety_protocols(self, family: Family, child: Child) -> List[Dict[str, Any]]:
        """Get safety protocols for a specific child."""
        protocols = [
            {
                "id": "emergency_911",
                "title": "Emergency 911 Protocol",
                "description": "Call 911 immediately for any life-threatening emergency",
                "steps": [
                    "Stay calm and assess the situation",
                    "Call 911 if life is in danger",
                    "Provide your location and emergency details",
                    "Follow dispatcher instructions"
                ],
                "priority": "critical"
            },
            {
                "id": "parent_contact",
                "title": "Parent Contact Protocol",
                "description": "Contact parents immediately for any non-life-threatening emergency",
                "steps": [
                    "Call primary parent first",
                    "If no answer, call secondary parent",
                    "Leave detailed message if needed",
                    "Wait for callback"
                ],
                "priority": "high"
            }
        ]
        
        # Add activity-specific safety protocols
        for activity in child.activities:
            if "swimming" in activity.name.lower():
                protocols.append({
                    "id": f"swimming_safety_{activity.name.lower().replace(' ', '_')}",
                    "title": f"Swimming Safety for {activity.name}",
                    "description": "Water safety protocols for swimming activities",
                    "steps": [
                        "Never swim alone",
                        "Stay in designated areas",
                        "Follow lifeguard instructions",
                        "Report any safety concerns immediately"
                    ],
                    "priority": "high"
                })
            elif "soccer" in activity.name.lower():
                protocols.append({
                    "id": f"soccer_safety_{activity.name.lower().replace(' ', '_')}",
                    "title": f"Soccer Safety for {activity.name}",
                    "description": "Sports safety protocols for soccer activities",
                    "steps": [
                        "Wear appropriate safety gear",
                        "Stay hydrated during practice",
                        "Report any injuries immediately",
                        "Follow coach safety instructions"
                    ],
                    "priority": "medium"
                })
        
        return protocols
    
    def _get_emergency_history(self, family: Family, child: Child) -> List[Dict[str, Any]]:
        """Get emergency history for a specific child."""
        # Mock emergency history (in real app, would query emergency database)
        history = []
        
        # Generate mock emergency events based on child activities
        for i, activity in enumerate(child.activities):
            if i == 0:  # First activity
                history.append({
                    "id": f"emergency_{len(history) + 1}",
                    "date": "2024-01-15",
                    "type": "minor_injury",
                    "description": f"Minor scrape during {activity.name}",
                    "severity": "low",
                    "resolved": True,
                    "resolution_time": "30 minutes",
                    "action_taken": "Applied first aid, continued activity"
                })
            elif i == 1:  # Second activity
                history.append({
                    "id": f"emergency_{len(history) + 1}",
                    "date": "2024-01-10",
                    "type": "activity_cancellation",
                    "description": f"{activity.name} cancelled due to weather",
                    "severity": "low",
                    "resolved": True,
                    "resolution_time": "2 hours",
                    "action_taken": "Rescheduled for next week"
                })
        
        # Sort by date (most recent first)
        history.sort(key=lambda x: x["date"], reverse=True)
        return history[:5]  # Return only 5 most recent events
    
    def _get_child_quick_stats(self, family: Family, child: Child) -> Dict[str, Any]:
        """Get quick statistics for a child."""
        # Calculate activity statistics
        total_activities = len(child.activities)
        weekly_activities = sum(1 for activity in child.activities if activity.day.lower() in ["monday", "tuesday", "wednesday", "thursday", "friday"])
        weekend_activities = total_activities - weekly_activities
        
        # Calculate average cancellation probability
        if total_activities > 0:
            avg_cancellation = sum(activity.cancellation_probability for activity in child.activities) / total_activities
        else:
            avg_cancellation = 0
        
        return {
            "total_activities": total_activities,
            "weekly_activities": weekly_activities,
            "weekend_activities": weekend_activities,
            "avg_cancellation_probability": round(avg_cancellation * 100, 1),
            "preferred_pickup_parent": child.preferred_pickup_parent or "Not specified",
            "special_needs": child.special_needs or "None"
        }
    
    def _get_safety_alerts(self, family: Family, child: Child) -> List[Dict[str, Any]]:
        """Get safety alerts for a child."""
        alerts = []
        
        # Check for high cancellation probability activities
        for activity in child.activities:
            if activity.cancellation_probability > 0.2:
                alerts.append({
                    "id": f"alert_{len(alerts) + 1}",
                    "type": "high_cancellation_risk",
                    "title": f"High Cancellation Risk: {activity.name}",
                    "description": f"{activity.name} has a {activity.cancellation_probability * 100}% chance of cancellation",
                    "severity": "medium",
                    "recommendation": "Have backup plans ready"
                })
        
        # Check for special needs
        if child.special_needs:
            alerts.append({
                "id": f"alert_{len(alerts) + 1}",
                "type": "special_needs",
                "title": f"Special Needs Alert: {child.name}",
                "description": f"{child.name} has special needs: {child.special_needs}",
                "severity": "high",
                "recommendation": "Ensure all caregivers are aware and prepared"
            })
        
        # Check for too many activities
        if len(child.activities) > 4:
            alerts.append({
                "id": f"alert_{len(alerts) + 1}",
                "type": "over_scheduled",
                "title": f"Over-scheduled Alert: {child.name}",
                "description": f"{child.name} has {len(child.activities)} activities - may lead to stress",
                "severity": "medium",
                "recommendation": "Consider reducing activities or adding breaks"
            })
        
        return alerts
    
    def _get_next_activity(self, family: Family, child: Child) -> Optional[Dict[str, Any]]:
        """Get the next upcoming activity for a child."""
        current_time = datetime.now()
        current_day = current_time.strftime("%A")
        
        # Find today's activities
        today_activities = []
        for activity in child.activities:
            if activity.day.lower() == current_day.lower():
                today_activities.append(activity)
        
        if not today_activities:
            return None
        
        # Find the next activity (simplified - in real app would parse actual times)
        # For now, return the first activity of the day
        next_activity = today_activities[0]
        
        return {
            "name": next_activity.name,
            "time": next_activity.time,
            "location": next_activity.location,
            "duration": next_activity.duration,
            "assigned_parent": self._get_assigned_parent(family, child, next_activity)
        }
    
    def _get_assigned_parent(self, family: Family, child: Child, activity: Activity) -> str:
        """Get the parent assigned to pick up a child for an activity."""
        # Simple assignment logic - prefer child's preferred parent if available
        if child.preferred_pickup_parent:
            for parent in family.parents:
                if parent.name == child.preferred_pickup_parent and parent.availability_score >= 6:
                    return parent.name
        
        # Otherwise, assign to most available parent
        available_parents = [p for p in family.parents if p.availability_score >= 5]
        if available_parents:
            return max(available_parents, key=lambda p: p.availability_score).name
        
        return "Unassigned"
    
    def _get_communication_preferences(self, family: Family, child: Child) -> Dict[str, Any]:
        """Get communication preferences for a child."""
        return {
            "notification_methods": ["app", "email", "sms"],
            "frequency": "real_time",
            "language": "English",
            "accessibility": "standard",
            "parent_approval_required": True,
            "emergency_override": True
        }
    
    def update_child_preferences(self, family_id: str, child_name: str, preferences: Dict[str, Any]) -> bool:
        """Update child preferences."""
        try:
            family = self.config_manager.load_family_config(family_id)
            if not family:
                return False
            
            # Find and update child
            for child in family.children:
                if child.name == child_name:
                    # Update child preferences
                    if "preferred_pickup_parent" in preferences:
                        child.preferred_pickup_parent = preferences["preferred_pickup_parent"]
                    
                    if "special_needs" in preferences:
                        child.special_needs = preferences["special_needs"]
                    
                    if "emergency_contact" in preferences:
                        child.emergency_contact = preferences["emergency_contact"]
                    
                    # Save updated configuration
                    return self.config_manager.save_family_config(family)
            
            return False
            
        except Exception:
            return False
    
    def create_emergency_alert(self, family_id: str, child_name: str, alert_data: Dict[str, Any]) -> bool:
        """Create an emergency alert for a child."""
        try:
            # This would integrate with the emergency system
            # For now, we'll just return success
            return True
        except Exception:
            return False
    
    def send_message(self, family_id: str, child_name: str, message_data: Dict[str, Any]) -> bool:
        """Send a message to/from a child."""
        try:
            # This would integrate with the messaging system
            # For now, we'll just return success
            return True
        except Exception:
            return False


# Example usage and testing
if __name__ == "__main__":
    # Create handler instance
    handler = ChildInterfaceHandler()
    
    # Example child interface request
    example_request = ChildInterfaceRequest(
        family_id="sarah_mike_family_12345",
        child_name="Emma",
        view_type="overview"
    )
    
    # Test the handler
    print("Testing ChildInterface Handler...")
    print("=" * 50)
    
    # Get child data
    response = handler.get_child_data(example_request)
    print(f"Child data retrieval: {'✅ SUCCESS' if response.success else '❌ FAILED'}")
    
    if response.success:
        print(f"Family ID: {response.family_id}")
        print(f"Child Name: {response.child_name}")
        print(f"Message: {response.message}")
        
        if response.data:
            print(f"\nChild Data:")
            for key, value in response.data.items():
                print(f"  - {key}: {value}")
    else:
        print(f"Error: {response.message}")
        if response.errors:
            print("Errors:")
            for error in response.errors:
                print(f"  - {error}")
    
    print("\nChildInterface Handler test completed!")
