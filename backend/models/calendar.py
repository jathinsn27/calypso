"""
Calendar Integration Models

Data structures for calendar events, attendees, and Google Calendar integration.
"""

from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any, Union
from datetime import datetime, timedelta
from enum import Enum
import uuid


class EventType(str, Enum):
    """Types of calendar events."""
    ACTIVITY = "activity"
    PICKUP = "pickup"
    MEETING = "meeting"
    APPOINTMENT = "appointment"
    PERSONAL = "personal"
    WORK = "work"
    FAMILY = "family"
    COORDINATION = "coordination"
    EMERGENCY = "emergency"


class EventStatus(str, Enum):
    """Status of calendar events."""
    CONFIRMED = "confirmed"
    TENTATIVE = "tentative"
    CANCELLED = "cancelled"
    NEEDS_ACTION = "needs_action"


class AttendeeStatus(str, Enum):
    """Attendee response status."""
    ACCEPTED = "accepted"
    DECLINED = "declined"
    TENTATIVE = "tentative"
    NEEDS_ACTION = "needs_action"


class RecurrenceFrequency(str, Enum):
    """Event recurrence frequency."""
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    YEARLY = "yearly"


class EventAttendee(BaseModel):
    """Represents an event attendee with response status."""
    
    email: str
    display_name: Optional[str] = None
    status: AttendeeStatus = AttendeeStatus.NEEDS_ACTION
    is_organizer: bool = False
    is_resource: bool = False  # e.g., conference room
    
    # Family-specific fields
    family_member_id: Optional[str] = None
    family_role: Optional[str] = None  # parent, child
    
    @validator('email')
    def validate_email(cls, v):
        if '@' not in v:
            raise ValueError('Invalid email address')
        return v.lower().strip()


class RecurrenceRule(BaseModel):
    """Event recurrence rule configuration."""
    
    frequency: RecurrenceFrequency
    interval: int = 1  # Every N frequency units
    count: Optional[int] = None  # Number of occurrences
    until: Optional[datetime] = None  # End date
    
    # Weekly recurrence specific
    by_weekday: List[int] = Field(default_factory=list)  # 0=Monday, 6=Sunday
    
    # Monthly recurrence specific
    by_month_day: List[int] = Field(default_factory=list)  # Day of month
    by_set_pos: List[int] = Field(default_factory=list)  # First, second, last, etc.
    
    # Yearly recurrence specific
    by_month: List[int] = Field(default_factory=list)  # Month of year
    by_year_day: List[int] = Field(default_factory=list)  # Day of year
    
    @validator('interval')
    def validate_interval(cls, v):
        if v < 1:
            raise ValueError('Interval must be at least 1')
        return v


class CalendarEvent(BaseModel):
    """
    Enhanced calendar event model supporting Google Calendar integration
    and family coordination features.
    """
    
    # Core event fields
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    google_event_id: Optional[str] = None  # Google Calendar event ID
    title: str
    description: Optional[str] = None
    
    # Timing
    start_time: datetime
    end_time: datetime
    timezone: str = "America/New_York"
    all_day: bool = False
    
    # Location and logistics
    location: Optional[str] = None
    location_coordinates: Optional[Dict[str, float]] = None  # lat, lng
    virtual_meeting_url: Optional[str] = None
    
    # Event classification
    event_type: EventType = EventType.PERSONAL
    status: EventStatus = EventStatus.CONFIRMED
    visibility: str = "default"  # default, public, private
    
    # Attendees and organization
    organizer: Optional[EventAttendee] = None
    attendees: List[EventAttendee] = Field(default_factory=list)
    
    # Recurrence
    recurrence_rule: Optional[RecurrenceRule] = None
    is_recurring: bool = False
    recurrence_id: Optional[str] = None  # Parent event ID for recurring events
    
    # Family-specific fields
    family_id: Optional[str] = None
    assigned_family_member: Optional[str] = None
    requires_coordination: bool = False
    coordination_request_id: Optional[str] = None
    
    # Activity-specific fields (for child activities)
    child_id: Optional[str] = None
    activity_id: Optional[str] = None
    pickup_required: bool = False
    pickup_location: Optional[str] = None
    pickup_time: Optional[datetime] = None
    pickup_parent: Optional[str] = None
    
    # Integration and sync
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    last_synced: Optional[datetime] = None
    sync_source: str = "internal"  # internal, google, manual
    
    # Notifications and reminders
    reminders: List[Dict[str, Any]] = Field(default_factory=list)
    notification_sent: bool = False
    
    # Metadata and tags
    tags: List[str] = Field(default_factory=list)
    priority: int = Field(default=0, ge=0, le=10)  # 0=low, 10=high
    color: Optional[str] = None
    
    @validator('start_time', 'end_time')
    def validate_times(cls, v):
        if not isinstance(v, datetime):
            raise ValueError('Times must be datetime objects')
        return v
    
    def __init__(self, **data):
        super().__init__(**data)
        if self.end_time <= self.start_time:
            raise ValueError('End time must be after start time')
    
    def get_duration_minutes(self) -> int:
        """Get event duration in minutes."""
        return int((self.end_time - self.start_time).total_seconds() / 60)
    
    def is_all_day_event(self) -> bool:
        """Check if this is an all-day event."""
        return self.all_day or (
            self.start_time.time() == datetime.min.time() and
            self.get_duration_minutes() >= 1440  # 24 hours
        )
    
    def conflicts_with(self, other: 'CalendarEvent') -> bool:
        """Check if this event conflicts with another event."""
        return not (self.end_time <= other.start_time or self.start_time >= other.end_time)
    
    def add_attendee(self, attendee: EventAttendee) -> None:
        """Add an attendee to the event."""
        # Check if attendee already exists
        for existing in self.attendees:
            if existing.email == attendee.email:
                # Update existing attendee
                existing.status = attendee.status
                existing.display_name = attendee.display_name or existing.display_name
                return
        
        self.attendees.append(attendee)
    
    def remove_attendee(self, email: str) -> bool:
        """Remove an attendee by email."""
        for i, attendee in enumerate(self.attendees):
            if attendee.email == email:
                del self.attendees[i]
                return True
        return False
    
    def update_attendee_status(self, email: str, status: AttendeeStatus) -> bool:
        """Update attendee response status."""
        for attendee in self.attendees:
            if attendee.email == email:
                attendee.status = status
                return True
        return False
    
    def get_family_attendees(self) -> List[EventAttendee]:
        """Get attendees who are family members."""
        return [a for a in self.attendees if a.family_member_id]
    
    def is_family_event(self) -> bool:
        """Check if this is a family-related event."""
        return (self.family_id is not None or 
                len(self.get_family_attendees()) > 0 or
                self.event_type in [EventType.FAMILY, EventType.ACTIVITY, EventType.COORDINATION])
    
    def requires_pickup(self) -> bool:
        """Check if this event requires pickup coordination."""
        return (self.pickup_required or 
                self.event_type in [EventType.ACTIVITY] and self.child_id is not None)
    
    def add_reminder(self, minutes_before: int, method: str = "popup") -> None:
        """Add a reminder to the event."""
        reminder = {
            "id": str(uuid.uuid4()),
            "minutes_before": minutes_before,
            "method": method,  # popup, email, sms
            "created_at": datetime.now()
        }
        self.reminders.append(reminder)
    
    def update_sync_timestamp(self) -> None:
        """Update the last sync timestamp."""
        self.last_synced = datetime.now()
        self.updated_at = datetime.now()
    
    def to_google_event_format(self) -> Dict[str, Any]:
        """Convert to Google Calendar event format."""
        google_event = {
            "summary": self.title,
            "description": self.description,
            "start": {
                "dateTime": self.start_time.isoformat(),
                "timeZone": self.timezone
            },
            "end": {
                "dateTime": self.end_time.isoformat(),
                "timeZone": self.timezone
            },
            "location": self.location,
            "status": self.status.value,
            "visibility": self.visibility,
            "attendees": [
                {
                    "email": attendee.email,
                    "displayName": attendee.display_name,
                    "responseStatus": attendee.status.value
                }
                for attendee in self.attendees
            ],
            "reminders": {
                "useDefault": len(self.reminders) == 0,
                "overrides": [
                    {
                        "method": reminder["method"],
                        "minutes": reminder["minutes_before"]
                    }
                    for reminder in self.reminders
                ]
            }
        }
        
        # Add recurrence if applicable
        if self.recurrence_rule:
            # TODO: Convert recurrence rule to Google Calendar RRULE format
            pass
        
        return google_event


class CalendarIntegration(BaseModel):
    """
    Manages calendar integration settings and synchronization state
    for families and individual members.
    """
    
    integration_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    family_id: str
    family_member_id: Optional[str] = None  # None for family-wide integration
    
    # Google Calendar integration
    google_calendar_enabled: bool = False
    google_calendar_id: Optional[str] = None  # Primary calendar ID
    additional_calendar_ids: List[str] = Field(default_factory=list)
    google_access_token: Optional[str] = None
    google_refresh_token: Optional[str] = None
    google_token_expires_at: Optional[datetime] = None
    
    # Sync settings
    sync_direction: str = "bidirectional"  # import_only, export_only, bidirectional
    auto_sync_enabled: bool = True
    sync_interval_minutes: int = 15
    last_full_sync: Optional[datetime] = None
    last_incremental_sync: Optional[datetime] = None
    
    # Sync filters and rules
    sync_event_types: List[EventType] = Field(default_factory=lambda: list(EventType))
    sync_date_range_days: int = 365  # Days forward and backward to sync
    exclude_all_day_events: bool = False
    exclude_private_events: bool = False
    
    # Conflict resolution
    conflict_resolution_strategy: str = "manual"  # manual, google_wins, internal_wins, newest_wins
    sync_errors: List[Dict[str, Any]] = Field(default_factory=list)
    
    # Performance and monitoring
    total_events_synced: int = 0
    total_sync_attempts: int = 0
    successful_syncs: int = 0
    average_sync_duration: Optional[float] = None  # seconds
    
    def is_token_valid(self) -> bool:
        """Check if Google access token is still valid."""
        if not self.google_token_expires_at:
            return False
        return datetime.now() < self.google_token_expires_at
    
    def needs_token_refresh(self) -> bool:
        """Check if token needs refreshing soon."""
        if not self.google_token_expires_at:
            return True
        
        # Refresh if expires within 5 minutes
        return datetime.now() + timedelta(minutes=5) >= self.google_token_expires_at
    
    def update_sync_stats(self, duration: float, success: bool, events_synced: int = 0) -> None:
        """Update synchronization statistics."""
        self.total_sync_attempts += 1
        if success:
            self.successful_syncs += 1
            self.total_events_synced += events_synced
            
            if self.average_sync_duration is None:
                self.average_sync_duration = duration
            else:
                # Update running average
                total_duration = self.average_sync_duration * (self.successful_syncs - 1) + duration
                self.average_sync_duration = total_duration / self.successful_syncs
    
    def add_sync_error(self, error: str, event_id: Optional[str] = None, details: Dict[str, Any] = None) -> None:
        """Add a synchronization error."""
        error_record = {
            "id": str(uuid.uuid4()),
            "timestamp": datetime.now(),
            "error": error,
            "event_id": event_id,
            "details": details or {},
            "resolved": False
        }
        self.sync_errors.append(error_record)
        
        # Keep only the last 50 errors
        if len(self.sync_errors) > 50:
            self.sync_errors = self.sync_errors[-50:]
    
    def get_sync_health_status(self) -> Dict[str, Any]:
        """Get sync health and status information."""
        success_rate = (self.successful_syncs / self.total_sync_attempts * 100) if self.total_sync_attempts > 0 else 0
        unresolved_errors = len([e for e in self.sync_errors if not e.get("resolved", False)])
        
        status = "healthy"
        if success_rate < 80:
            status = "degraded"
        if unresolved_errors > 5 or not self.is_token_valid():
            status = "unhealthy"
        
        return {
            "status": status,
            "success_rate": success_rate,
            "total_syncs": self.total_sync_attempts,
            "events_synced": self.total_events_synced,
            "unresolved_errors": unresolved_errors,
            "token_valid": self.is_token_valid(),
            "needs_token_refresh": self.needs_token_refresh(),
            "last_sync": self.last_incremental_sync,
            "average_sync_duration": self.average_sync_duration
        }


class CalendarConflict(BaseModel):
    """Represents a conflict between calendar events."""
    
    conflict_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    family_id: str
    
    # Conflicting events
    event1: CalendarEvent
    event2: CalendarEvent
    
    # Conflict analysis
    conflict_type: str  # time_overlap, resource_conflict, attendee_conflict
    severity: str = "medium"  # low, medium, high, critical
    
    # Resolution
    resolution_strategy: Optional[str] = None
    resolved: bool = False
    resolved_at: Optional[datetime] = None
    resolution_notes: Optional[str] = None
    
    # Impact assessment
    affected_family_members: List[str] = Field(default_factory=list)
    coordination_required: bool = False
    
    def get_overlap_duration(self) -> int:
        """Get overlap duration in minutes."""
        if not self.event1.conflicts_with(self.event2):
            return 0
        
        overlap_start = max(self.event1.start_time, self.event2.start_time)
        overlap_end = min(self.event1.end_time, self.event2.end_time)
        
        return int((overlap_end - overlap_start).total_seconds() / 60)
    
    def suggest_resolutions(self) -> List[Dict[str, Any]]:
        """Suggest possible conflict resolutions."""
        suggestions = []
        
        # Time-based suggestions
        if self.conflict_type == "time_overlap":
            suggestions.extend([
                {
                    "strategy": "reschedule_event1",
                    "description": f"Reschedule '{self.event1.title}' to avoid conflict",
                    "impact": "medium"
                },
                {
                    "strategy": "reschedule_event2", 
                    "description": f"Reschedule '{self.event2.title}' to avoid conflict",
                    "impact": "medium"
                },
                {
                    "strategy": "shorten_event1",
                    "description": f"Shorten '{self.event1.title}' duration",
                    "impact": "low"
                }
            ])
        
        return suggestions