"""Family configuration system for FamilyFlow"""

from typing import Dict, List, Any, Optional
from datetime import time
from enum import Enum
from pydantic import BaseModel, Field
import yaml
import json

class WorkScheduleType(Enum):
    """Types of work schedules"""
    FIXED = "fixed"
    FLEXIBLE = "flexible"
    REMOTE = "remote"
    HYBRID = "hybrid"
    SHIFT = "shift"

class AvailabilityLevel(Enum):
    """Parent availability levels"""
    ALWAYS_AVAILABLE = "always_available"
    WORK_HOURS_ONLY = "work_hours_only"
    EMERGENCY_ONLY = "emergency_only"
    PREFERRED_TIMES = "preferred_times"
    LIMITED = "limited"

class ActivityComplexity(Enum):
    """Activity pickup complexity levels"""
    LOW = "low"  # Consistent timing, reliable
    MEDIUM = "medium"  # Some variation, occasional changes
    HIGH = "high"  # Irregular hours, frequent changes

class DaySchedule(BaseModel):
    """Daily schedule configuration"""
    start: str = Field(description="Start time in HH:MM format")
    end: str = Field(description="End time in HH:MM format")
    flexible: bool = Field(default=False, description="If schedule is flexible")
    notes: Optional[str] = None

class ParentConfig(BaseModel):
    """Parent configuration model"""
    name: str
    role: str = Field(description="Parent A, Parent B, etc.")
    work_schedule: Dict[str, DaySchedule]
    work_type: WorkScheduleType = WorkScheduleType.FIXED
    pickup_preferences: Dict[str, Any] = Field(default_factory=dict)
    emergency_availability: AvailabilityLevel = AvailabilityLevel.ALWAYS_AVAILABLE
    notification_methods: List[str] = Field(default_factory=lambda: ["text", "app_push"])
    phone: Optional[str] = None
    email: Optional[str] = None
    max_travel_time: int = 30  # minutes
    preferred_pickup_radius: float = 15.0  # miles
    avoid_times: List[str] = Field(default_factory=list)  # Times to avoid in HH:MM format

class ActivitySchedule(BaseModel):
    """Activity schedule configuration"""
    name: str
    activity_type: str
    days: List[str]
    time: str  # Format: "HH:MM-HH:MM"
    location: str
    pickup_required: bool = True
    backup_pickup_order: List[str] = Field(default_factory=list)
    season: Optional[str] = None
    complexity: ActivityComplexity = ActivityComplexity.MEDIUM
    cancellation_frequency: str = "low"  # low, medium, high
    advance_notice: str = "2_hours"

class ChildConfig(BaseModel):
    """Child configuration model"""
    name: str
    age: int
    school: str
    grade: Optional[str] = None
    regular_activities: List[ActivitySchedule] = Field(default_factory=list)
    preferred_pickup_parent: Optional[str] = None
    comfort_with_backup: bool = True
    needs_car_seat: bool = False
    special_requirements: List[str] = Field(default_factory=list)
    emergency_contacts: List[str] = Field(default_factory=list)

class BackupContact(BaseModel):
    """Backup contact configuration"""
    name: str
    relationship: str  # grandparent, aunt/uncle, family friend, etc.
    availability: str  # always, weekday_afternoons, emergency_only, etc.
    pickup_preference: str  # flexible, close_to_home, scheduled_only
    phone: Optional[str] = None
    email: Optional[str] = None
    authorized_for_pickup: bool = True
    max_travel_time: int = 30

class FamilyConfiguration(BaseModel):
    """Complete family configuration"""
    family_id: str
    family_name: str
    parents: List[ParentConfig]
    children: List[ChildConfig]
    backup_contacts: List[BackupContact] = Field(default_factory=list)
    home_address: Optional[str] = None
    preferences: Dict[str, Any] = Field(default_factory=dict)
    emergency_procedures: Dict[str, Any] = Field(default_factory=dict)
    
    def get_parent_count(self) -> int:
        """Get number of parents"""
        return len(self.parents)
    
    def get_child_count(self) -> int:
        """Get number of children"""
        return len(self.children)
    
    def get_total_activities(self) -> int:
        """Get total number of activities across all children"""
        return sum(len(child.regular_activities) for child in self.children)
    
    def get_complexity_level(self) -> str:
        """Determine family complexity level"""
        parent_count = self.get_parent_count()
        child_count = self.get_child_count()
        activity_count = self.get_total_activities()
        
        if parent_count == 1 or (child_count == 1 and activity_count <= 2):
            return "basic"
        elif child_count <= 2 and activity_count <= 4:
            return "moderate"
        else:
            return "complex"

class ActivityTemplate(BaseModel):
    """Template for common activities"""
    name: str
    category: str  # sports, arts, academic, stem
    typical_schedule: str
    season: str
    pickup_complexity: ActivityComplexity
    cancellation_frequency: str
    advance_notice: str
    equipment_needed: List[str] = Field(default_factory=list)
    typical_duration: str
    age_range: str

# Activity Templates Library
ACTIVITY_TEMPLATES = {
    # Sports Activities
    "soccer": ActivityTemplate(
        name="Soccer Practice",
        category="sports",
        typical_schedule="2x_weekly_practice + weekend_games",
        season="spring_fall",
        pickup_complexity=ActivityComplexity.MEDIUM,
        cancellation_frequency="low",
        advance_notice="same_day_to_2_hours",
        equipment_needed=["cleats", "shin_guards", "water_bottle"],
        typical_duration="90_minutes",
        age_range="5-18"
    ),
    "basketball": ActivityTemplate(
        name="Basketball",
        category="sports",
        typical_schedule="2x_weekly_practice + weekend_games",
        season="winter",
        pickup_complexity=ActivityComplexity.MEDIUM,
        cancellation_frequency="low",
        advance_notice="2_hours",
        equipment_needed=["basketball_shoes", "water_bottle"],
        typical_duration="90_minutes",
        age_range="7-18"
    ),
    "swimming": ActivityTemplate(
        name="Swimming",
        category="sports",
        typical_schedule="3x_weekly_practice",
        season="year_round",
        pickup_complexity=ActivityComplexity.LOW,
        cancellation_frequency="low",
        advance_notice="24_hours",
        equipment_needed=["swimsuit", "goggles", "towel"],
        typical_duration="60_minutes",
        age_range="4-18"
    ),
    
    # Arts & Music
    "piano": ActivityTemplate(
        name="Piano Lessons",
        category="arts",
        typical_schedule="weekly_lessons",
        season="year_round",
        pickup_complexity=ActivityComplexity.LOW,
        cancellation_frequency="low",
        advance_notice="24_hours_typical",
        equipment_needed=["music_books"],
        typical_duration="30-60_minutes",
        age_range="5-18"
    ),
    "dance": ActivityTemplate(
        name="Dance Class",
        category="arts",
        typical_schedule="weekly_classes",
        season="year_round",
        pickup_complexity=ActivityComplexity.LOW,
        cancellation_frequency="low",
        advance_notice="same_day",
        equipment_needed=["dance_shoes", "leotard"],
        typical_duration="60_minutes",
        age_range="3-18"
    ),
    "drama_club": ActivityTemplate(
        name="Drama Club",
        category="arts",
        typical_schedule="3x_weekly_rehearsal + weekend_shows",
        season="production_based",
        pickup_complexity=ActivityComplexity.HIGH,
        cancellation_frequency="medium",
        advance_notice="30_minutes_to_2_hours",
        equipment_needed=["script", "costume_pieces"],
        typical_duration="120_minutes",
        age_range="8-18"
    ),
    
    # Academic & STEM
    "tutoring": ActivityTemplate(
        name="Tutoring",
        category="academic",
        typical_schedule="1-2x_weekly",
        season="year_round",
        pickup_complexity=ActivityComplexity.LOW,
        cancellation_frequency="medium",
        advance_notice="24_hours",
        equipment_needed=["homework", "textbooks"],
        typical_duration="60_minutes",
        age_range="6-18"
    ),
    "robotics": ActivityTemplate(
        name="Robotics Club",
        category="stem",
        typical_schedule="2x_weekly + weekend_competitions",
        season="year_round",
        pickup_complexity=ActivityComplexity.HIGH,
        cancellation_frequency="low",
        advance_notice="same_day",
        equipment_needed=["laptop", "robot_kit"],
        typical_duration="120_minutes",
        age_range="10-18"
    ),
    "chess_club": ActivityTemplate(
        name="Chess Club",
        category="academic",
        typical_schedule="weekly_meetings",
        season="year_round",
        pickup_complexity=ActivityComplexity.LOW,
        cancellation_frequency="low",
        advance_notice="same_day",
        equipment_needed=["chess_set"],
        typical_duration="90_minutes",
        age_range="7-18"
    )
}

# Predefined Family Configuration Examples
FAMILY_PRESETS = {
    "basic_family": {
        "description": "Two-parent household with one child",
        "parent_count": 2,
        "child_count": 1,
        "typical_activities": ["soccer", "piano"],
        "complexity": "basic"
    },
    "moderate_family": {
        "description": "Two-parent household with two children",
        "parent_count": 2,
        "child_count": 2,
        "typical_activities": ["soccer", "basketball", "piano", "tutoring"],
        "complexity": "moderate"
    },
    "complex_family": {
        "description": "Two-parent household with 3-4 children",
        "parent_count": 2,
        "child_count": 3,
        "typical_activities": ["soccer", "basketball", "swimming", "piano", "dance", "robotics"],
        "complexity": "complex"
    },
    "single_parent": {
        "description": "Single parent with backup support",
        "parent_count": 1,
        "child_count": 1,
        "backup_contacts": 2,
        "typical_activities": ["soccer", "tutoring"],
        "complexity": "moderate"
    }
}

class FamilyConfigManager:
    """Manager for family configurations"""
    
    @staticmethod
    def create_from_preset(preset_name: str, family_name: str) -> FamilyConfiguration:
        """Create a family configuration from a preset"""
        if preset_name not in FAMILY_PRESETS:
            raise ValueError(f"Unknown preset: {preset_name}")
        
        preset = FAMILY_PRESETS[preset_name]
        
        # Create parents
        parents = []
        for i in range(preset["parent_count"]):
            parent = ParentConfig(
                name=f"Parent_{chr(65+i)}",  # Parent_A, Parent_B, etc.
                role=f"Parent {chr(65+i)}",
                work_schedule={
                    "monday": DaySchedule(start="09:00", end="17:00"),
                    "tuesday": DaySchedule(start="09:00", end="17:00"),
                    "wednesday": DaySchedule(start="09:00", end="17:00"),
                    "thursday": DaySchedule(start="09:00", end="17:00"),
                    "friday": DaySchedule(start="09:00", end="17:00")
                }
            )
            parents.append(parent)
        
        # Create children
        children = []
        for i in range(preset["child_count"]):
            child = ChildConfig(
                name=f"Child_{i+1}",
                age=8 + i,
                school="Elementary School",
                regular_activities=[]
            )
            children.append(child)
        
        # Create backup contacts if specified
        backup_contacts = []
        if preset.get("backup_contacts", 0) > 0:
            for i in range(preset["backup_contacts"]):
                backup = BackupContact(
                    name=f"Backup_{i+1}",
                    relationship="family_friend",
                    availability="emergency_only"
                )
                backup_contacts.append(backup)
        
        return FamilyConfiguration(
            family_id=f"{family_name.lower().replace(' ', '_')}",
            family_name=family_name,
            parents=parents,
            children=children,
            backup_contacts=backup_contacts
        )
    
    @staticmethod
    def save_to_yaml(config: FamilyConfiguration, filepath: str):
        """Save configuration to YAML file"""
        with open(filepath, 'w') as f:
            yaml.dump(config.dict(), f, default_flow_style=False)
    
    @staticmethod
    def load_from_yaml(filepath: str) -> FamilyConfiguration:
        """Load configuration from YAML file"""
        with open(filepath, 'r') as f:
            data = yaml.safe_load(f)
        return FamilyConfiguration(**data)
    
    @staticmethod
    def save_to_json(config: FamilyConfiguration, filepath: str):
        """Save configuration to JSON file"""
        with open(filepath, 'w') as f:
            json.dump(config.dict(), f, indent=2)
    
    @staticmethod
    def load_from_json(filepath: str) -> FamilyConfiguration:
        """Load configuration from JSON file"""
        with open(filepath, 'r') as f:
            data = json.load(f)
        return FamilyConfiguration(**data)