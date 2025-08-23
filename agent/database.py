"""Database interface for Convex backend"""

import os
import json
from typing import Optional, List, Dict, Any
from datetime import datetime
import requests
from convex import ConvexClient
from models import (
    FamilyMember, Activity, Schedule, ScheduleChange,
    PickupArrangement, CoordinationRequest, AgentMessage
)

class ConvexDatabase:
    """Interface for Convex database operations"""
    
    def __init__(self, convex_url: Optional[str] = None):
        """Initialize Convex client"""
        self.convex_url = convex_url or os.getenv('CONVEX_URL')
        if not self.convex_url:
            raise ValueError("CONVEX_URL not configured")
        
        self.client = ConvexClient(self.convex_url)
    
    # Family Member Operations
    def create_family_member(self, member: FamilyMember) -> str:
        """Create a new family member"""
        data = {
            "name": member.name,
            "role": member.role.value,
            "phone": member.phone,
            "email": member.email,
            "defaultLocation": member.default_location.dict() if member.default_location else None,
            "preferences": member.preferences
        }
        result = self.client.mutation("familyMembers:create", data)
        return result["_id"]
    
    def get_family_member(self, member_id: str) -> Optional[FamilyMember]:
        """Get family member by ID"""
        result = self.client.query("familyMembers:get", {"id": member_id})
        if result:
            return FamilyMember(**result)
        return None
    
    def get_family_members_by_role(self, role: str) -> List[FamilyMember]:
        """Get all family members with a specific role"""
        results = self.client.query("familyMembers:getByRole", {"role": role})
        return [FamilyMember(**r) for r in results]
    
    # Activity Operations
    def create_activity(self, activity: Activity) -> str:
        """Create a new activity"""
        data = {
            "childId": activity.child_id,
            "name": activity.name,
            "location": activity.location.dict(),
            "scheduledStart": activity.scheduled_start.isoformat(),
            "scheduledEnd": activity.scheduled_end.isoformat(),
            "status": activity.status.value,
            "pickupRequired": activity.pickup_required,
            "assignedPickup": activity.assigned_pickup,
            "notes": activity.notes
        }
        result = self.client.mutation("activities:create", data)
        return result["_id"]
    
    def update_activity_status(self, activity_id: str, status: str) -> bool:
        """Update activity status"""
        result = self.client.mutation("activities:updateStatus", {
            "id": activity_id,
            "status": status
        })
        return result.get("success", False)
    
    def get_activities_by_child(self, child_id: str) -> List[Activity]:
        """Get all activities for a child"""
        results = self.client.query("activities:getByChild", {"childId": child_id})
        return [Activity(**r) for r in results]
    
    # Schedule Operations
    def get_member_schedule(self, member_id: str, date: datetime) -> Optional[Schedule]:
        """Get schedule for a member on a specific date"""
        result = self.client.query("schedules:getByMemberDate", {
            "memberId": member_id,
            "date": date.date().isoformat()
        })
        if result:
            return Schedule(**result)
        return None
    
    def update_member_availability(self, member_id: str, date: datetime, 
                                  availability_windows: List[Dict]) -> bool:
        """Update member's availability windows"""
        result = self.client.mutation("schedules:updateAvailability", {
            "memberId": member_id,
            "date": date.date().isoformat(),
            "availabilityWindows": availability_windows
        })
        return result.get("success", False)
    
    # Schedule Change Operations
    def report_schedule_change(self, change: ScheduleChange) -> str:
        """Report a schedule change"""
        data = {
            "activityId": change.activity_id,
            "changeType": change.change_type,
            "originalTime": change.original_time.isoformat() if change.original_time else None,
            "newTime": change.new_time.isoformat() if change.new_time else None,
            "originalLocation": change.original_location.dict() if change.original_location else None,
            "newLocation": change.new_location.dict() if change.new_location else None,
            "reason": change.reason,
            "reportedBy": change.reported_by,
            "timestamp": change.timestamp.isoformat(),
            "processed": False
        }
        result = self.client.mutation("scheduleChanges:create", data)
        return result["_id"]
    
    def get_unprocessed_changes(self) -> List[ScheduleChange]:
        """Get all unprocessed schedule changes"""
        results = self.client.query("scheduleChanges:getUnprocessed")
        return [ScheduleChange(**r) for r in results]
    
    # Pickup Arrangement Operations
    def create_pickup_arrangement(self, arrangement: PickupArrangement) -> str:
        """Create a pickup arrangement"""
        data = {
            "activityId": arrangement.activity_id,
            "childId": arrangement.child_id,
            "assignedTo": arrangement.assigned_to,
            "pickupTime": arrangement.pickup_time.isoformat(),
            "pickupLocation": arrangement.pickup_location.dict(),
            "estimatedTravelTime": arrangement.estimated_travel_time,
            "confirmed": arrangement.confirmed,
            "backupOptions": arrangement.backup_options,
            "notes": arrangement.notes
        }
        result = self.client.mutation("pickupArrangements:create", data)
        return result["_id"]
    
    def confirm_pickup_arrangement(self, arrangement_id: str) -> bool:
        """Confirm a pickup arrangement"""
        result = self.client.mutation("pickupArrangements:confirm", {
            "id": arrangement_id
        })
        return result.get("success", False)
    
    # Coordination Request Operations
    def create_coordination_request(self, request: CoordinationRequest) -> str:
        """Create a coordination request"""
        data = {
            "scheduleChangeId": request.schedule_change.activity_id,
            "affectedMembers": request.affected_members,
            "urgency": request.urgency,
            "deadline": request.deadline.isoformat() if request.deadline else None,
            "status": "pending",
            "constraints": json.dumps(request.constraints)
        }
        result = self.client.mutation("coordinationRequests:create", data)
        return result["_id"]
    
    def update_coordination_status(self, request_id: str, status: str) -> bool:
        """Update coordination request status"""
        result = self.client.mutation("coordinationRequests:updateStatus", {
            "id": request_id,
            "status": status
        })
        return result.get("success", False)
    
    # Agent Message Operations
    def send_agent_message(self, message: AgentMessage) -> str:
        """Send a message between agents"""
        data = {
            "senderId": message.sender_id,
            "recipientId": message.recipient_id,
            "messageType": message.message_type,
            "content": json.dumps(message.content),
            "timestamp": message.timestamp.isoformat(),
            "requiresResponse": message.requires_response,
            "priority": message.priority,
            "processed": False
        }
        result = self.client.mutation("agentMessages:create", data)
        return result["_id"]
    
    def get_unprocessed_messages(self, recipient_id: str) -> List[AgentMessage]:
        """Get unprocessed messages for a recipient"""
        results = self.client.query("agentMessages:getUnprocessed", {
            "recipientId": recipient_id
        })
        messages = []
        for r in results:
            r['content'] = json.loads(r['content'])
            messages.append(AgentMessage(**r))
        return messages
    
    def mark_message_processed(self, message_id: str) -> bool:
        """Mark a message as processed"""
        result = self.client.mutation("agentMessages:markProcessed", {
            "id": message_id
        })
        return result.get("success", False)