"""
Coordination Engine Service

Integrated family coordination engine combining the agent system logic
with the main Calypso backend functionality.
"""

import uuid
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime, timedelta
import asyncio
import logging

from models.family import Family, Parent, Child, Activity
from models.coordination import (
    CoordinationRequest, CoordinationResult, CoordinationSession,
    CoordinationType, CoordinationPriority, CoordinationStatus,
    PickupDetails
)
from config_integrated import config

logger = logging.getLogger(__name__)


class CoordinationEngine:
    """
    Core coordination engine for family logistics and scheduling.
    
    Integrates the sophisticated coordination logic from the agent system
    with the calendar and AI capabilities of the main Calypso system.
    """
    
    def __init__(self):
        self.active_coordinators: Dict[str, 'FamilyCoordinator'] = {}
        self.coordination_history: List[CoordinationSession] = []
        self.performance_metrics: Dict[str, Any] = {
            "total_requests": 0,
            "successful_coordinations": 0,
            "average_response_time": 0.0,
            "efficiency_scores": []
        }
    
    async def get_family_coordinator(self, family: Family) -> 'FamilyCoordinator':
        """Get or create a family coordinator for the given family."""
        if family.family_id not in self.active_coordinators:
            coordinator = FamilyCoordinator(family, self)
            self.active_coordinators[family.family_id] = coordinator
            logger.info(f"Created new coordinator for family {family.family_id}")
        
        return self.active_coordinators[family.family_id]
    
    async def process_coordination_request(
        self,
        family: Family,
        coordination_request: CoordinationRequest
    ) -> CoordinationResult:
        """Process a coordination request through the family coordinator."""
        coordinator = await self.get_family_coordinator(family)
        
        try:
            result = await coordinator.process_coordination_request(coordination_request)
            self._update_performance_metrics(result)
            return result
            
        except Exception as e:
            logger.error(f"Coordination processing failed: {str(e)}")
            # Create failure result
            failure_result = CoordinationResult(
                request_id=coordination_request.request_id,
                family_id=family.family_id,
                assigned_parent="",
                reasoning=f"Coordination failed: {str(e)}",
                coordination_time=0.0,
                success=False
            )
            return failure_result
    
    async def get_optimal_pickup_assignment(
        self,
        family: Family,
        child_name: str,
        activity_name: str,
        pickup_time: str,
        pickup_day: str,
        context: Dict[str, Any] = None
    ) -> Tuple[str, str, float]:
        """
        Get optimal parent assignment for pickup with confidence score.
        
        Returns:
            Tuple of (assigned_parent_name, reasoning, confidence_score)
        """
        coordinator = await self.get_family_coordinator(family)
        return await coordinator.get_optimal_pickup_assignment(
            child_name, activity_name, pickup_time, pickup_day, context or {}
        )
    
    async def create_coordination_request(
        self,
        family: Family,
        request_data: Dict[str, Any]
    ) -> CoordinationRequest:
        """Create a new coordination request."""
        coordinator = await self.get_family_coordinator(family)
        return await coordinator.create_pickup_request(**request_data)
    
    def _update_performance_metrics(self, result: CoordinationResult) -> None:
        """Update system performance metrics."""
        self.performance_metrics["total_requests"] += 1
        if result.success:
            self.performance_metrics["successful_coordinations"] += 1
        
        # Update efficiency scores
        efficiency_score = result.get_efficiency_score()
        self.performance_metrics["efficiency_scores"].append(efficiency_score)
        
        # Keep only last 100 scores for rolling average
        if len(self.performance_metrics["efficiency_scores"]) > 100:
            self.performance_metrics["efficiency_scores"] = self.performance_metrics["efficiency_scores"][-100:]
    
    async def get_system_status(self) -> Dict[str, Any]:
        """Get overall coordination system status."""
        active_families = len(self.active_coordinators)
        total_sessions = len(self.coordination_history)
        
        # Calculate average efficiency
        efficiency_scores = self.performance_metrics["efficiency_scores"]
        avg_efficiency = sum(efficiency_scores) / len(efficiency_scores) if efficiency_scores else 0.0
        
        return {
            "active_families": active_families,
            "total_coordination_sessions": total_sessions,
            "total_requests": self.performance_metrics["total_requests"],
            "successful_coordinations": self.performance_metrics["successful_coordinations"],
            "success_rate": (
                self.performance_metrics["successful_coordinations"] / 
                max(1, self.performance_metrics["total_requests"])
            ),
            "average_efficiency_score": avg_efficiency,
            "system_health": "healthy" if avg_efficiency > 7.0 else "degraded"
        }


class FamilyCoordinator:
    """
    Family-specific coordinator that handles coordination requests
    for a single family. Enhanced with AI integration and learning.
    """
    
    def __init__(self, family: Family, engine: CoordinationEngine):
        self.family = family
        self.engine = engine
        self.coordination_sessions: List[CoordinationSession] = []
        self.active_requests: Dict[str, CoordinationRequest] = {}
        self.family_patterns: Dict[str, Any] = {}
        
        # Validate family configuration
        self._validate_family()
        
        logger.info(f"Initialized coordinator for family {family.family_name}")
    
    def _validate_family(self) -> None:
        """Validate that the family configuration is suitable for coordination."""
        if len(self.family.parents) < 1:
            raise ValueError("Family must have at least 1 parent for coordination")
        
        if not self.family.children:
            raise ValueError("Family must have at least one child")
        
        # Check that at least one parent is available for pickup
        available_parents = [p for p in self.family.parents if p.availability_score > 2]
        if not available_parents:
            logger.warning(f"Family {self.family.family_id} has no highly available parents")
    
    async def create_pickup_request(
        self,
        child_name: str,
        activity_name: str,
        pickup_time: str,
        pickup_day: str,
        location: str,
        reason: str,
        urgency: CoordinationPriority = CoordinationPriority.MEDIUM,
        **kwargs
    ) -> CoordinationRequest:
        """Create a pickup coordination request."""
        
        # Find the child and activity
        child = self.family.get_child_by_name(child_name)
        if not child:
            raise ValueError(f"Child '{child_name}' not found in family")
        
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
            urgency=urgency,
            **kwargs
        )
        
        # Determine requesting and responding parents
        if len(self.family.parents) == 2:
            requesting_parent = self.family.parents[0].name
            responding_parent = self.family.parents[1].name
        else:
            requesting_parent = self.family.parents[0].name
            responding_parent = None
        
        # Create coordination request
        request = CoordinationRequest(
            family_id=self.family.family_id,
            request_type=CoordinationType.PICKUP_REQUEST,
            requesting_parent=requesting_parent,
            responding_parent=responding_parent,
            priority=urgency,
            pickup_details=pickup_details
        )
        
        # Store the request
        self.active_requests[request.request_id] = request
        
        # Add initial AI suggestions
        await self._add_ai_suggestions(request)
        
        logger.info(f"Created pickup request {request.request_id} for {child_name} - {activity_name}")
        return request
    
    async def process_coordination_request(
        self,
        coordination_request: CoordinationRequest
    ) -> CoordinationResult:
        """Process a coordination request and assign pickup responsibility."""
        
        if coordination_request.request_id not in self.active_requests:
            # Add to active requests if not present
            self.active_requests[coordination_request.request_id] = coordination_request
        
        request = self.active_requests[coordination_request.request_id]
        
        if not request.can_be_processed():
            raise ValueError(f"Request '{request.request_id}' cannot be processed (expired or already processed)")
        
        # Start coordination session
        session = CoordinationSession(
            family_id=self.family.family_id,
            request=request
        )
        session.add_participant(request.requesting_parent)
        if request.responding_parent:
            session.add_participant(request.responding_parent)
        
        try:
            # Get optimal assignment
            assigned_parent, reasoning, confidence_score = await self.get_optimal_pickup_assignment(
                request.pickup_details.child_name,
                request.pickup_details.activity_name,
                request.pickup_details.pickup_time,
                request.pickup_details.pickup_day,
                {"urgency": request.priority.value}
            )
            
            # Calculate coordination time (simulate processing time)
            coordination_start = datetime.now()
            await asyncio.sleep(0.1)  # Simulate processing delay
            coordination_end = datetime.now()
            coordination_time = (coordination_end - coordination_start).total_seconds()
            
            # Create coordination result
            result = CoordinationResult(
                request_id=request.request_id,
                family_id=self.family.family_id,
                assigned_parent=assigned_parent,
                reasoning=reasoning,
                coordination_time=coordination_time,
                resolution_method="ai_assisted",
                success=True
            )
            
            # Add confidence score to result
            result.efficiency_score = min(10.0, confidence_score * 10)
            
            # Update request status
            request.update_status(CoordinationStatus.RESOLVED, f"Assigned to {assigned_parent}")
            
            # Complete session
            session.complete_session(result)
            session.calculate_metrics()
            
            # Store session
            self.coordination_sessions.append(session)
            self.engine.coordination_history.append(session)
            
            # Remove from active requests
            del self.active_requests[request.request_id]
            
            # Update family activity timestamp
            self.family.update_last_activity()
            
            logger.info(f"Successfully coordinated request {request.request_id}: {assigned_parent}")
            return result
            
        except Exception as e:
            # Handle coordination failure
            request.update_status(CoordinationStatus.FAILED, str(e))
            
            failure_result = CoordinationResult(
                request_id=request.request_id,
                family_id=self.family.family_id,
                assigned_parent="",
                reasoning=f"Coordination failed: {str(e)}",
                coordination_time=0.0,
                success=False
            )
            
            session.result = failure_result
            self.coordination_sessions.append(session)
            
            logger.error(f"Coordination failed for request {request.request_id}: {str(e)}")
            raise
    
    async def get_optimal_pickup_assignment(
        self,
        child_name: str,
        activity_name: str,
        pickup_time: str,
        pickup_day: str,
        context: Dict[str, Any] = None
    ) -> Tuple[str, str, float]:
        """
        Determine the optimal parent for pickup using enhanced logic.
        
        Returns:
            Tuple of (assigned_parent_name, reasoning, confidence_score)
        """
        child = self.family.get_child_by_name(child_name)
        if not child:
            raise ValueError(f"Child '{child_name}' not found")
        
        context = context or {}
        urgency = context.get("urgency", "medium")
        
        # Check child's preferred parent first
        if child.preferred_pickup_parent:
            preferred_parent = self.family.get_parent_by_name(child.preferred_pickup_parent)
            if preferred_parent and preferred_parent.is_available_for_pickup(pickup_time, pickup_day):
                confidence = 0.9 if urgency != "emergency" else 0.7
                return (
                    preferred_parent.name,
                    f"Child's preferred parent and available for pickup",
                    confidence
                )
        
        # Evaluate all parents and score them
        parent_scores = []
        for parent in self.family.parents:
            score = await self._calculate_parent_score(
                parent, child_name, activity_name, pickup_time, pickup_day, context
            )
            parent_scores.append((parent, score))
        
        # Sort by score (highest first)
        parent_scores.sort(key=lambda x: x[1], reverse=True)
        
        if not parent_scores:
            # Emergency fallback - use most available parent
            best_parent = self.family.get_most_available_parent()
            return (
                best_parent.name,
                "Emergency assignment - selected most available parent",
                0.3
            )
        
        best_parent, best_score = parent_scores[0]
        
        # Generate reasoning based on score factors
        reasoning = self._generate_assignment_reasoning(
            best_parent, best_score, pickup_time, pickup_day, urgency
        )
        
        # Calculate confidence based on score and parent availability
        confidence = min(1.0, best_score / 10.0)
        
        # Adjust confidence based on urgency
        if urgency == "emergency":
            confidence = max(0.8, confidence)  # High confidence for emergencies
        elif urgency == "high":
            confidence = max(0.7, confidence)
        
        logger.debug(f"Optimal assignment: {best_parent.name} (score: {best_score}, confidence: {confidence})")
        return (best_parent.name, reasoning, confidence)
    
    async def _calculate_parent_score(
        self,
        parent: Parent,
        child_name: str,
        activity_name: str,
        pickup_time: str,
        pickup_day: str,
        context: Dict[str, Any]
    ) -> float:
        """Calculate a comprehensive score for parent assignment."""
        score = 0.0
        
        # Base availability score (0-10)
        score += parent.availability_score
        
        # Check if available for this specific pickup
        if parent.is_available_for_pickup(pickup_time, pickup_day):
            score += 3.0
        else:
            score -= 5.0  # Heavy penalty for unavailability
        
        # Preference alignment
        child = self.family.get_child_by_name(child_name)
        if child and child.preferred_pickup_parent == parent.name:
            score += 2.0
        
        # Work schedule consideration
        if parent.work_schedule.value in ["flexible", "work_from_home"]:
            score += 1.5
        elif parent.work_schedule.value == "shift_work":
            score -= 0.5
        
        # Recent coordination history (balance workload)
        recent_assignments = self._get_recent_assignments(parent.name, days=7)
        if recent_assignments > 3:  # More than 3 assignments in past week
            score -= 1.0
        elif recent_assignments == 0:  # No recent assignments
            score += 0.5
        
        # Distance/location optimization (simplified)
        # TODO: Integrate with Google Maps API for real distances
        if parent.work_location and "home" in parent.work_location.lower():
            score += 0.5  # Home-based parents have easier pickup access
        
        # Urgency considerations
        urgency = context.get("urgency", "medium")
        if urgency == "emergency":
            # For emergencies, heavily weight availability
            if parent.is_available_for_pickup(pickup_time, pickup_day):
                score += 2.0
        
        # Family preference alignment
        family_prefs = self.family.preferences
        if family_prefs.get("prefer_child_preferences", True) and child.preferred_pickup_parent == parent.name:
            score += 1.0
        
        return max(0.0, score)
    
    def _get_recent_assignments(self, parent_name: str, days: int = 7) -> int:
        """Get number of recent pickup assignments for a parent."""
        cutoff_date = datetime.now() - timedelta(days=days)
        count = 0
        
        for session in self.coordination_sessions:
            if (session.result and 
                session.result.assigned_parent == parent_name and
                session.started_at > cutoff_date):
                count += 1
        
        return count
    
    def _generate_assignment_reasoning(
        self,
        parent: Parent,
        score: float,
        pickup_time: str,
        pickup_day: str,
        urgency: str
    ) -> str:
        """Generate human-readable reasoning for assignment."""
        reasons = []
        
        if parent.availability_score >= 8:
            reasons.append("high availability score")
        elif parent.availability_score >= 6:
            reasons.append("good availability")
        
        if parent.is_available_for_pickup(pickup_time, pickup_day):
            reasons.append("available at pickup time")
        
        if parent.work_schedule.value in ["flexible", "work_from_home"]:
            reasons.append("flexible work schedule")
        
        if urgency == "emergency":
            reasons.append("emergency prioritization")
        
        if score >= 8.0:
            reasons.append("optimal coordination match")
        
        if reasons:
            return f"Selected based on: {', '.join(reasons)}"
        else:
            return "Best available option based on current constraints"
    
    async def _add_ai_suggestions(self, request: CoordinationRequest) -> None:
        """Add AI-generated suggestions to a coordination request."""
        try:
            # Generate suggestions based on family patterns and history
            suggestions = []
            
            # Pattern-based suggestion
            if self.family_patterns:
                suggestions.append({
                    "type": "pattern",
                    "suggestion": "Based on family patterns, consider asking the parent who handled similar requests recently",
                    "confidence": 0.7
                })
            
            # Timing-based suggestion
            if request.pickup_details and request.priority == CoordinationPriority.HIGH:
                suggestions.append({
                    "type": "urgency",
                    "suggestion": "High priority request - consider automated assignment to most available parent",
                    "confidence": 0.8
                })
            
            for suggestion in suggestions:
                request.add_ai_suggestion(suggestion)
                
        except Exception as e:
            logger.warning(f"Failed to generate AI suggestions: {str(e)}")
    
    def get_coordination_history(self) -> List[Dict[str, Any]]:
        """Get coordination history for this family."""
        return [session.get_session_summary() for session in self.coordination_sessions]
    
    def get_family_status(self) -> Dict[str, Any]:
        """Get current status of the family coordination."""
        return {
            "family_id": self.family.family_id,
            "family_name": self.family.family_name,
            "total_children": len(self.family.children),
            "total_activities": sum(len(child.activities) for child in self.family.children),
            "parent_availability": {
                parent.name: {
                    "availability_score": parent.availability_score,
                    "work_schedule": parent.work_schedule.value,
                    "pickup_preference": parent.pickup_preference.value
                }
                for parent in self.family.parents
            },
            "active_requests": len(self.active_requests),
            "completed_sessions": len(self.coordination_sessions),
            "recent_assignments": self._get_parent_assignment_distribution(),
            "coordination_success_rate": self._calculate_success_rate()
        }
    
    def _get_parent_assignment_distribution(self) -> Dict[str, int]:
        """Get distribution of recent assignments among parents."""
        distribution = {}
        for parent in self.family.parents:
            distribution[parent.name] = self._get_recent_assignments(parent.name)
        return distribution
    
    def _calculate_success_rate(self) -> float:
        """Calculate coordination success rate for this family."""
        if not self.coordination_sessions:
            return 0.0
        
        successful = sum(1 for session in self.coordination_sessions if session.result and session.result.success)
        return successful / len(self.coordination_sessions)
    
    async def cleanup_expired_requests(self) -> int:
        """Clean up expired coordination requests."""
        expired_requests = []
        
        for request_id, request in self.active_requests.items():
            if request.is_expired():
                expired_requests.append(request_id)
                request.update_status(CoordinationStatus.EXPIRED, "Request timed out")
        
        # Remove expired requests
        for request_id in expired_requests:
            del self.active_requests[request_id]
        
        if expired_requests:
            logger.info(f"Cleaned up {len(expired_requests)} expired requests for family {self.family.family_id}")
        
        return len(expired_requests)