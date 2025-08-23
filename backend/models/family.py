"""
Family Data Models

Enhanced family data structures integrating calendar and coordination functionality.
"""

from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
import uuid


class WorkSchedule(str, Enum):
    """Work schedule options for parents."""
    STANDARD_9_5 = "9-5_weekdays"
    FLEXIBLE = "flexible"
    WORK_FROM_HOME = "work_from_home"
    SHIFT_WORK = "shift_work"
    CUSTOM = "custom"


class PickupPreference(str, Enum):
    """Pickup availability preferences for parents."""
    AFTER_WORK = "after_work"
    ANYTIME = "anytime"
    LIMITED = "limited"
    EMERGENCY_ONLY = "emergency_only"


class Activity(BaseModel):
    """
    Represents a child's activity with scheduling and location details.
    Enhanced with calendar integration and coordination features.
    """
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    day: str  # day of week
    time: str  # time range e.g., "16:00-17:00"
    location: str
    duration: str = "1 hour"
    cancellation_probability: float = Field(default=0.1, ge=0.0, le=1.0)
    emergency_contact: str = "Coach/Instructor"
    
    # Enhanced fields for integration
    calendar_event_id: Optional[str] = None  # Google Calendar event ID
    recurring: bool = True
    activity_type: str = "sport"  # sport, academic, social, etc.
    cost_per_session: Optional[float] = None
    instructor_contact: Optional[str] = None
    special_requirements: List[str] = Field(default_factory=list)
    
    # Coordination fields
    pickup_instructions: Optional[str] = None
    preferred_pickup_parent: Optional[str] = None
    backup_arrangements: List[str] = Field(default_factory=list)
    
    @validator('name', 'day', 'time', 'location')
    def validate_required_fields(cls, v):
        if not v or not v.strip():
            raise ValueError("Required field cannot be empty")
        return v.strip()
    
    @validator('day')
    def validate_day(cls, v):
        valid_days = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
        if v.lower() not in valid_days:
            raise ValueError(f"Day must be one of: {valid_days}")
        return v.lower()
    
    def is_on_day(self, day: str) -> bool:
        """Check if activity occurs on the specified day."""
        return self.day.lower() == day.lower()
    
    def get_start_time(self) -> str:
        """Extract start time from time range."""
        if "-" in self.time:
            return self.time.split("-")[0].strip()
        return self.time.strip()
    
    def get_end_time(self) -> str:
        """Extract end time from time range."""
        if "-" in self.time:
            return self.time.split("-")[1].strip()
        return self.time.strip()


class Child(BaseModel):
    """
    Represents a child with their activities and preferences.
    Enhanced with calendar integration and coordination features.
    """
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    age: int = Field(ge=3, le=18)
    activities: List[Activity] = Field(default_factory=list)
    preferred_pickup_parent: Optional[str] = None
    special_needs: Optional[str] = None
    emergency_contact: str = "911"
    
    # Enhanced fields for integration
    school: Optional[str] = None
    grade: Optional[str] = None
    allergies: List[str] = Field(default_factory=list)
    medical_conditions: List[str] = Field(default_factory=list)
    preferred_communication_method: str = "parent"  # parent, text, email
    
    # Calendar integration
    calendar_access: bool = False  # Whether child has their own calendar
    calendar_id: Optional[str] = None
    
    # Coordination preferences
    independence_level: str = "supervised"  # supervised, semi_independent, independent
    pickup_flexibility: str = "strict"  # strict, flexible, very_flexible
    
    @validator('name')
    def validate_name(cls, v):
        if not v or not v.strip():
            raise ValueError("Child name is required")
        return v.strip()
    
    @validator('activities')
    def validate_max_activities(cls, v):
        if len(v) > 5:
            raise ValueError("Maximum 5 activities allowed per child")
        return v
    
    def add_activity(self, activity: Activity) -> None:
        """Add an activity to the child's schedule."""
        if len(self.activities) >= 5:
            raise ValueError("Maximum 5 activities allowed per child")
        self.activities.append(activity)
    
    def remove_activity(self, activity_id: str) -> bool:
        """Remove an activity by ID."""
        for i, activity in enumerate(self.activities):
            if activity.id == activity_id:
                del self.activities[i]
                return True
        return False
    
    def get_activities_by_day(self, day: str) -> List[Activity]:
        """Get all activities for a specific day."""
        return [activity for activity in self.activities if activity.is_on_day(day)]
    
    def get_activity_by_id(self, activity_id: str) -> Optional[Activity]:
        """Get activity by ID."""
        for activity in self.activities:
            if activity.id == activity_id:
                return activity
        return None


class Parent(BaseModel):
    """
    Represents a parent with work schedule and pickup preferences.
    Enhanced with calendar integration and coordination features.
    """
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    work_schedule: WorkSchedule
    pickup_preference: PickupPreference
    work_location: str
    
    # Contact information
    email: Optional[str] = None
    phone: Optional[str] = None
    
    # Calendar integration
    google_calendar_id: Optional[str] = None
    calendar_access_token: Optional[str] = None
    last_calendar_sync: Optional[datetime] = None
    
    # Work details
    work_flexibility: str = "moderate"  # low, moderate, high
    typical_commute_time: int = 30  # minutes
    work_from_home_days: List[str] = Field(default_factory=list)
    
    # Coordination preferences
    notification_preferences: Dict[str, bool] = Field(default_factory=lambda: {
        "email": True,
        "sms": False,
        "push": True,
        "calendar": True
    })
    response_time_preference: int = 5  # minutes
    coordination_style: str = "collaborative"  # directive, collaborative, flexible
    
    # Calculated fields (set automatically)
    availability_score: int = Field(default=5, ge=1, le=10)
    
    @validator('name')
    def validate_name(cls, v):
        if not v or not v.strip():
            raise ValueError("Parent name is required")
        return v.strip()
    
    def __init__(self, **data):
        super().__init__(**data)
        # Calculate availability score based on pickup preference and work schedule
        self.availability_score = self._calculate_availability_score()
    
    def _calculate_availability_score(self) -> int:
        """Calculate availability score based on pickup preference and work schedule."""
        # Base score from pickup preference
        score_map = {
            PickupPreference.ANYTIME: 8,
            PickupPreference.AFTER_WORK: 6,
            PickupPreference.LIMITED: 4,
            PickupPreference.EMERGENCY_ONLY: 2
        }
        base_score = score_map.get(self.pickup_preference, 5)
        
        # Adjust based on work schedule
        if self.work_schedule == WorkSchedule.FLEXIBLE:
            base_score += 1
        elif self.work_schedule == WorkSchedule.WORK_FROM_HOME:
            base_score += 2
        elif self.work_schedule == WorkSchedule.SHIFT_WORK:
            base_score -= 1
        
        # Ensure score is within valid range
        return max(1, min(10, base_score))
    
    def is_available_for_pickup(self, time: str, day: str) -> bool:
        """
        Check if parent is available for pickup at given time and day.
        Enhanced logic considering work schedule and preferences.
        """
        if self.pickup_preference == PickupPreference.EMERGENCY_ONLY:
            return False
        
        day_lower = day.lower()
        
        # Work from home days have higher availability
        if day_lower in [d.lower() for d in self.work_from_home_days]:
            return True
        
        # Flexible and WFH schedules are generally available
        if self.work_schedule in [WorkSchedule.FLEXIBLE, WorkSchedule.WORK_FROM_HOME]:
            return True
        
        # After work preference logic
        if self.pickup_preference == PickupPreference.AFTER_WORK:
            # Simple logic: available after 5 PM on weekdays
            weekdays = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday']
            if day_lower in weekdays:
                try:
                    time_hour = int(time.split(':')[0])
                    return time_hour >= 17  # 5 PM or later
                except (ValueError, IndexError):
                    return False
            return True  # Available on weekends
        
        return self.pickup_preference == PickupPreference.ANYTIME
    
    def get_calendar_events(self, start_date: datetime, end_date: datetime) -> List[Dict[str, Any]]:
        """Get calendar events for the parent (placeholder for calendar integration)."""
        # TODO: Integrate with Google Calendar API
        return []
    
    def update_availability_score(self) -> None:
        """Update the availability score based on current settings."""
        self.availability_score = self._calculate_availability_score()


class Family(BaseModel):
    """
    Represents a complete family with parents and children.
    Enhanced with calendar integration and coordination features.
    """
    
    family_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    family_name: str
    parents: List[Parent] = Field(min_items=1, max_items=2)
    children: List[Child] = Field(min_items=1)
    setup_date: datetime = Field(default_factory=datetime.now)
    
    # Family preferences
    preferences: Dict[str, Any] = Field(default_factory=lambda: {
        'coordination_time_limit': 3,  # minutes
        'prefer_child_preferences': True,
        'optimize_travel_time': True,
        'emergency_response_time': 2,  # minutes
        'auto_assign_threshold': 1,  # minutes
        'require_confirmation': True
    })
    
    # Coordination settings
    coordination_rules: Dict[str, Any] = Field(default_factory=lambda: {
        'prioritize_closest_parent': True,
        'consider_work_commitments': True,
        'allow_backup_arrangements': True,
        'minimum_notice_minutes': 5,
        'max_coordination_attempts': 3
    })
    
    # Family calendar settings
    shared_calendar_id: Optional[str] = None
    calendar_sync_enabled: bool = True
    family_timezone: str = "America/New_York"
    
    # Status and metrics
    status: str = "active"  # active, inactive, setup_pending
    coordination_history_count: int = 0
    last_activity: Optional[datetime] = None
    
    @validator('parents')
    def validate_parents(cls, v):
        if len(v) < 1:
            raise ValueError("Family must have at least 1 parent")
        if len(v) > 2:
            raise ValueError("Family supports maximum 2 parents")
        return v
    
    @validator('children')
    def validate_children(cls, v):
        if len(v) < 1:
            raise ValueError("Family must have at least 1 child")
        return v
    
    @validator('family_name')
    def validate_family_name(cls, v):
        if not v or not v.strip():
            raise ValueError("Family name is required")
        return v.strip()
    
    def get_parent_by_name(self, name: str) -> Optional[Parent]:
        """Get a parent by their name."""
        for parent in self.parents:
            if parent.name.lower() == name.lower():
                return parent
        return None
    
    def get_parent_by_id(self, parent_id: str) -> Optional[Parent]:
        """Get a parent by their ID."""
        for parent in self.parents:
            if parent.id == parent_id:
                return parent
        return None
    
    def get_child_by_name(self, name: str) -> Optional[Child]:
        """Get a child by their name."""
        for child in self.children:
            if child.name.lower() == name.lower():
                return child
        return None
    
    def get_child_by_id(self, child_id: str) -> Optional[Child]:
        """Get a child by their ID."""
        for child in self.children:
            if child.id == child_id:
                return child
        return None
    
    def get_most_available_parent(self) -> Parent:
        """Get the parent with the highest availability score."""
        return max(self.parents, key=lambda p: p.availability_score)
    
    def get_all_activities(self) -> List[tuple[Child, Activity]]:
        """Get all activities from all children with child information."""
        activities = []
        for child in self.children:
            for activity in child.activities:
                activities.append((child, activity))
        return activities
    
    def get_activities_by_day(self, day: str) -> List[tuple[Child, Activity]]:
        """Get all activities for a specific day with child information."""
        activities = []
        for child in self.children:
            for activity in child.get_activities_by_day(day):
                activities.append((child, activity))
        return activities
    
    def get_family_schedule(self, start_date: datetime, end_date: datetime) -> Dict[str, List[Dict[str, Any]]]:
        """Get comprehensive family schedule for a date range."""
        schedule = {}
        
        # Add children's activities
        for child in self.children:
            for activity in child.activities:
                # TODO: Calculate actual dates based on recurring activities
                pass
        
        # Add parents' calendar events
        for parent in self.parents:
            # TODO: Get calendar events from Google Calendar
            pass
        
        return schedule
    
    def add_parent(self, parent: Parent) -> bool:
        """Add a parent to the family."""
        if len(self.parents) >= 2:
            raise ValueError("Family supports maximum 2 parents")
        self.parents.append(parent)
        return True
    
    def remove_parent(self, parent_id: str) -> bool:
        """Remove a parent from the family."""
        for i, parent in enumerate(self.parents):
            if parent.id == parent_id:
                del self.parents[i]
                return True
        return False
    
    def add_child(self, child: Child) -> bool:
        """Add a child to the family."""
        self.children.append(child)
        return True
    
    def remove_child(self, child_id: str) -> bool:
        """Remove a child from the family."""
        for i, child in enumerate(self.children):
            if child.id == child_id:
                del self.children[i]
                return True
        return False
    
    def update_last_activity(self) -> None:
        """Update the last activity timestamp."""
        self.last_activity = datetime.now()
    
    def get_family_summary(self) -> Dict[str, Any]:
        """Get a summary of the family configuration."""
        return {
            "family_id": self.family_id,
            "family_name": self.family_name,
            "setup_date": self.setup_date,
            "status": self.status,
            "parents": [{"id": p.id, "name": p.name, "availability_score": p.availability_score} for p in self.parents],
            "children": [{"id": c.id, "name": c.name, "age": c.age, "activity_count": len(c.activities)} for c in self.children],
            "total_activities": sum(len(c.activities) for c in self.children),
            "coordination_history_count": self.coordination_history_count,
            "last_activity": self.last_activity
        }