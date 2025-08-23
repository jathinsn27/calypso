"""Main FamilyFlow Coordinator - Central orchestration logic"""

import asyncio
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from crews import FamilyFlowCrew
from communication import CommunicationProtocol, MessageType, MessagePriority
from database import ConvexDatabase
from models import (
    ScheduleChange, CoordinationRequest, CoordinationResponse,
    PickupArrangement, Location, ActivityStatus
)
from config import Config

class FamilyFlowCoordinator:
    """Main coordinator for FamilyFlow emergency pickup system"""
    
    def __init__(self, family_config: Dict[str, Any]):
        """
        Initialize the FamilyFlow Coordinator
        
        Args:
            family_config: Configuration containing family member information
        """
        self.family_config = family_config
        self.db = ConvexDatabase()
        self.communication = CommunicationProtocol(self.db)
        self.crew = FamilyFlowCrew(family_config)
        self.active_coordinations = {}
        
        # Validate configuration
        if not Config.validate_config():
            print("Warning: Some configuration values are missing")
    
    async def handle_schedule_change(self, change: ScheduleChange) -> CoordinationResponse:
        """
        Main entry point for handling schedule changes
        
        Args:
            change: Schedule change event to handle
        
        Returns:
            Coordination response with arrangement details
        """
        print(f"[Coordinator] Handling schedule change: {change.change_type}")
        
        # Record the change in database
        change_id = self.db.report_schedule_change(change)
        
        # Determine urgency based on time until pickup needed
        urgency = self._determine_urgency(change)
        
        # Create coordination request
        request = CoordinationRequest(
            request_id=change_id,
            schedule_change=change,
            affected_members=self._identify_affected_members(change),
            urgency=urgency,
            deadline=self._calculate_deadline(change)
        )
        
        # Store in database
        request_id = self.db.create_coordination_request(request)
        
        # Track active coordination
        self.active_coordinations[request_id] = {
            'status': 'processing',
            'start_time': datetime.now(),
            'change': change
        }
        
        # Process based on urgency
        if urgency == 'high':
            response = await self._handle_emergency_coordination(request)
        else:
            response = await self._handle_routine_coordination(request)
        
        # Update coordination status
        self.active_coordinations[request_id]['status'] = 'completed'
        self.active_coordinations[request_id]['response'] = response
        
        return response
    
    async def _handle_emergency_coordination(self, 
                                            request: CoordinationRequest) -> CoordinationResponse:
        """Handle high-urgency coordination requests"""
        print("[Coordinator] Emergency coordination activated")
        
        # Get child and activity details
        activity_id = request.schedule_change.activity_id
        child_name = self._get_child_name_from_activity(activity_id)
        
        # Use CrewAI for emergency handling
        crew_result = self.crew.handle_emergency_pickup(
            child_name=child_name,
            activity_name="Activity",  # Would get from database
            cancellation_reason=request.schedule_change.reason or "Unexpected cancellation"
        )
        
        # Parse crew result into coordination response
        if crew_result['success']:
            arrangement = self._parse_crew_arrangement(crew_result['arrangement'])
            
            # Send urgent notifications
            await self._send_emergency_notifications(arrangement)
            
            return CoordinationResponse(
                request_id=request.request_id,
                proposed_arrangement=arrangement,
                confidence_score=0.9,
                reasoning="Emergency coordination completed successfully",
                requires_confirmation=False
            )
        else:
            return await self._handle_coordination_failure(request)
    
    async def _handle_routine_coordination(self,
                                          request: CoordinationRequest) -> CoordinationResponse:
        """Handle normal priority coordination requests"""
        print("[Coordinator] Routine coordination processing")
        
        # Query parent availability
        parent_availability = await self._check_all_parent_availability(
            request.schedule_change
        )
        
        # Score and rank options
        ranked_options = self._rank_pickup_options(parent_availability)
        
        if not ranked_options:
            return await self._handle_coordination_failure(request)
        
        # Create primary arrangement
        best_option = ranked_options[0]
        arrangement = PickupArrangement(
            activity_id=request.schedule_change.activity_id,
            child_id=self._get_child_id_from_activity(request.schedule_change.activity_id),
            assigned_to=best_option['parent_id'],
            pickup_time=self._calculate_pickup_time(request.schedule_change),
            pickup_location=self._get_pickup_location(request.schedule_change),
            estimated_travel_time=best_option.get('travel_time', 20),
            confirmed=False,
            backup_options=[opt['parent_id'] for opt in ranked_options[1:3]]
        )
        
        # Request confirmation from assigned parent
        confirmation = await self.communication.request_confirmation(
            'coordinator',
            arrangement.assigned_to,
            {
                'arrangement': arrangement.dict(),
                'child_name': self._get_child_name_from_activity(arrangement.activity_id)
            }
        )
        
        if confirmation and confirmation['content'].get('confirmed'):
            arrangement.confirmed = True
            
            # Store arrangement
            self.db.create_pickup_arrangement(arrangement)
            
            # Send notifications
            await self._send_routine_notifications(arrangement)
            
            return CoordinationResponse(
                request_id=request.request_id,
                proposed_arrangement=arrangement,
                confidence_score=0.85,
                reasoning=f"Pickup arranged with {arrangement.assigned_to}",
                requires_confirmation=False
            )
        else:
            # Try backup options
            return await self._try_backup_options(request, ranked_options[1:])
    
    async def _check_all_parent_availability(self,
                                            change: ScheduleChange) -> Dict[str, Dict]:
        """Check availability of all parents"""
        parent_ids = [
            f"parent_{name.lower()}" 
            for name in self.family_config.get('parents', [])
        ]
        
        pickup_time = self._calculate_pickup_time(change)
        
        return await self.communication.query_availability(
            'coordinator',
            parent_ids,
            {
                'pickup_time': pickup_time.isoformat(),
                'duration_minutes': 30,
                'location': self._get_pickup_location(change).dict()
            }
        )
    
    def _rank_pickup_options(self, availability: Dict[str, Dict]) -> List[Dict]:
        """Rank available parents by suitability"""
        options = []
        
        for parent_id, avail_data in availability.items():
            if avail_data.get('available') or avail_data.get('status') == 'maybe':
                score = 100
                
                # Adjust score based on factors
                if avail_data.get('travel_time'):
                    score -= avail_data['travel_time'] * 0.5
                
                if avail_data.get('conflicts'):
                    score -= len(avail_data['conflicts']) * 10
                
                if avail_data.get('status') == 'maybe':
                    score -= 30
                
                options.append({
                    'parent_id': parent_id,
                    'score': score,
                    'travel_time': avail_data.get('travel_time', 20),
                    'availability_data': avail_data
                })
        
        # Sort by score (highest first)
        options.sort(key=lambda x: x['score'], reverse=True)
        
        return options
    
    async def _try_backup_options(self, request: CoordinationRequest,
                                 backup_options: List[Dict]) -> CoordinationResponse:
        """Try backup options if primary fails"""
        for option in backup_options:
            arrangement = PickupArrangement(
                activity_id=request.schedule_change.activity_id,
                child_id=self._get_child_id_from_activity(request.schedule_change.activity_id),
                assigned_to=option['parent_id'],
                pickup_time=self._calculate_pickup_time(request.schedule_change),
                pickup_location=self._get_pickup_location(request.schedule_change),
                estimated_travel_time=option.get('travel_time', 25),
                confirmed=False
            )
            
            confirmation = await self.communication.request_confirmation(
                'coordinator',
                arrangement.assigned_to,
                {'arrangement': arrangement.dict()}
            )
            
            if confirmation and confirmation['content'].get('confirmed'):
                arrangement.confirmed = True
                self.db.create_pickup_arrangement(arrangement)
                
                return CoordinationResponse(
                    request_id=request.request_id,
                    proposed_arrangement=arrangement,
                    confidence_score=0.7,
                    reasoning=f"Backup option: {arrangement.assigned_to} confirmed",
                    requires_confirmation=False
                )
        
        return await self._handle_coordination_failure(request)
    
    async def _handle_coordination_failure(self,
                                          request: CoordinationRequest) -> CoordinationResponse:
        """Handle cases where coordination cannot be completed"""
        print("[Coordinator] Unable to arrange pickup through normal channels")
        
        # Activate emergency protocols
        emergency_result = await self.communication.handle_emergency(
            'coordinator',
            {
                'request': request.dict(),
                'parent_ids': [f"parent_{name.lower()}" 
                              for name in self.family_config.get('parents', [])]
            }
        )
        
        if emergency_result['handled']:
            # Create emergency arrangement
            arrangement = PickupArrangement(
                activity_id=request.schedule_change.activity_id,
                child_id=self._get_child_id_from_activity(request.schedule_change.activity_id),
                assigned_to=emergency_result['assigned_to'],
                pickup_time=self._calculate_pickup_time(request.schedule_change),
                pickup_location=self._get_pickup_location(request.schedule_change),
                estimated_travel_time=30,
                confirmed=True,
                notes="Emergency arrangement"
            )
            
            return CoordinationResponse(
                request_id=request.request_id,
                proposed_arrangement=arrangement,
                confidence_score=0.6,
                reasoning="Emergency protocol activated",
                requires_confirmation=False
            )
        
        # Last resort - no arrangement possible
        return CoordinationResponse(
            request_id=request.request_id,
            proposed_arrangement=None,
            alternatives=[],
            confidence_score=0.0,
            reasoning="Unable to arrange pickup - manual intervention required",
            requires_confirmation=True
        )
    
    async def _send_emergency_notifications(self, arrangement: PickupArrangement):
        """Send emergency notifications to all family members"""
        message = f"URGENT: Pickup arranged for {arrangement.pickup_time}"
        
        await self.communication.broadcast_message(
            'coordinator',
            [arrangement.assigned_to, arrangement.child_id],
            MessageType.NOTIFICATION,
            {
                'title': 'Emergency Pickup Arranged',
                'message': message,
                'arrangement': arrangement.dict()
            },
            MessagePriority.URGENT
        )
    
    async def _send_routine_notifications(self, arrangement: PickupArrangement):
        """Send routine notifications about pickup arrangement"""
        await self.communication.send_message(
            'coordinator',
            arrangement.assigned_to,
            MessageType.NOTIFICATION,
            {
                'title': 'Pickup Confirmed',
                'arrangement': arrangement.dict()
            },
            MessagePriority.NORMAL
        )
    
    def _determine_urgency(self, change: ScheduleChange) -> str:
        """Determine urgency level of a schedule change"""
        if change.change_type == 'cancellation':
            # Check time until pickup needed
            if change.original_time:
                time_until = change.original_time - datetime.now()
                if time_until < timedelta(minutes=30):
                    return 'high'
                elif time_until < timedelta(hours=2):
                    return 'medium'
        return 'low'
    
    def _calculate_deadline(self, change: ScheduleChange) -> datetime:
        """Calculate deadline for coordination"""
        if change.original_time:
            return change.original_time - timedelta(minutes=15)
        return datetime.now() + timedelta(minutes=Config.MAX_RESPONSE_TIME_MINUTES)
    
    def _identify_affected_members(self, change: ScheduleChange) -> List[str]:
        """Identify family members affected by change"""
        affected = []
        
        # Add child
        child_id = self._get_child_id_from_activity(change.activity_id)
        if child_id:
            affected.append(child_id)
        
        # Add parents
        for parent in self.family_config.get('parents', []):
            affected.append(f"parent_{parent.lower()}")
        
        return affected
    
    def _calculate_pickup_time(self, change: ScheduleChange) -> datetime:
        """Calculate when pickup is needed"""
        if change.new_time:
            return change.new_time
        elif change.original_time:
            return change.original_time
        return datetime.now() + timedelta(minutes=30)
    
    def _get_pickup_location(self, change: ScheduleChange) -> Location:
        """Get pickup location from change"""
        if change.new_location:
            return change.new_location
        elif change.original_location:
            return change.original_location
        return Location(name="School", address="Default pickup location")
    
    def _parse_crew_arrangement(self, crew_result: Any) -> PickupArrangement:
        """Parse CrewAI result into PickupArrangement"""
        # This would parse the actual crew output
        # For now, creating a sample arrangement
        return PickupArrangement(
            activity_id="activity_1",
            child_id="child_1",
            assigned_to="parent_1",
            pickup_time=datetime.now() + timedelta(minutes=30),
            pickup_location=Location(name="School"),
            estimated_travel_time=20,
            confirmed=True
        )
    
    def _get_child_name_from_activity(self, activity_id: str) -> str:
        """Get child name from activity ID"""
        # Would query database in production
        return self.family_config.get('children', ['Child'])[0]
    
    def _get_child_id_from_activity(self, activity_id: str) -> str:
        """Get child ID from activity ID"""
        # Would query database in production
        return f"child_{self._get_child_name_from_activity(activity_id).lower()}"
    
    def get_active_coordinations(self) -> Dict[str, Dict]:
        """Get all active coordinations"""
        return self.active_coordinations
    
    def get_coordination_status(self, request_id: str) -> Optional[Dict]:
        """Get status of a specific coordination"""
        return self.active_coordinations.get(request_id)