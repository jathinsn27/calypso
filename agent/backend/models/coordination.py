"""
Coordination Models

Data structures for representing coordination requests and results between parents.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from datetime import datetime
from enum import Enum


class CoordinationType(str, Enum):
    """Types of coordination requests."""
    PICKUP_REQUEST = "pickup_request"
    SCHEDULE_CHANGE = "schedule_change"
    EMERGENCY_COORDINATION = "emergency_coordination"
    ROUTINE_CHECK = "routine_check"


class CoordinationPriority(str, Enum):
    """Priority levels for coordination requests."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class CoordinationStatus(str, Enum):
    """Status of coordination requests."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    DECLINED = "declined"
    EXPIRED = "expired"


@dataclass
class PickupDetails:
    """Details about a pickup request."""
    
    child_name: str
    activity_name: str
    pickup_time: str
    pickup_day: str
    location: str
    reason: str  # e.g., "cancelled", "early finish", "emergency"
    urgency: CoordinationPriority = CoordinationPriority.MEDIUM
    
    def __post_init__(self):
        """Validate pickup details."""
        if not all([self.child_name, self.activity_name, self.pickup_time, self.location]):
            raise ValueError("All pickup details are required")


@dataclass
class CoordinationRequest:
    """A request for coordination between parents."""
    
    request_id: str
    request_type: CoordinationType
    requesting_parent: str
    responding_parent: str
    priority: CoordinationPriority
    status: CoordinationStatus = CoordinationStatus.PENDING
    created_at: datetime = field(default_factory=datetime.now)
    expires_at: Optional[datetime] = None
    pickup_details: Optional[PickupDetails] = None
    additional_context: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        """Validate and set default values."""
        if not self.request_id or not self.requesting_parent or not self.responding_parent:
            raise ValueError("Request ID and parent names are required")
        
        # Set default expiration (3 minutes from creation)
        if not self.expires_at:
            self.expires_at = self.created_at.replace(second=0, microsecond=0)
            self.expires_at = self.expires_at.replace(minute=self.expires_at.minute + 3)
    
    def is_expired(self) -> bool:
        """Check if the coordination request has expired."""
        if not self.expires_at:
            return False
        return datetime.now() > self.expires_at
    
    def can_be_processed(self) -> bool:
        """Check if the request can still be processed."""
        return (self.status == CoordinationStatus.PENDING and 
                not self.is_expired())
    
    def get_time_remaining(self) -> Optional[int]:
        """Get time remaining in seconds before expiration."""
        if not self.expires_at:
            return None
        
        remaining = (self.expires_at - datetime.now()).total_seconds()
        return max(0, int(remaining))


@dataclass
class CoordinationResult:
    """Result of a coordination request."""
    
    request_id: str
    assigned_parent: str
    reasoning: str
    coordination_time: float  # seconds
    messages: Dict[str, str] = field(default_factory=dict)
    additional_notes: Optional[str] = None
    completed_at: datetime = field(default_factory=datetime.now)
    
    def __post_init__(self):
        """Validate coordination result."""
        if not self.request_id or not self.assigned_parent or not self.reasoning:
            raise ValueError("Request ID, assigned parent, and reasoning are required")
        
        if self.coordination_time < 0:
            raise ValueError("Coordination time cannot be negative")
    
    def get_efficiency_score(self) -> float:
        """Calculate efficiency score based on coordination time."""
        # Lower time = higher efficiency (max 10.0)
        if self.coordination_time <= 30:  # 30 seconds
            return 10.0
        elif self.coordination_time <= 60:  # 1 minute
            return 8.0
        elif self.coordination_time <= 120:  # 2 minutes
            return 6.0
        elif self.coordination_time <= 180:  # 3 minutes
            return 4.0
        else:
            return 2.0
    
    def get_summary(self) -> Dict[str, Any]:
        """Get a summary of the coordination result."""
        return {
            "request_id": self.request_id,
            "assigned_parent": self.assigned_parent,
            "reasoning": self.reasoning,
            "coordination_time": self.coordination_time,
            "efficiency_score": self.get_efficiency_score(),
            "messages_count": len(self.messages),
            "completed_at": self.completed_at.isoformat()
        }


@dataclass
class CoordinationSession:
    """A complete coordination session with request and result."""
    
    request: CoordinationRequest
    result: Optional[CoordinationResult] = None
    session_id: str = field(init=False)
    
    def __post_init__(self):
        """Generate session ID."""
        self.session_id = f"session_{self.request.request_id}"
    
    def is_complete(self) -> bool:
        """Check if the coordination session is complete."""
        return self.result is not None
    
    def get_duration(self) -> Optional[float]:
        """Get total duration of the coordination session."""
        if not self.result:
            return None
        
        return (self.result.completed_at - self.request.created_at).total_seconds()
    
    def get_session_summary(self) -> Dict[str, Any]:
        """Get a complete summary of the coordination session."""
        summary = {
            "session_id": self.session_id,
            "request_type": self.request.request_type.value,
            "priority": self.request.priority.value,
            "status": self.request.status.value,
            "created_at": self.request.created_at.isoformat(),
            "is_complete": self.is_complete()
        }
        
        if self.result:
            summary.update({
                "assigned_parent": self.result.assigned_parent,
                "coordination_time": self.result.coordination_time,
                "efficiency_score": self.result.get_efficiency_score(),
                "completed_at": self.result.completed_at.isoformat(),
                "total_duration": self.get_duration()
            })
        
        return summary
