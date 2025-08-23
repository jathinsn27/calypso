"""
Family Configuration Manager

Handles loading, saving, and managing family configuration files.
"""

import yaml
import json
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime

from ..models.family import Family, Parent, Child, Activity
from ..models.family import WorkSchedule, PickupPreference


class FamilyConfigManager:
    """
    Manages family configuration files and data.
    
    Supports:
    - YAML configuration files
    - JSON configuration files
    - Configuration validation
    - Default configuration generation
    """
    
    def __init__(self, config_dir: str = "configs"):
        """Initialize configuration manager."""
        self.config_dir = Path(config_dir)
        self.config_dir.mkdir(exist_ok=True)
    
    def load_family_config(self, family_id: str) -> Optional[Family]:
        """
        Load family configuration from file.
        
        Args:
            family_id: Unique identifier for the family
            
        Returns:
            Family object or None if not found
        """
        # Try YAML first
        yaml_path = self.config_dir / f"{family_id}.yaml"
        if yaml_path.exists():
            return self._load_yaml_config(yaml_path)
        
        # Try JSON
        json_path = self.config_dir / f"{family_id}.json"
        if json_path.exists():
            return self._load_json_config(json_path)
        
        return None
    
    def save_family_config(self, family: Family, format: str = "yaml") -> bool:
        """
        Save family configuration to file.
        
        Args:
            family: Family object to save
            format: Output format ("yaml" or "json")
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if format.lower() == "yaml":
                return self._save_yaml_config(family)
            elif format.lower() == "json":
                return self._save_json_config(family)
            else:
                raise ValueError(f"Unsupported format: {format}")
        except Exception as e:
            print(f"Error saving family config: {e}")
            return False
    
    def create_default_config(self, family_name: str, parent1_name: str, parent2_name: str) -> Family:
        """
        Create a default family configuration.
        
        Args:
            family_name: Name of the family
            parent1_name: Name of first parent
            parent2_name: Name of second parent
            
        Returns:
            Family object with default configuration
        """
        # Create default parents
        parent1 = Parent(
            name=parent1_name,
            work_schedule=WorkSchedule.STANDARD_9_5,
            pickup_preference=PickupPreference.AFTER_WORK,
            work_location="Office"
        )
        
        parent2 = Parent(
            name=parent2_name,
            work_schedule=WorkSchedule.FLEXIBLE,
            pickup_preference=PickupPreference.ANYTIME,
            work_location="Home Office"
        )
        
        # Create default child
        default_child = Child(
            name="Child",
            age=8,
            activities=[],
            preferred_pickup_parent=None,
            special_needs=None
        )
        
        # Create family
        family = Family(
            family_id=f"{parent1_name.lower()}_{parent2_name.lower()}_family",
            family_name=family_name,
            parents=[parent1, parent2],
            children=[default_child],
            preferences={
                "coordination_time_limit": 3,
                "prefer_child_preferences": True,
                "optimize_travel_time": True,
                "emergency_response_time": 2
            }
        )
        
        return family
    
    def validate_config(self, config_data: Dict[str, Any]) -> bool:
        """
        Validate configuration data structure.
        
        Args:
            config_data: Configuration data to validate
            
        Returns:
            True if valid, False otherwise
        """
        required_fields = ["family_id", "family_name", "parents", "children"]
        
        for field in required_fields:
            if field not in config_data:
                print(f"Missing required field: {field}")
                return False
        
        if not isinstance(config_data["parents"], list) or len(config_data["parents"]) != 2:
            print("Family must have exactly 2 parents")
            return False
        
        if not isinstance(config_data["children"], list) or len(config_data["children"]) == 0:
            print("Family must have at least 1 child")
            return False
        
        return True
    
    def _load_yaml_config(self, file_path: Path) -> Optional[Family]:
        """Load configuration from YAML file."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                config_data = yaml.safe_load(f)
            
            if not self.validate_config(config_data):
                return None
            
            return self._dict_to_family(config_data)
            
        except Exception as e:
            print(f"Error loading YAML config: {e}")
            return None
    
    def _load_json_config(self, file_path: Path) -> Optional[Family]:
        """Load configuration from JSON file."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                config_data = json.load(f)
            
            if not self.validate_config(config_data):
                return None
            
            return self._dict_to_family(config_data)
            
        except Exception as e:
            print(f"Error loading JSON config: {e}")
            return None
    
    def _save_yaml_config(self, family: Family) -> bool:
        """Save family configuration to YAML file."""
        try:
            config_data = self._family_to_dict(family)
            file_path = self.config_dir / f"{family.family_id}.yaml"
            
            with open(file_path, 'w', encoding='utf-8') as f:
                yaml.dump(config_data, f, default_flow_style=False, indent=2)
            
            return True
            
        except Exception as e:
            print(f"Error saving YAML config: {e}")
            return False
    
    def _save_json_config(self, family: Family) -> bool:
        """Save family configuration to JSON file."""
        try:
            config_data = self._family_to_dict(family)
            file_path = self.config_dir / f"{family.family_id}.json"
            
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(config_data, f, indent=2, ensure_ascii=False)
            
            return True
            
        except Exception as e:
            print(f"Error saving JSON config: {e}")
            return False
    
    def _family_to_dict(self, family: Family) -> Dict[str, Any]:
        """Convert Family object to dictionary."""
        return {
            "family_id": family.family_id,
            "family_name": family.family_name,
            "setup_date": family.setup_date.isoformat(),
            "parents": [
                {
                    "name": parent.name,
                    "work_schedule": parent.work_schedule.value,
                    "pickup_preference": parent.pickup_preference.value,
                    "work_location": parent.work_location,
                    "availability_score": parent.availability_score
                }
                for parent in family.parents
            ],
            "children": [
                {
                    "name": child.name,
                    "age": child.age,
                    "activities": [
                        {
                            "name": activity.name,
                            "day": activity.day,
                            "time": activity.time,
                            "location": activity.location,
                            "duration": activity.duration,
                            "cancellation_probability": activity.cancellation_probability,
                            "emergency_contact": activity.emergency_contact
                        }
                        for activity in child.activities
                    ],
                    "preferred_pickup_parent": child.preferred_pickup_parent,
                    "special_needs": child.special_needs,
                    "emergency_contact": child.emergency_contact
                }
                for child in family.children
            ],
            "preferences": family.preferences,
            "progressive_scenarios": {}  # Will be populated by scenario engine
        }
    
    def _dict_to_family(self, config_data: Dict[str, Any]) -> Family:
        """Convert dictionary to Family object."""
        # Convert parents
        parents = []
        for parent_data in config_data["parents"]:
            parent = Parent(
                name=parent_data["name"],
                work_schedule=WorkSchedule(parent_data["work_schedule"]),
                pickup_preference=PickupPreference(parent_data["pickup_preference"]),
                work_location=parent_data["work_location"]
            )
            parents.append(parent)
        
        # Convert children
        children = []
        for child_data in config_data["children"]:
            activities = []
            for activity_data in child_data.get("activities", []):
                activity = Activity(
                    name=activity_data["name"],
                    day=activity_data["day"],
                    time=activity_data["time"],
                    location=activity_data["location"],
                    duration=activity_data.get("duration", "1 hour"),
                    cancellation_probability=activity_data.get("cancellation_probability", 0.1),
                    emergency_contact=activity_data.get("emergency_contact", "Coach/Instructor")
                )
                activities.append(activity)
            
            child = Child(
                name=child_data["name"],
                age=child_data["age"],
                activities=activities,
                preferred_pickup_parent=child_data.get("preferred_pickup_parent"),
                special_needs=child_data.get("special_needs"),
                emergency_contact=child_data.get("emergency_contact", "911")
            )
            children.append(child)
        
        # Create family
        family = Family(
            family_id=config_data["family_id"],
            family_name=config_data["family_name"],
            parents=parents,
            children=children,
            preferences=config_data.get("preferences", {}),
            setup_date=datetime.fromisoformat(config_data["setup_date"])
        )
        
        return family
    
    def list_family_configs(self) -> list[str]:
        """List all available family configuration files."""
        configs = []
        
        for file_path in self.config_dir.glob("*.yaml"):
            configs.append(file_path.stem)
        
        for file_path in self.config_dir.glob("*.json"):
            configs.append(file_path.stem)
        
        return list(set(configs))  # Remove duplicates
    
    def delete_family_config(self, family_id: str) -> bool:
        """Delete a family configuration file."""
        try:
            yaml_path = self.config_dir / f"{family_id}.yaml"
            json_path = self.config_dir / f"{family_id}.json"
            
            if yaml_path.exists():
                yaml_path.unlink()
                return True
            
            if json_path.exists():
                json_path.unlink()
                return True
            
            return False
            
        except Exception as e:
            print(f"Error deleting family config: {e}")
            return False
