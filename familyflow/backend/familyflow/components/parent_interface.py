#!/usr/bin/env python3
"""
ParentInterface Backend Handler

Handles parent-specific operations, preferences, and coordination requests.
"""

import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import asdict, dataclass
from pathlib import Path

from ..models.family import Family, Parent, Child, Activity, WorkSchedule, PickupPreference
from ..models.coordination import CoordinationRequest, CoordinationStatus, CoordinationPriority
from ..config.family_config import FamilyConfigManager
from ..core.coordinator import FamilyCoordinator


@dataclass
class ParentInterfaceRequest:
    """Request for parent interface data."""
    family_id: str
    parent_name: str
    view_type: str = "overview"  # overview, schedule, coordination, preferences
    date: Optional[str] = None  # ISO date string, defaults to today


@dataclass
class ParentInterfaceResponse:
    """Response containing parent interface data."""
    success: bool
    family_id: str
    parent_name: str
    data: Optional[Dict[str, Any]] = None
    message: str = ""
    errors: Optional[List[str]] = None


@dataclass
class ParentStatus:
    """Parent status and availability information."""
    name: str
    work_schedule: str
    pickup_preference: str
    work_location: str
    availability_score: int
    current_status: str  # available, busy, in_transit, unavailable
    until: Optional[str] = None  # When current status expires


@dataclass
class ParentSchedule:
    """Parent's schedule information."""
    today_activities: List[Dict[str, Any]]
    weekly_overview: Dict[str, int]
    assigned_pickups: List[Dict[str, Any]]
    conflicts: List[Dict[str, Any]]


@dataclass
class CoordinationRequestData:
    """Coordination request information."""
    id: str
    child: str
    activity: str
    time: str
    location: str
    reason: str
    urgency: str
    status: str
    requested_by: str
    assigned_to: Optional[str]
    coordination_time: Optional[float]


class ParentInterfaceHandler:
    """
    Backend handler for the ParentInterface component.
    
    Handles:
    - Parent-specific data and preferences
    - Schedule management and pickup assignments
    - Coordination request handling
    - Parent availability updates
    """
    
    def __init__(self, config_dir: str = "configs"):
        """Initialize the parent interface handler."""
        self.config_manager = FamilyConfigManager(config_dir)
        self.coordinator = None  # Will be initialized when family is loaded
    
    def get_parent_data(self, request: ParentInterfaceRequest) -> ParentInterfaceResponse:
        """Get comprehensive data for a specific parent."""
        try:
            # Load family configuration
            family = self.config_manager.load_family_config(request.family_id)
            if not family:
                return ParentInterfaceResponse(
                    success=False,
                    family_id=request.family_id,
                    parent_name=request.parent_name,
                    message="Family configuration not found",
                    errors=["Family ID not found"]
                )
            
            # Find the specified parent
            parent = None
            for p in family.parents:
                if p.name == request.parent_name:
                    parent = p
                    break
            
            if not parent:
                return ParentInterfaceResponse(
                    success=False,
                    family_id=request.family_id,
                    parent_name=request.parent_name,
                    message="Parent not found in family",
                    errors=["Parent name not found"]
                )
            
            # Initialize coordinator if not already done
            if self.coordinator is None or self.coordinator.family.family_id != request.family_id:
                self.coordinator = FamilyCoordinator(family)
            
            # Get data based on view type
            if request.view_type == "overview":
                data = self._get_parent_overview(family, parent)
            elif request.view_type == "schedule":
                data = self._get_parent_schedule(family, parent, request.date)
            elif request.view_type == "coordination":
                data = self._get_parent_coordination(family, parent)
            elif request.view_type == "preferences":
                data = self._get_parent_preferences(family, parent)
            else:
                return ParentInterfaceResponse(
                    success=False,
                    family_id=request.family_id,
                    parent_name=request.parent_name,
                    message="Invalid view type",
                    errors=["Unsupported view type"]
                )
            
            return ParentInterfaceResponse(
                success=True,
                family_id=family.family_id,
                parent_name=parent.name,
                data=data,
                message="Parent data retrieved successfully"
            )
            
        except Exception as e:
            return ParentInterfaceResponse(
                success=False,
                family_id=request.family_id,
                parent_name=request.parent_name,
                message=f"Error retrieving parent data: {str(e)}",
                errors=[str(e)]
            )
    
    def _get_parent_overview(self, family: Family, parent: Parent) -> Dict[str, Any]:
        """Get parent overview data."""
        # Get activities assigned to this parent
        assigned_activities = []
        for child in family.children:
            if child.preferred_pickup_parent == parent.name:
                for activity in child.activities:
                    assigned_activities.append({
                        "child": child.name,
                        "name": activity.name,
                        "day": activity.day,
                        "time": activity.time,
                        "location": activity.location
                    })
        
        # Get coordination statistics
        coordination_stats = self._get_parent_coordination_stats(family, parent)
        
        # Get parent status
        parent_status = self._get_parent_status(parent)
        
        return {
            "parent_status": asdict(parent_status),
            "assigned_activities_count": len(assigned_activities),
            "coordination_stats": coordination_stats,
            "quick_actions": self._get_quick_actions(parent)
        }
    
    def _get_parent_schedule(self, family: Family, parent: Parent, date: Optional[str]) -> Dict[str, Any]:
        """Get parent schedule data."""
        target_date = date or datetime.now().strftime("%Y-%m-%d")
        
        # Get today's activities
        today_activities = self._get_parent_activities_for_date(family, parent, target_date)
        
        # Get weekly overview
        weekly_overview = self._get_parent_weekly_overview(family, parent)
        
        # Get assigned pickups
        assigned_pickups = self._get_assigned_pickups(family, parent)
        
        # Get conflicts
        conflicts = self._detect_parent_conflicts(family, parent)
        
        return {
            "today_activities": today_activities,
            "weekly_overview": weekly_overview,
            "assigned_pickups": assigned_pickups,
            "conflicts": conflicts
        }
    
    def _get_parent_coordination(self, family: Family, parent: Parent) -> Dict[str, Any]:
        """Get parent coordination data."""
        # Get coordination requests
        coordination_requests = self._get_parent_coordination_requests(family, parent)
        
        # Get quick actions
        quick_actions = self._get_coordination_quick_actions(parent)
        
        return {
            "coordination_requests": coordination_requests,
            "quick_actions": quick_actions,
            "coordination_stats": self._get_parent_coordination_stats(family, parent)
        }
    
    def _get_parent_preferences(self, family: Family, parent: Parent) -> Dict[str, Any]:
        """Get parent preferences data."""
        # Get current preferences
        current_preferences = {
            "work_schedule": parent.work_schedule.value,
            "pickup_preference": parent.pickup_preference.value,
            "work_location": parent.work_location,
            "availability_score": parent.availability_score
        }
        
        # Get family preferences
        family_preferences = family.preferences
        
        # Get preference update options
        update_options = self._get_preference_update_options(parent)
        
        return {
            "current_preferences": current_preferences,
            "family_preferences": family_preferences,
            "update_options": update_options
        }
    
    def _get_parent_status(self, parent: Parent) -> ParentStatus:
        """Get current status of a parent."""
        # Mock status based on availability score and time
        current_hour = datetime.now().hour
        
        if current_hour >= 9 and current_hour <= 17:
            if parent.availability_score >= 7:
                status = "available"
                until = "5:00 PM"
            elif parent.availability_score >= 4:
                status = "limited_availability"
                until = "5:00 PM"
            else:
                status = "unavailable"
                until = "5:00 PM"
        else:
            if parent.availability_score >= 6:
                status = "available"
                until = "9:00 PM"
            else:
                status = "unavailable"
                until = "9:00 AM tomorrow"
        
        return ParentStatus(
            name=parent.name,
            work_schedule=parent.work_schedule.value,
            pickup_preference=parent.pickup_preference.value,
            work_location=parent.work_location,
            availability_score=parent.availability_score,
            current_status=status,
            until=until
        )
    
    def _get_parent_activities_for_date(self, family: Family, parent: Parent, date_str: str) -> List[Dict[str, Any]]:
        """Get activities for a specific date that are assigned to this parent."""
        try:
            target_date = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
            day_name = target_date.strftime("%A")
            
            activities = []
            for child in family.children:
                # Check if this parent is preferred for the child
                if child.preferred_pickup_parent == parent.name:
                    for activity in child.activities:
                        if activity.day.lower() == day_name.lower():
                            activities.append({
                                "child": child.name,
                                "name": activity.name,
                                "time": activity.time,
                                "location": activity.location,
                                "duration": activity.duration,
                                "assigned": True
                            })
            
            return activities
            
        except Exception:
            return []
    
    def _get_parent_weekly_overview(self, family: Family, parent: Parent) -> Dict[str, int]:
        """Get weekly activity overview for a specific parent."""
        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        weekly_overview = {}
        
        for day in days:
            count = 0
            for child in family.children:
                if child.preferred_pickup_parent == parent.name:
                    for activity in child.activities:
                        if activity.day.lower() == day.lower():
                            count += 1
            weekly_overview[day] = count
        
        return weekly_overview
    
    def _get_assigned_pickups(self, family: Family, parent: Parent) -> List[Dict[str, Any]]:
        """Get pickup assignments for a specific parent."""
        pickups = []
        
        for child in family.children:
            if child.preferred_pickup_parent == parent.name:
                for activity in child.activities:
                    pickups.append({
                        "child": child.name,
                        "activity": activity.name,
                        "day": activity.day,
                        "time": activity.time,
                        "location": activity.location,
                        "status": "assigned"
                    })
        
        return pickups
    
    def _detect_parent_conflicts(self, family: Family, parent: Parent) -> List[Dict[str, Any]]:
        """Detect conflicts for a specific parent."""
        conflicts = []
        
        # Check for overlapping pickup times
        pickup_times = []
        for child in family.children:
            if child.preferred_pickup_parent == parent.name:
                for activity in child.activities:
                    pickup_times.append({
                        "child": child.name,
                        "activity": activity.name,
                        "day": activity.day,
                        "time": activity.time
                    })
        
        # Simple conflict detection (in real app, would parse actual times)
        for i, pickup1 in enumerate(pickup_times):
            for pickup2 in pickup_times[i+1:]:
                if pickup1["day"] == pickup2["day"] and pickup1["time"] == pickup2["time"]:
                    conflicts.append({
                        "type": "overlapping_pickups",
                        "description": f"Overlapping pickups for {pickup1['child']} and {pickup2['child']}",
                        "day": pickup1["day"],
                        "time": pickup1["time"],
                        "severity": "high"
                    })
        
        # Check parent availability conflicts
        if parent.availability_score < 4:
            conflicts.append({
                "type": "low_availability",
                "description": f"{parent.name} has low availability score ({parent.availability_score}/10)",
                "severity": "medium"
            })
        
        return conflicts
    
    def _get_parent_coordination_requests(self, family: Family, parent: Parent) -> List[CoordinationRequestData]:
        """Get coordination requests for a specific parent."""
        # Mock coordination requests (in real app, would query coordination database)
        requests = []
        
        # Generate mock requests based on family activities
        for child in family.children:
            if child.preferred_pickup_parent == parent.name and child.activities:
                # Mock pickup request
                requests.append(CoordinationRequestData(
                    id=f"req_{len(requests) + 1}",
                    child=child.name,
                    activity=child.activities[0].name,
                    time=child.activities[0].time,
                    location=child.activities[0].location,
                    reason="Weather cancellation",
                    urgency="medium",
                    status="pending",
                    requested_by=parent.name,
                    assigned_to=None,
                    coordination_time=None
                ))
                
                # Mock resolved request
                if len(child.activities) > 1:
                    requests.append(CoordinationRequestData(
                        id=f"req_{len(requests) + 1}",
                        child=child.name,
                        activity=child.activities[1].name,
                        time=child.activities[1].time,
                        location=child.activities[1].location,
                        reason="Teacher unavailable",
                        urgency="high",
                        status="resolved",
                        requested_by=parent.name,
                        assigned_to=parent.name,
                        coordination_time=2.5
                    ))
        
        return requests
    
    def _get_parent_coordination_stats(self, family: Family, parent: Parent) -> Dict[str, Any]:
        """Get coordination statistics for a specific parent."""
        requests = self._get_parent_coordination_requests(family, parent)
        
        total_requests = len(requests)
        resolved_requests = len([r for r in requests if r.status == "resolved"])
        pending_requests = total_requests - resolved_requests
        
        # Calculate efficiency based on resolution time
        resolved_with_time = [r for r in requests if r.coordination_time is not None]
        avg_coordination_time = 0
        if resolved_with_time:
            avg_coordination_time = sum(r.coordination_time for r in resolved_with_time) / len(resolved_with_time)
        
        return {
            "total_requests": total_requests,
            "resolved_requests": resolved_requests,
            "pending_requests": pending_requests,
            "avg_coordination_time": round(avg_coordination_time, 1),
            "efficiency_score": min(100, max(0, (resolved_requests / total_requests * 100) if total_requests > 0 else 0))
        }
    
    def _get_quick_actions(self, parent: Parent) -> List[Dict[str, Any]]:
        """Get quick actions available for a parent."""
        actions = [
            {
                "id": "update_availability",
                "name": "Update Availability",
                "description": "Change your current availability status",
                "icon": "🔄",
                "action_type": "availability_update"
            },
            {
                "id": "request_pickup",
                "name": "Request Pickup",
                "description": "Ask other parent for pickup help",
                "icon": "📞",
                "action_type": "pickup_request"
            },
            {
                "id": "update_preferences",
                "name": "Update Preferences",
                "description": "Modify your pickup preferences",
                "icon": "⚙️",
                "action_type": "preferences_update"
            }
        ]
        
        # Add emergency actions if availability is low
        if parent.availability_score < 4:
            actions.append({
                "id": "emergency_alert",
                "name": "Emergency Alert",
                "description": "Notify system of emergency unavailability",
                "icon": "🚨",
                "action_type": "emergency_alert"
            })
        
        return actions
    
    def _get_coordination_quick_actions(self, parent: Parent) -> List[Dict[str, Any]]:
        """Get coordination-specific quick actions."""
        return [
            {
                "id": "accept_request",
                "name": "Accept Request",
                "description": "Accept a coordination request",
                "icon": "✅",
                "action_type": "accept_request"
            },
            {
                "id": "decline_request",
                "name": "Decline Request",
                "description": "Decline a coordination request",
                "icon": "❌",
                "action_type": "decline_request"
            },
            {
                "id": "request_info",
                "name": "Request More Info",
                "description": "Ask for additional information",
                "icon": "❓",
                "action_type": "request_info"
            }
        ]
    
    def _get_preference_update_options(self, parent: Parent) -> Dict[str, Any]:
        """Get options for updating parent preferences."""
        return {
            "work_schedules": [schedule.value for schedule in WorkSchedule],
            "pickup_preferences": [pref.value for pref in PickupPreference],
            "availability_levels": [
                {"value": "high", "label": "High (8-10)", "description": "Very flexible and available"},
                {"value": "medium", "label": "Medium (5-7)", "description": "Moderately available"},
                {"value": "low", "label": "Low (2-4)", "description": "Limited availability"},
                {"value": "emergency", "label": "Emergency Only (1)", "description": "Only for emergencies"}
            ]
        }
    
    def update_parent_availability(self, family_id: str, parent_name: str, availability_data: Dict[str, Any]) -> bool:
        """Update parent availability status."""
        try:
            family = self.config_manager.load_family_config(family_id)
            if not family:
                return False
            
            # Find and update parent
            for parent in family.parents:
                if parent.name == parent_name:
                    # Update availability score based on new status
                    new_status = availability_data.get("status", "available")
                    if new_status == "available":
                        parent.availability_score = min(10, parent.availability_score + 2)
                    elif new_status == "busy":
                        parent.availability_score = max(1, parent.availability_score - 1)
                    elif new_status == "unavailable":
                        parent.availability_score = max(1, parent.availability_score - 3)
                    
                    # Save updated configuration
                    return self.config_manager.save_family_config(family)
            
            return False
            
        except Exception:
            return False
    
    def update_parent_preferences(self, family_id: str, parent_name: str, preferences: Dict[str, Any]) -> bool:
        """Update parent preferences."""
        try:
            family = self.config_manager.load_family_config(family_id)
            if not family:
                return False
            
            # Find and update parent
            for parent in family.parents:
                if parent.name == parent_name:
                    # Update work schedule
                    if "work_schedule" in preferences:
                        parent.work_schedule = WorkSchedule(preferences["work_schedule"])
                    
                    # Update pickup preference
                    if "pickup_preference" in preferences:
                        parent.pickup_preference = PickupPreference(preferences["pickup_preference"])
                    
                    # Update work location
                    if "work_location" in preferences:
                        parent.work_location = preferences["work_location"]
                    
                    # Update availability score
                    if "availability_score" in preferences:
                        parent.availability_score = max(1, min(10, preferences["availability_score"]))
                    
                    # Save updated configuration
                    return self.config_manager.save_family_config(family)
            
            return False
            
        except Exception:
            return False
    
    def create_coordination_request(self, family_id: str, parent_name: str, request_data: Dict[str, Any]) -> bool:
        """Create a new coordination request."""
        try:
            # This would integrate with the coordination system
            # For now, we'll just return success
            return True
        except Exception:
            return False
    
    def respond_to_coordination_request(self, family_id: str, parent_name: str, request_id: str, response: str) -> bool:
        """Respond to a coordination request."""
        try:
            # This would integrate with the coordination system
            # For now, we'll just return success
            return True
        except Exception:
            return False


# Example usage and testing
if __name__ == "__main__":
    # Create handler instance
    handler = ParentInterfaceHandler()
    
    # Example parent interface request
    example_request = ParentInterfaceRequest(
        family_id="sarah_mike_family_12345",
        parent_name="Sarah",
        view_type="overview"
    )
    
    # Test the handler
    print("Testing ParentInterface Handler...")
    print("=" * 50)
    
    # Get parent data
    response = handler.get_parent_data(example_request)
    print(f"Parent data retrieval: {'✅ SUCCESS' if response.success else '❌ FAILED'}")
    
    if response.success:
        print(f"Family ID: {response.family_id}")
        print(f"Parent Name: {response.parent_name}")
        print(f"Message: {response.message}")
        
        if response.data:
            print(f"\nParent Data:")
            for key, value in response.data.items():
                print(f"  - {key}: {value}")
    else:
        print(f"Error: {response.message}")
        if response.errors:
            print("Errors:")
            for error in response.errors:
                print(f"  - {error}")
    
    print("\nParentInterface Handler test completed!")
