"""
Family Data Models

Core data structures for representing family members, activities, and relationships.
"""

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum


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


@dataclass
class Activity:
    """Represents a child's activity with scheduling and location details."""
    
    name: str
    day: str  # day of week
    time: str  # time range e.g., "16:00-17:00"
    location: str
    duration: str = "1 hour"
    cancellation_probability: float = 0.1
    emergency_contact: str = "Coach/Instructor"
    
    def __post_init__(self):
        """Validate activity data after initialization."""
        if not 0 <= self.cancellation_probability <= 1:
            raise ValueError("Cancellation probability must be between 0 and 1")
        
        if not self.name or not self.day or not self.time:
            raise ValueError("Activity name, day, and time are required")


@dataclass
class Child:
    """Represents a child with their activities and preferences."""
    
    name: str
    age: int
    activities: List[Activity] = field(default_factory=list)
    preferred_pickup_parent: Optional[str] = None
    special_needs: Optional[str] = None
    emergency_contact: str = "911"
    
    def __post_init__(self):
        """Validate child data after initialization."""
        if not 3 <= self.age <= 18:
            raise ValueError("Child age must be between 3 and 18")
        
        if not self.name:
            raise ValueError("Child name is required")
    
    def add_activity(self, activity: Activity) -> None:
        """Add an activity to the child's schedule."""
        if len(self.activities) >= 3:
            raise ValueError("Maximum 3 activities allowed per child")
        self.activities.append(activity)
    
    def get_activities_by_day(self, day: str) -> List[Activity]:
        """Get all activities for a specific day."""
        return [activity for activity in self.activities if activity.day.lower() == day.lower()]


@dataclass
class Parent:
    """Represents a parent with work schedule and pickup preferences."""
    
    name: str
    work_schedule: WorkSchedule
    pickup_preference: PickupPreference
    work_location: str
    availability_score: int = field(init=False)
    
    def __post_init__(self):
        """Calculate availability score based on pickup preference."""
        if not self.name:
            raise ValueError("Parent name is required")
        
        # Calculate availability score (1-10)
        score_map = {
            PickupPreference.ANYTIME: 8,
            PickupPreference.FLEXIBLE: 7,
            PickupPreference.LIMITED: 5,
            PickupPreference.AFTER_WORK: 4,
            PickupPreference.EMERGENCY_ONLY: 2
        }
        self.availability_score = score_map.get(self.pickup_preference, 5)
    
    def is_available_for_pickup(self, time: str, day: str) -> bool:
        """Check if parent is available for pickup at given time and day."""
        if self.pickup_preference == PickupPreference.EMERGENCY_ONLY:
            return False
        
        if self.pickup_preference == PickupPreference.AFTER_WORK:
            # Simple logic: assume available after 5 PM on weekdays
            return day.lower() in ['monday', 'tuesday', 'wednesday', 'thursday', 'friday']
        
        return True


@dataclass
class Family:
    """Represents a complete family with parents and children."""
    
    family_id: str
    family_name: str
    parents: List[Parent]
    children: List[Child]
    setup_date: datetime = field(default_factory=datetime.now)
    preferences: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        """Validate family data after initialization."""
        if len(self.parents) != 2:
            raise ValueError("Family must have exactly 2 parents")
        
        if not self.children:
            raise ValueError("Family must have at least 1 child")
        
        if not self.family_id or not self.family_name:
            raise ValueError("Family ID and name are required")
    
    def get_parent_by_name(self, name: str) -> Optional[Parent]:
        """Get a parent by their name."""
        for parent in self.parents:
            if parent.name.lower() == name.lower():
                return parent
        return None
    
    def get_child_by_name(self, name: str) -> Optional[Child]:
        """Get a child by their name."""
        for child in self.children:
            if child.name.lower() == name.lower():
                return child
        return None
    
    def get_most_available_parent(self) -> Parent:
        """Get the parent with the highest availability score."""
        return max(self.parents, key=lambda p: p.availability_score)
    
    def get_all_activities(self) -> List[Activity]:
        """Get all activities from all children."""
        activities = []
        for child in self.children:
            activities.extend(child.activities)
        return activities
    
    def get_activities_by_day(self, day: str) -> List[tuple[Child, Activity]]:
        """Get all activities for a specific day with child information."""
        activities = []
        for child in self.children:
            for activity in child.get_activities_by_day(day):
                activities.append((child, activity))
        return activities
