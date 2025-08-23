"""State Management and Memory System for Family Coordination"""

from typing import Dict, List, Any, Optional, Set
from datetime import datetime, timedelta, time
from enum import Enum
import json
from dataclasses import dataclass, asdict, field
import pickle
import os

class ActivityStatus(Enum):
    """Status of family activities"""
    SCHEDULED = "scheduled"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    RESCHEDULED = "rescheduled"
    DELAYED = "delayed"

class LocationType(Enum):
    """Types of locations"""
    HOME = "home"
    SCHOOL = "school"
    WORK = "work"
    ACTIVITY = "activity"
    TRANSIT = "transit"
    MEDICAL = "medical"
    OTHER = "other"

@dataclass
class FamilyMemberState:
    """Current state of a family member"""
    id: str
    name: str
    role: str
    current_location: str
    location_type: LocationType
    status: str  # Available, Busy, In Transit, etc.
    current_activity: Optional[str] = None
    next_activity: Optional[str] = None
    next_activity_time: Optional[datetime] = None
    transportation_mode: str = "car"
    special_needs: List[str] = field(default_factory=list)
    preferences: Dict[str, Any] = field(default_factory=dict)
    availability_windows: List[tuple] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        data['location_type'] = self.location_type.value
        if self.next_activity_time:
            data['next_activity_time'] = self.next_activity_time.isoformat()
        return data

@dataclass
class Activity:
    """Represents a family activity or event"""
    id: str
    title: str
    participant: str  # Family member ID
    location: str
    start_time: datetime
    end_time: datetime
    status: ActivityStatus
    priority: str  # high, medium, low
    recurring: bool = False
    recurrence_pattern: Optional[str] = None
    transportation_required: bool = True
    can_be_rescheduled: bool = True
    dependencies: List[str] = field(default_factory=list)
    notes: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        data['status'] = self.status.value
        data['start_time'] = self.start_time.isoformat()
        data['end_time'] = self.end_time.isoformat()
        return data

@dataclass
class FamilyCalendarEvent:
    """Calendar event with family context"""
    activity: Activity
    assigned_driver: Optional[str] = None
    pickup_time: Optional[datetime] = None
    dropoff_time: Optional[datetime] = None
    carpool_available: bool = False
    carpool_families: List[str] = field(default_factory=list)
    conflicts: List[str] = field(default_factory=list)
    resolution_status: str = "pending"

class FamilyStateManager:
    """Manages the state of the entire family system"""
    
    def __init__(self, storage_path: str = "family_state.pkl"):
        self.storage_path = storage_path
        self.family_members: Dict[str, FamilyMemberState] = {}
        self.activities: Dict[str, Activity] = {}
        self.calendar: Dict[str, List[FamilyCalendarEvent]] = {}  # date -> events
        self.conflicts: List[Dict[str, Any]] = []
        self.decisions_log: List[Dict[str, Any]] = []
        self.preferences: Dict[str, Any] = {}
        self.emergency_contacts: Dict[str, str] = {}
        self.regular_schedule: Dict[str, List[Dict[str, Any]]] = {}  # Weekly patterns
        self.transportation_matrix: Dict[str, Dict[str, int]] = {}  # Travel times
        
        # Initialize default family members
        self._initialize_family()
        
        # Load saved state if exists
        self.load_state()
    
    def _initialize_family(self):
        """Initialize default family members"""
        self.family_members = {
            "mom": FamilyMemberState(
                id="mom",
                name="Sarah",
                role="Parent",
                current_location="Home",
                location_type=LocationType.HOME,
                status="Available",
                preferences={"prefers_morning_pickups": True, "max_driving_distance": 20},
                availability_windows=[(time(9, 0), time(17, 0))]  # Work hours
            ),
            "dad": FamilyMemberState(
                id="dad",
                name="John",
                role="Parent",
                current_location="Office",
                location_type=LocationType.WORK,
                status="Working",
                preferences={"flexible_schedule": True, "can_work_remote": True},
                availability_windows=[(time(8, 0), time(18, 0))]
            ),
            "child1": FamilyMemberState(
                id="child1",
                name="Emma",
                role="Child",
                current_location="School",
                location_type=LocationType.SCHOOL,
                status="In Class",
                special_needs=["volleyball_equipment", "debate_materials"],
                preferences={"wants_independence": True}
            ),
            "child2": FamilyMemberState(
                id="child2",
                name="Max",
                role="Child",
                current_location="School",
                location_type=LocationType.SCHOOL,
                status="In Class",
                special_needs=["soccer_gear", "piano_books"],
                preferences={"needs_reminders": True}
            )
        }
        
        # Initialize emergency contacts
        self.emergency_contacts = {
            "grandma": "555-0101",
            "uncle_mike": "555-0102",
            "neighbor_susan": "555-0103",
            "school_office": "555-0200",
            "family_doctor": "555-0300"
        }
        
        # Initialize transportation matrix (minutes between locations)
        self.transportation_matrix = {
            "home": {"school": 15, "work": 25, "soccer_field": 10, "piano_studio": 20},
            "school": {"home": 15, "work": 20, "soccer_field": 12, "piano_studio": 18},
            "work": {"home": 25, "school": 20, "soccer_field": 30, "piano_studio": 15},
            "soccer_field": {"home": 10, "school": 12, "work": 30, "piano_studio": 25},
            "piano_studio": {"home": 20, "school": 18, "work": 15, "soccer_field": 25}
        }
    
    def update_member_state(
        self, 
        member_id: str, 
        location: Optional[str] = None,
        status: Optional[str] = None,
        current_activity: Optional[str] = None
    ):
        """Update a family member's current state"""
        if member_id in self.family_members:
            member = self.family_members[member_id]
            if location:
                member.current_location = location
            if status:
                member.status = status
            if current_activity:
                member.current_activity = current_activity
            
            # Log state change
            self._log_decision({
                "type": "state_update",
                "member": member_id,
                "changes": {
                    "location": location,
                    "status": status,
                    "activity": current_activity
                },
                "timestamp": datetime.now().isoformat()
            })
    
    def add_activity(
        self,
        title: str,
        participant: str,
        location: str,
        start_time: datetime,
        end_time: datetime,
        priority: str = "medium",
        recurring: bool = False
    ) -> Activity:
        """Add a new activity to the system"""
        import uuid
        
        activity = Activity(
            id=str(uuid.uuid4()),
            title=title,
            participant=participant,
            location=location,
            start_time=start_time,
            end_time=end_time,
            status=ActivityStatus.SCHEDULED,
            priority=priority,
            recurring=recurring
        )
        
        self.activities[activity.id] = activity
        
        # Add to calendar
        date_key = start_time.date().isoformat()
        if date_key not in self.calendar:
            self.calendar[date_key] = []
        
        calendar_event = FamilyCalendarEvent(activity=activity)
        self.calendar[date_key].append(calendar_event)
        
        # Check for conflicts
        self._check_conflicts(activity)
        
        return activity
    
    def _check_conflicts(self, new_activity: Activity):
        """Check for scheduling conflicts"""
        date_key = new_activity.start_time.date().isoformat()
        if date_key in self.calendar:
            for event in self.calendar[date_key]:
                if event.activity.id != new_activity.id:
                    # Check time overlap
                    if (new_activity.start_time < event.activity.end_time and 
                        new_activity.end_time > event.activity.start_time):
                        
                        # Check if same person or parent needed for both
                        if (event.activity.participant == new_activity.participant or
                            self._requires_same_driver(event.activity, new_activity)):
                            
                            conflict = {
                                "id": f"conflict_{len(self.conflicts)}",
                                "activities": [new_activity.id, event.activity.id],
                                "type": "time_overlap",
                                "participants": [new_activity.participant, event.activity.participant],
                                "time_range": {
                                    "start": max(new_activity.start_time, event.activity.start_time).isoformat(),
                                    "end": min(new_activity.end_time, event.activity.end_time).isoformat()
                                },
                                "status": "unresolved"
                            }
                            self.conflicts.append(conflict)
    
    def _requires_same_driver(self, activity1: Activity, activity2: Activity) -> bool:
        """Check if two activities require the same driver"""
        # If both are children's activities at overlapping times
        children = ["child1", "child2"]
        if (activity1.participant in children and 
            activity2.participant in children and
            activity1.transportation_required and 
            activity2.transportation_required):
            
            # Check if pickup/dropoff times conflict
            travel_time = self.get_travel_time(activity1.location, activity2.location)
            if travel_time is not None:
                # Can't be at two places considering travel time
                time_needed = timedelta(minutes=travel_time + 10)  # Add buffer
                if abs(activity1.start_time - activity2.start_time) < time_needed:
                    return True
        
        return False
    
    def get_travel_time(self, from_location: str, to_location: str) -> Optional[int]:
        """Get travel time between locations in minutes"""
        from_key = from_location.lower().replace(" ", "_")
        to_key = to_location.lower().replace(" ", "_")
        
        if from_key in self.transportation_matrix:
            return self.transportation_matrix[from_key].get(to_key, 20)  # Default 20 min
        return 20
    
    def get_member_availability(
        self, 
        member_id: str, 
        date: datetime,
        duration_minutes: int = 60
    ) -> List[tuple]:
        """Get available time slots for a family member"""
        member = self.family_members.get(member_id)
        if not member:
            return []
        
        date_key = date.date().isoformat()
        busy_times = []
        
        # Get all activities for this member on this date
        if date_key in self.calendar:
            for event in self.calendar[date_key]:
                if event.activity.participant == member_id:
                    # Add buffer for transportation
                    buffer = timedelta(minutes=30)
                    busy_times.append((
                        event.activity.start_time - buffer,
                        event.activity.end_time + buffer
                    ))
        
        # Calculate available slots
        available_slots = []
        day_start = datetime.combine(date.date(), time(6, 0))  # 6 AM
        day_end = datetime.combine(date.date(), time(22, 0))   # 10 PM
        
        # Check work hours for parents
        if member.role == "Parent" and member.availability_windows:
            for window_start, window_end in member.availability_windows:
                work_start = datetime.combine(date.date(), window_start)
                work_end = datetime.combine(date.date(), window_end)
                busy_times.append((work_start, work_end))
        
        # Sort busy times
        busy_times.sort(key=lambda x: x[0])
        
        # Find gaps
        current_time = day_start
        for busy_start, busy_end in busy_times:
            if current_time < busy_start:
                gap_duration = (busy_start - current_time).total_seconds() / 60
                if gap_duration >= duration_minutes:
                    available_slots.append((current_time, busy_start))
            current_time = max(current_time, busy_end)
        
        # Check end of day
        if current_time < day_end:
            gap_duration = (day_end - current_time).total_seconds() / 60
            if gap_duration >= duration_minutes:
                available_slots.append((current_time, day_end))
        
        return available_slots
    
    def resolve_conflict(self, conflict_id: str, resolution: Dict[str, Any]):
        """Resolve a scheduling conflict"""
        for conflict in self.conflicts:
            if conflict["id"] == conflict_id:
                conflict["status"] = "resolved"
                conflict["resolution"] = resolution
                conflict["resolved_at"] = datetime.now().isoformat()
                
                # Log resolution
                self._log_decision({
                    "type": "conflict_resolution",
                    "conflict_id": conflict_id,
                    "resolution": resolution,
                    "timestamp": datetime.now().isoformat()
                })
                break
    
    def get_family_schedule(self, date: datetime) -> Dict[str, List[Dict[str, Any]]]:
        """Get complete family schedule for a date"""
        date_key = date.date().isoformat()
        schedule = {}
        
        for member_id, member in self.family_members.items():
            member_schedule = []
            
            if date_key in self.calendar:
                for event in self.calendar[date_key]:
                    if event.activity.participant == member_id:
                        member_schedule.append({
                            "time": event.activity.start_time.strftime("%H:%M"),
                            "activity": event.activity.title,
                            "location": event.activity.location,
                            "duration": (event.activity.end_time - event.activity.start_time).total_seconds() / 60,
                            "status": event.activity.status.value,
                            "driver": event.assigned_driver
                        })
            
            # Sort by time
            member_schedule.sort(key=lambda x: x["time"])
            schedule[member.name] = member_schedule
        
        return schedule
    
    def _log_decision(self, decision: Dict[str, Any]):
        """Log a decision or action"""
        self.decisions_log.append(decision)
        
        # Keep only last 100 decisions
        if len(self.decisions_log) > 100:
            self.decisions_log = self.decisions_log[-100:]
    
    def save_state(self):
        """Save current state to file"""
        state = {
            "family_members": {k: v.to_dict() for k, v in self.family_members.items()},
            "activities": {k: v.to_dict() for k, v in self.activities.items()},
            "calendar": self.calendar,
            "conflicts": self.conflicts,
            "decisions_log": self.decisions_log,
            "preferences": self.preferences,
            "emergency_contacts": self.emergency_contacts
        }
        
        with open(self.storage_path, 'wb') as f:
            pickle.dump(state, f)
    
    def load_state(self):
        """Load state from file"""
        if os.path.exists(self.storage_path):
            try:
                with open(self.storage_path, 'rb') as f:
                    state = pickle.load(f)
                    
                # Restore state
                # Note: This is simplified - in production would need proper deserialization
                self.conflicts = state.get("conflicts", [])
                self.decisions_log = state.get("decisions_log", [])
                self.preferences = state.get("preferences", {})
                
            except Exception as e:
                print(f"Could not load saved state: {e}")
    
    def get_state_summary(self) -> Dict[str, Any]:
        """Get summary of current family state"""
        return {
            "family_members": {
                member_id: {
                    "name": member.name,
                    "status": member.status,
                    "location": member.current_location,
                    "current_activity": member.current_activity
                }
                for member_id, member in self.family_members.items()
            },
            "active_conflicts": len([c for c in self.conflicts if c["status"] == "unresolved"]),
            "todays_activities": len(self.calendar.get(datetime.now().date().isoformat(), [])),
            "recent_decisions": self.decisions_log[-5:] if self.decisions_log else []
        }