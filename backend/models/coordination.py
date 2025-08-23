"""
Coordination Data Models

Data structures for family coordination requests, results, and sessions.
"""

from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from enum import Enum
import uuid


class CoordinationType(str, Enum):
    """Types of coordination requests."""
    PICKUP_REQUEST = "pickup_request"
    SCHEDULE_CHANGE = "schedule_change"
    EMERGENCY = "emergency"
    ACTIVITY_CANCELLATION = "activity_cancellation"
    BACKUP_ARRANGEMENT = "backup_arrangement"
    ROUTINE_COORDINATION = "routine_coordination"


class CoordinationPriority(str, Enum):
    """Priority levels for coordination requests."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    EMERGENCY = "emergency"


class CoordinationStatus(str, Enum):
    """Status of coordination requests."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CANCELLED = "cancelled"
    EXPIRED = "expired"
    FAILED = "failed"


class PickupDetails(BaseModel):
    """Detailed information about a pickup request."""
    
    child_name: str
    activity_name: str
    pickup_time: str
    pickup_day: str
    location: str
    reason: str
    urgency: CoordinationPriority = CoordinationPriority.MEDIUM
    
    # Enhanced pickup details
    backup_contact: Optional[str] = None
    special_instructions: Optional[str] = None
    estimated_duration: int = 15  # minutes
    weather_conditions: Optional[str] = None
    traffic_considerations: Optional[str] = None
    
    @validator('child_name', 'activity_name', 'pickup_time', 'pickup_day', 'location', 'reason')
    def validate_required_fields(cls, v):
        if not v or not v.strip():
            raise ValueError("Required field cannot be empty")
        return v.strip()


class CoordinationRequest(BaseModel):
    """
    Represents a coordination request between family members.
    Enhanced with tracking, notifications, and AI integration.
    """
    
    request_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    family_id: str
    request_type: CoordinationType
    requesting_parent: str
    responding_parent: Optional[str] = None
    priority: CoordinationPriority = CoordinationPriority.MEDIUM
    status: CoordinationStatus = CoordinationStatus.PENDING
    
    # Request details
    pickup_details: Optional[PickupDetails] = None
    description: Optional[str] = None
    context: Dict[str, Any] = Field(default_factory=dict)
    
    # Timing information
    created_at: datetime = Field(default_factory=datetime.now)
    requested_completion_time: Optional[datetime] = None
    response_deadline: Optional[datetime] = None
    
    # Communication tracking
    messages: List[Dict[str, Any]] = Field(default_factory=list)
    notification_sent: bool = False
    notification_attempts: int = 0
    
    # AI and optimization
    ai_suggestions: List[Dict[str, Any]] = Field(default_factory=list)
    optimization_score: Optional[float] = None
    confidence_level: Optional[float] = None
    
    def __init__(self, **data):
        super().__init__(**data)
        # Set response deadline based on priority
        if not self.response_deadline:
            self.response_deadline = self.created_at + self._get_response_timeout()
    
    def _get_response_timeout(self) -> timedelta:
        """Get response timeout based on priority."""
        timeout_map = {
            CoordinationPriority.EMERGENCY: timedelta(minutes=2),
            CoordinationPriority.HIGH: timedelta(minutes=5),
            CoordinationPriority.MEDIUM: timedelta(minutes=15),
            CoordinationPriority.LOW: timedelta(minutes=30)
        }
        return timeout_map.get(self.priority, timedelta(minutes=15))
    
    def is_expired(self) -> bool:
        """Check if the coordination request has expired."""
        return datetime.now() > self.response_deadline if self.response_deadline else False
    
    def get_time_remaining(self) -> int:
        """Get remaining time in minutes before expiration."""
        if not self.response_deadline:
            return 0
        
        remaining = self.response_deadline - datetime.now()
        return max(0, int(remaining.total_seconds() / 60))
    
    def can_be_processed(self) -> bool:
        """Check if the request can be processed."""
        return (self.status in [CoordinationStatus.PENDING, CoordinationStatus.IN_PROGRESS] and
                not self.is_expired())
    
    def add_message(self, sender: str, message: str, message_type: str = "text") -> None:
        """Add a message to the communication log."""
        self.messages.append({
            "id": str(uuid.uuid4()),
            "sender": sender,
            "message": message,
            "message_type": message_type,
            "timestamp": datetime.now(),
            "read": False
        })
    
    def add_ai_suggestion(self, suggestion: Dict[str, Any]) -> None:
        """Add an AI-generated suggestion."""
        self.ai_suggestions.append({
            **suggestion,
            "id": str(uuid.uuid4()),
            "created_at": datetime.now()
        })
    
    def update_status(self, new_status: CoordinationStatus, reason: Optional[str] = None) -> None:
        """Update the request status with optional reason."""
        old_status = self.status
        self.status = new_status
        
        # Log status change
        self.add_message(
            sender="system",
            message=f"Status changed from {old_status} to {new_status}" + (f": {reason}" if reason else ""),
            message_type="status_change"
        )


class CoordinationResult(BaseModel):
    """
    Represents the result of a coordination process.
    Enhanced with metrics, feedback, and learning data.
    """
    
    result_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    request_id: str
    family_id: str
    assigned_parent: str
    reasoning: str
    coordination_time: float  # seconds
    
    # Result details
    messages: Dict[str, str] = Field(default_factory=dict)
    resolution_method: str = "manual"  # manual, ai_assisted, automated
    success: bool = True
    
    # Performance metrics
    efficiency_score: Optional[float] = None  # 0-10 scale
    parent_satisfaction_score: Optional[float] = None  # 0-10 scale
    response_time_score: Optional[float] = None  # 0-10 scale
    
    # Learning and improvement data
    alternative_solutions: List[Dict[str, Any]] = Field(default_factory=list)
    lessons_learned: List[str] = Field(default_factory=list)
    improvement_suggestions: List[str] = Field(default_factory=list)
    
    # Timing information
    resolved_at: datetime = Field(default_factory=datetime.now)
    actual_completion_time: Optional[datetime] = None
    
    def get_efficiency_score(self) -> float:
        """Calculate efficiency score based on various factors."""
        if self.efficiency_score is not None:
            return self.efficiency_score
        
        # Calculate based on coordination time and success
        base_score = 8.0 if self.success else 3.0
        
        # Adjust based on coordination time
        if self.coordination_time <= 30:  # Very fast
            base_score += 1.5
        elif self.coordination_time <= 60:  # Fast
            base_score += 1.0
        elif self.coordination_time <= 120:  # Reasonable
            base_score += 0.5
        elif self.coordination_time > 300:  # Slow
            base_score -= 1.0
        
        # Ensure score is within valid range
        return max(0.0, min(10.0, base_score))
    
    def add_alternative_solution(self, solution: Dict[str, Any]) -> None:
        """Add an alternative solution that was considered."""
        self.alternative_solutions.append({
            **solution,
            "id": str(uuid.uuid4()),
            "added_at": datetime.now()
        })
    
    def add_lesson_learned(self, lesson: str) -> None:
        """Add a lesson learned from this coordination."""
        if lesson not in self.lessons_learned:
            self.lessons_learned.append(lesson)
    
    def add_improvement_suggestion(self, suggestion: str) -> None:
        """Add an improvement suggestion."""
        if suggestion not in self.improvement_suggestions:
            self.improvement_suggestions.append(suggestion)


class CoordinationSession(BaseModel):
    """
    Represents a complete coordination session from request to resolution.
    Enhanced with comprehensive tracking and analytics.
    """
    
    session_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    family_id: str
    request: CoordinationRequest
    result: Optional[CoordinationResult] = None
    
    # Session tracking
    started_at: datetime = Field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    total_duration: Optional[float] = None  # seconds
    
    # Participants and communication
    participants: List[str] = Field(default_factory=list)
    total_messages: int = 0
    communication_channels_used: List[str] = Field(default_factory=list)
    
    # Analytics and insights
    coordination_pattern: Optional[str] = None  # pattern identified by AI
    similar_sessions: List[str] = Field(default_factory=list)  # IDs of similar sessions
    complexity_score: Optional[float] = None  # 0-10 scale
    
    # Performance metrics
    response_time: Optional[float] = None  # seconds to first response
    resolution_time: Optional[float] = None  # seconds to resolution
    parent_engagement_score: Optional[float] = None  # 0-10 scale
    
    def is_complete(self) -> bool:
        """Check if the coordination session is complete."""
        return (self.result is not None and 
                self.request.status in [CoordinationStatus.RESOLVED, 
                                      CoordinationStatus.CANCELLED,
                                      CoordinationStatus.FAILED])
    
    def complete_session(self, result: CoordinationResult) -> None:
        """Complete the coordination session with a result."""
        self.result = result
        self.completed_at = datetime.now()
        if self.started_at:
            self.total_duration = (self.completed_at - self.started_at).total_seconds()
        self.total_messages = len(self.request.messages)
    
    def get_session_summary(self) -> Dict[str, Any]:
        """Get a summary of the coordination session."""
        return {
            "session_id": self.session_id,
            "family_id": self.family_id,
            "request_type": self.request.request_type.value,
            "priority": self.request.priority.value,
            "status": self.request.status.value,
            "started_at": self.started_at,
            "completed_at": self.completed_at,
            "is_complete": self.is_complete(),
            "total_duration": self.total_duration,
            "participants": self.participants,
            "total_messages": self.total_messages,
            "success": self.result.success if self.result else False,
            "efficiency_score": self.result.get_efficiency_score() if self.result else None,
            "assigned_parent": self.result.assigned_parent if self.result else None
        }
    
    def calculate_metrics(self) -> None:
        """Calculate session metrics for analytics."""
        if not self.is_complete() or not self.result:
            return
        
        # Calculate response time (time to first parent response)
        first_response = None
        for message in self.request.messages:
            if (message.get("sender") != "system" and 
                message.get("sender") != self.request.requesting_parent):
                first_response = message.get("timestamp")
                break
        
        if first_response:
            self.response_time = (first_response - self.started_at).total_seconds()
        
        # Calculate resolution time
        if self.completed_at:
            self.resolution_time = (self.completed_at - self.started_at).total_seconds()
        
        # Calculate complexity score based on various factors
        complexity_factors = 0
        
        # Priority affects complexity
        if self.request.priority == CoordinationPriority.EMERGENCY:
            complexity_factors += 3
        elif self.request.priority == CoordinationPriority.HIGH:
            complexity_factors += 2
        elif self.request.priority == CoordinationPriority.MEDIUM:
            complexity_factors += 1
        
        # Number of participants
        complexity_factors += len(self.participants) * 0.5
        
        # Number of messages
        complexity_factors += len(self.request.messages) * 0.1
        
        # Duration
        if self.total_duration and self.total_duration > 300:  # > 5 minutes
            complexity_factors += 1
        
        self.complexity_score = min(10.0, complexity_factors)
    
    def add_participant(self, participant: str) -> None:
        """Add a participant to the session."""
        if participant not in self.participants:
            self.participants.append(participant)
    
    def add_communication_channel(self, channel: str) -> None:
        """Add a communication channel used in this session."""
        if channel not in self.communication_channels_used:
            self.communication_channels_used.append(channel)