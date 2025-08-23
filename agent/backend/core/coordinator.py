"""
Family Coordinator

Main coordination engine that handles parent-to-parent coordination for family logistics.
"""

import uuid
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta

from ..models.family import Family, Parent, Child, Activity
from ..models.coordination import (
    CoordinationRequest, CoordinationResult, CoordinationSession,
    CoordinationType, CoordinationPriority, CoordinationStatus,
    PickupDetails
)
from ..models.scenarios import Scenario, ScenarioType, ScenarioComplexity


class FamilyCoordinator:
    """
    Main coordination engine for family logistics.
    
    Handles:
    - Parent-to-parent coordination requests
    - Pickup assignments and optimization
    - Emergency coordination
    - Scenario execution and testing
    """
    
    def __init__(self, family: Family):
        """Initialize coordinator with a family configuration."""
        self.family = family
        self.coordination_sessions: List[CoordinationSession] = []
        self.active_requests: Dict[str, CoordinationRequest] = {}
        
        # Validate family configuration
        self._validate_family()
    
    def _validate_family(self) -> None:
        """Validate that the family configuration is suitable for coordination."""
        if len(self.family.parents) != 2:
            raise ValueError("Family must have exactly 2 parents for coordination")
        
        if not self.family.children:
            raise ValueError("Family must have at least one child")
        
        # Check that at least one parent is available for pickup
        available_parents = [p for p in self.family.parents if p.availability_score > 2]
        if not available_parents:
            raise ValueError("At least one parent must be available for pickup")
    
    def create_pickup_request(
        self,
        child_name: str,
        activity_name: str,
        pickup_time: str,
        pickup_day: str,
        location: str,
        reason: str,
        urgency: CoordinationPriority = CoordinationPriority.MEDIUM
    ) -> CoordinationRequest:
        """
        Create a pickup coordination request between parents.
        
        Args:
            child_name: Name of the child needing pickup
            activity_name: Name of the activity
            pickup_time: Time pickup is needed
            pickup_day: Day pickup is needed
            location: Location for pickup
            reason: Reason for pickup request
            urgency: Priority level of the request
            
        Returns:
            CoordinationRequest object
        """
        # Find the child
        child = self.family.get_child_by_name(child_name)
        if not child:
            raise ValueError(f"Child '{child_name}' not found in family")
        
        # Find the activity
        activity = None
        for act in child.activities:
            if act.name.lower() == activity_name.lower():
                activity = act
                break
        
        if not activity:
            raise ValueError(f"Activity '{activity_name}' not found for child '{child_name}'")
        
        # Create pickup details
        pickup_details = PickupDetails(
            child_name=child_name,
            activity_name=activity_name,
            pickup_time=pickup_time,
            pickup_day=pickup_day,
            location=location,
            reason=reason,
            urgency=urgency
        )
        
        # Determine requesting and responding parents
        # For now, assume parent1 requests and parent2 responds
        # In a real system, this would be more sophisticated
        parent1, parent2 = self.family.parents[0], self.family.parents[1]
        
        # Create coordination request
        request = CoordinationRequest(
            request_id=str(uuid.uuid4()),
            request_type=CoordinationType.PICKUP_REQUEST,
            requesting_parent=parent1.name,
            responding_parent=parent2.name,
            priority=urgency,
            pickup_details=pickup_details
        )
        
        # Store the request
        self.active_requests[request.request_id] = request
        
        return request
    
    def process_coordination_request(
        self,
        request_id: str,
        assigned_parent: str,
        reasoning: str,
        messages: Optional[Dict[str, str]] = None
    ) -> CoordinationResult:
        """
        Process a coordination request and assign pickup responsibility.
        
        Args:
            request_id: ID of the coordination request
            assigned_parent: Name of the parent assigned to pickup
            reasoning: Explanation for the assignment
            messages: Optional messages between parents
            
        Returns:
            CoordinationResult object
        """
        if request_id not in self.active_requests:
            raise ValueError(f"Request '{request_id}' not found")
        
        request = self.active_requests[request_id]
        
        if not request.can_be_processed():
            raise ValueError(f"Request '{request_id}' cannot be processed (expired or already processed)")
        
        # Validate assigned parent
        assigned_parent_obj = self.family.get_parent_by_name(assigned_parent)
        if not assigned_parent_obj:
            raise ValueError(f"Parent '{assigned_parent}' not found in family")
        
        # Calculate coordination time (simplified)
        coordination_time = 45.0  # seconds - in real system this would be actual time
    
        # Create coordination result
        result = CoordinationResult(
            request_id=request_id,
            assigned_parent=assigned_parent,
            reasoning=reasoning,
            coordination_time=coordination_time,
            messages=messages or {}
        )
        
        # Update request status
        request.status = CoordinationStatus.RESOLVED
        
        # Create coordination session
        session = CoordinationSession(request=request, result=result)
        self.coordination_sessions.append(session)
        
        # Remove from active requests
        del self.active_requests[request_id]
        
        return result
    
    def get_optimal_pickup_assignment(
        self,
        child_name: str,
        activity_name: str,
        pickup_time: str,
        pickup_day: str
    ) -> Tuple[str, str]:
        """
        Determine the optimal parent for pickup based on availability and preferences.
        
        Args:
            child_name: Name of the child
            activity_name: Name of the activity
            pickup_time: Time pickup is needed
            pickup_day: Day pickup is needed
            
        Returns:
            Tuple of (assigned_parent_name, reasoning)
        """
        child = self.family.get_child_by_name(child_name)
        if not child:
            raise ValueError(f"Child '{child_name}' not found")
        
        # Check child's preferred parent
        if child.preferred_pickup_parent:
            preferred_parent = self.family.get_parent_by_name(child.preferred_pickup_parent)
            if preferred_parent and preferred_parent.is_available_for_pickup(pickup_time, pickup_day):
                return preferred_parent.name, "Child's preferred parent and available"
        
        # Find most available parent
        available_parents = []
        for parent in self.family.parents:
            if parent.is_available_for_pickup(pickup_time, pickup_day):
                available_parents.append(parent)
        
        if not available_parents:
            # No parents available - use emergency logic
            emergency_parent = self.family.get_most_available_parent()
            return emergency_parent.name, "Emergency assignment - no parents available"
        
        # Choose parent with highest availability score
        best_parent = max(available_parents, key=lambda p: p.availability_score)
        
        reasoning = f"Highest availability score ({best_parent.availability_score}/10) and available for pickup"
        return best_parent.name, reasoning
    
    def get_coordination_history(self) -> List[Dict[str, any]]:
        """Get history of all coordination sessions."""
        return [session.get_session_summary() for session in self.coordination_sessions]
    
    def get_active_requests(self) -> List[Dict[str, any]]:
        """Get all active coordination requests."""
        return [
            {
                "request_id": req.request_id,
                "type": req.request_type.value,
                "priority": req.priority.value,
                "status": req.status.value,
                "created_at": req.created_at.isoformat(),
                "time_remaining": req.get_time_remaining(),
                "pickup_details": {
                    "child": req.pickup_details.child_name,
                    "activity": req.pickup_details.activity_name,
                    "location": req.pickup_details.location,
                    "reason": req.pickup_details.reason
                } if req.pickup_details else None
            }
            for req in self.active_requests.values()
        ]
    
    def get_family_status(self) -> Dict[str, any]:
        """Get current status of the family for coordination."""
        return {
            "family_name": self.family.family_name,
            "total_children": len(self.family.children),
            "total_activities": len(self.family.get_all_activities()),
            "parent_availability": {
                parent.name: {
                    "availability_score": parent.availability_score,
                    "work_schedule": parent.work_schedule.value,
                    "pickup_preference": parent.pickup_preference.value
                }
                for parent in self.family.parents
            },
            "active_requests": len(self.active_requests),
            "completed_sessions": len(self.coordination_sessions)
        }
    
    def cleanup_expired_requests(self) -> int:
        """Clean up expired coordination requests and return count of cleaned requests."""
        expired_requests = []
        
        for request_id, request in self.active_requests.items():
            if request.is_expired():
                expired_requests.append(request_id)
                request.status = CoordinationStatus.EXPIRED
        
        # Remove expired requests
        for request_id in expired_requests:
            del self.active_requests[request_id]
        
        return len(expired_requests)
