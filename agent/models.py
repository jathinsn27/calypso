"""Data models for FamilyFlow system"""

from datetime import datetime
from typing import Optional, List, Dict, Any
from enum import Enum
from pydantic import BaseModel, Field

class ActivityStatus(Enum):
    """Status of a scheduled activity"""
    SCHEDULED = "scheduled"
    CANCELED = "canceled"
    DELAYED = "delayed"
    COMPLETED = "completed"
    IN_PROGRESS = "in_progress"

class MemberRole(Enum):
    """Family member roles"""
    PARENT = "parent"
    CHILD = "child"
    GUARDIAN = "guardian"

class AvailabilityStatus(Enum):
    """Availability status for family members"""
    AVAILABLE = "available"
    BUSY = "busy"
    MAYBE = "maybe"
    UNKNOWN = "unknown"

class Location(BaseModel):
    """Location information"""
    name: str
    address: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    
class FamilyMember(BaseModel):
    """Family member profile"""
    id: str
    name: str
    role: MemberRole
    phone: Optional[str] = None
    email: Optional[str] = None
    default_location: Optional[Location] = None
    preferences: Dict[str, Any] = Field(default_factory=dict)
    
class Activity(BaseModel):
    """Child activity information"""
    id: str
    child_id: str
    name: str
    location: Location
    scheduled_start: datetime
    scheduled_end: datetime
    status: ActivityStatus = ActivityStatus.SCHEDULED
    pickup_required: bool = True
    assigned_pickup: Optional[str] = None  # Family member ID
    notes: Optional[str] = None
    
class Schedule(BaseModel):
    """Schedule information for a family member"""
    member_id: str
    date: datetime
    activities: List[Activity] = Field(default_factory=list)
    commitments: List[Dict[str, Any]] = Field(default_factory=list)
    availability_windows: List[Dict[str, Any]] = Field(default_factory=list)
    
class ScheduleChange(BaseModel):
    """Represents a change in schedule"""
    activity_id: str
    change_type: str  # 'cancellation', 'delay', 'location_change'
    original_time: Optional[datetime] = None
    new_time: Optional[datetime] = None
    original_location: Optional[Location] = None
    new_location: Optional[Location] = None
    reason: Optional[str] = None
    reported_by: str  # Member ID
    timestamp: datetime = Field(default_factory=datetime.now)
    
class PickupArrangement(BaseModel):
    """Pickup arrangement details"""
    activity_id: str
    child_id: str
    assigned_to: str  # Family member ID
    pickup_time: datetime
    pickup_location: Location
    estimated_travel_time: Optional[int] = None  # minutes
    confirmed: bool = False
    backup_options: List[str] = Field(default_factory=list)  # Member IDs
    notes: Optional[str] = None
    
class CoordinationRequest(BaseModel):
    """Request for coordination from an agent"""
    request_id: str
    schedule_change: ScheduleChange
    affected_members: List[str]  # Member IDs
    urgency: str  # 'high', 'medium', 'low'
    deadline: Optional[datetime] = None
    constraints: Dict[str, Any] = Field(default_factory=dict)
    
class CoordinationResponse(BaseModel):
    """Response to a coordination request"""
    request_id: str
    proposed_arrangement: PickupArrangement
    alternatives: List[PickupArrangement] = Field(default_factory=list)
    confidence_score: float  # 0.0 to 1.0
    reasoning: str
    requires_confirmation: bool = True
    
class AgentMessage(BaseModel):
    """Message between agents"""
    sender_id: str
    recipient_id: str
    message_type: str  # 'query', 'response', 'notification', 'confirmation'
    content: Dict[str, Any]
    timestamp: datetime = Field(default_factory=datetime.now)
    requires_response: bool = False
    priority: str = 'normal'  # 'high', 'normal', 'low'