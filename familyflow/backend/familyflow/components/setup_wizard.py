#!/usr/bin/env python3
"""
SetupWizard Backend Handler

Handles family configuration setup, validation, and storage.
"""

import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import asdict, dataclass

from ..models.family import Family, Parent, Child, Activity, WorkSchedule, PickupPreference
from ..config.family_config import FamilyConfigManager


@dataclass
class SetupWizardRequest:
    """Request data for family setup."""
    parent1_name: str
    parent1_work_schedule: str
    parent1_pickup_pref: str
    parent1_work_location: str
    parent2_name: str
    parent2_work_schedule: str
    parent2_pickup_pref: str
    parent2_work_location: str
    num_children: int
    children: List[Dict[str, Any]]


@dataclass
class SetupWizardResponse:
    """Response data from family setup."""
    success: bool
    family_id: str
    family_name: str
    message: str
    config_data: Optional[Dict[str, Any]] = None
    errors: Optional[List[str]] = None


class SetupWizardHandler:
    """
    Backend handler for the SetupWizard component.
    
    Handles:
    - Family configuration validation
    - Data transformation and storage
    - Progressive scenario generation
    - Configuration file management
    """
    
    def __init__(self, config_dir: str = "configs"):
        """Initialize the setup wizard handler."""
        self.config_manager = FamilyConfigManager(config_dir)
        self.validation_errors = []
    
    def validate_setup_request(self, request: SetupWizardRequest) -> bool:
        """Validate the setup request data."""
        self.validation_errors = []
        
        # Validate parent names
        if not request.parent1_name.strip():
            self.validation_errors.append("Parent 1 name is required")
        if not request.parent2_name.strip():
            self.validation_errors.append("Parent 2 name is required")
        
        # Validate work schedules
        valid_schedules = [schedule.value for schedule in WorkSchedule]
        if request.parent1_work_schedule not in valid_schedules:
            self.validation_errors.append(f"Invalid work schedule for Parent 1: {request.parent1_work_schedule}")
        if request.parent2_work_schedule not in valid_schedules:
            self.validation_errors.append(f"Invalid work schedule for Parent 2: {request.parent2_work_schedule}")
        
        # Validate pickup preferences
        valid_preferences = [pref.value for pref in PickupPreference]
        if request.parent1_pickup_pref not in valid_preferences:
            self.validation_errors.append(f"Invalid pickup preference for Parent 1: {request.parent1_pickup_pref}")
        if request.parent2_pickup_pref not in valid_preferences:
            self.validation_errors.append(f"Invalid pickup preference for Parent 2: {request.parent2_pickup_pref}")
        
        # Validate work locations
        if not request.parent1_work_location.strip():
            self.validation_errors.append("Parent 1 work location is required")
        if not request.parent2_work_location.strip():
            self.validation_errors.append("Parent 2 work location is required")
        
        # Validate children
        if request.num_children < 1:
            self.validation_errors.append("At least one child is required")
        if request.num_children > 5:
            self.validation_errors.append("Maximum 5 children allowed")
        
        if len(request.children) != request.num_children:
            self.validation_errors.append("Number of children doesn't match children data")
        
        # Validate each child
        for i, child_data in enumerate(request.children):
            if not child_data.get('name', '').strip():
                self.validation_errors.append(f"Child {i+1} name is required")
            
            age = child_data.get('age', 0)
            if not isinstance(age, int) or age < 3 or age > 18:
                self.validation_errors.append(f"Child {i+1} age must be between 3 and 18")
            
            # Validate activities
            activities = child_data.get('activities', [])
            if len(activities) > 5:
                self.validation_errors.append(f"Child {i+1} cannot have more than 5 activities")
            
            for j, activity in enumerate(activities):
                if not activity.get('name', '').strip():
                    self.validation_errors.append(f"Child {i+1} activity {j+1} name is required")
                if not activity.get('day', '').strip():
                    self.validation_errors.append(f"Child {i+1} activity {j+1} day is required")
                if not activity.get('time', '').strip():
                    self.validation_errors.append(f"Child {i+1} activity {j+1} time is required")
                if not activity.get('location', '').strip():
                    self.validation_errors.append(f"Child {i+1} activity {j+1} location is required")
        
        return len(self.validation_errors) == 0
    
    def create_family_config(self, request: SetupWizardRequest) -> SetupWizardResponse:
        """Create family configuration from setup request."""
        try:
            # Validate request
            if not self.validate_setup_request(request):
                return SetupWizardResponse(
                    success=False,
                    family_id="",
                    family_name="",
                    message="Validation failed",
                    errors=self.validation_errors
                )
            
            # Generate family ID
            family_id = f"{request.parent1_name.lower()}_{request.parent2_name.lower()}_{uuid.uuid4().hex[:8]}"
            
            # Create parents
            parent1 = Parent(
                name=request.parent1_name,
                work_schedule=WorkSchedule(request.parent1_work_schedule),
                pickup_preference=PickupPreference(request.parent1_pickup_pref),
                work_location=request.parent1_work_location
            )
            
            parent2 = Parent(
                name=request.parent2_name,
                work_schedule=WorkSchedule(request.parent2_work_schedule),
                pickup_preference=PickupPreference(request.parent2_pickup_pref),
                work_location=request.parent2_work_location
            )
            
            # Create children
            children = []
            for child_data in request.children:
                activities = []
                for activity_data in child_data.get('activities', []):
                    activity = Activity(
                        name=activity_data['name'],
                        day=activity_data['day'],
                        time=activity_data['time'],
                        location=activity_data['location'],
                        duration=activity_data.get('duration', '1 hour'),
                        cancellation_probability=activity_data.get('cancellation_probability', 0.1),
                        emergency_contact=activity_data.get('emergency_contact', 'Coach/Instructor')
                    )
                    activities.append(activity)
                
                child = Child(
                    name=child_data['name'],
                    age=child_data['age'],
                    activities=activities,
                    preferred_pickup_parent=child_data.get('preferred_pickup_parent'),
                    special_needs=child_data.get('special_needs'),
                    emergency_contact=child_data.get('emergency_contact', '911')
                )
                children.append(child)
            
            # Create family
            family = Family(
                family_id=family_id,
                family_name=f"The {request.parent1_name} & {request.parent2_name} Family",
                setup_date=datetime.now().isoformat(),
                parents=[parent1, parent2],
                children=children,
                preferences=self._generate_default_preferences(),
                progressive_scenarios=self._generate_progressive_scenarios(children)
            )
            
            # Save configuration
            success = self.config_manager.save_family_config(family)
            if not success:
                return SetupWizardResponse(
                    success=False,
                    family_id=family_id,
                    family_name=family.family_name,
                    message="Failed to save configuration",
                    errors=["Configuration save failed"]
                )
            
            return SetupWizardResponse(
                success=True,
                family_id=family_id,
                family_name=family.family_name,
                message="Family configuration created successfully",
                config_data=asdict(family)
            )
            
        except Exception as e:
            return SetupWizardResponse(
                success=False,
                family_id="",
                family_name="",
                message=f"Error creating family configuration: {str(e)}",
                errors=[str(e)]
            )
    
    def _generate_default_preferences(self) -> Dict[str, Any]:
        """Generate default family preferences."""
        return {
            "coordination_time_limit": 3,
            "prefer_child_preferences": True,
            "optimize_travel_time": True,
            "emergency_response_time": 2
        }
    
    def _generate_progressive_scenarios(self, children: List[Child]) -> Dict[str, Any]:
        """Generate progressive development scenarios based on family configuration."""
        scenarios = {
            "scenario_1_2": {
                "name": "Single Activity Cancellation",
                "description": "Basic coordination between two parents when one activity is cancelled",
                "complexity": "Basic",
                "week": "1-2",
                "setup": {
                    "type": "single_cancellation",
                    "child_index": 0,
                    "activity_index": 0,
                    "crisis_type": "weather_cancellation"
                }
            }
        }
        
        # Add multi-child scenario if there are multiple children
        if len(children) >= 2:
            scenarios["scenario_3_4"] = {
                "name": "Multiple Children Coordination",
                "description": "Complex optimization when multiple children have overlapping activities",
                "complexity": "Moderate",
                "week": "3-4",
                "setup": {
                    "type": "multi_child",
                    "children_involved": [0, 1],
                    "crisis_type": "schedule_conflict"
                }
            }
        
        # Add crisis management scenario
        scenarios["scenario_5_6"] = {
            "name": "Parent Unavailability Crisis",
            "description": "Emergency coordination when one parent becomes unavailable",
            "complexity": "Complex",
            "week": "5-6",
            "setup": {
                "type": "crisis_management",
                "crisis_type": "parent_unavailable",
                "scenarios": [
                    "parent_stuck_in_meeting",
                    "parent_car_broken",
                    "parent_emergency_work"
                ]
            }
        }
        
        return scenarios
    
    def get_family_config(self, family_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve family configuration by ID."""
        family = self.config_manager.load_family_config(family_id)
        if family:
            return asdict(family)
        return None
    
    def update_family_config(self, family_id: str, updates: Dict[str, Any]) -> bool:
        """Update existing family configuration."""
        family = self.config_manager.load_family_config(family_id)
        if not family:
            return False
        
        # Apply updates (implement update logic based on requirements)
        # This is a simplified version - in production, you'd want more sophisticated update handling
        
        return self.config_manager.save_family_config(family)
    
    def delete_family_config(self, family_id: str) -> bool:
        """Delete family configuration."""
        return self.config_manager.delete_family_config(family_id)
    
    def list_family_configs(self) -> List[Dict[str, Any]]:
        """List all family configurations."""
        configs = self.config_manager.list_family_configs()
        return [{"family_id": config.family_id, "family_name": config.family_name} for config in configs]
    
    def export_family_config(self, family_id: str, format: str = "json") -> Optional[str]:
        """Export family configuration in specified format."""
        family = self.config_manager.load_family_config(family_id)
        if not family:
            return None
        
        if format.lower() == "json":
            return json.dumps(asdict(family), indent=2)
        elif format.lower() == "yaml":
            import yaml
            return yaml.dump(asdict(family), default_flow_style=False)
        else:
            raise ValueError(f"Unsupported format: {format}")
    
    def import_family_config(self, config_data: str, format: str = "json") -> SetupWizardResponse:
        """Import family configuration from external source."""
        try:
            if format.lower() == "json":
                data = json.loads(config_data)
            elif format.lower() == "yaml":
                import yaml
                data = yaml.safe_load(config_data)
            else:
                return SetupWizardResponse(
                    success=False,
                    family_id="",
                    family_name="",
                    message=f"Unsupported format: {format}",
                    errors=[f"Format {format} not supported"]
                )
            
            # Validate imported data
            # This would include more comprehensive validation
            if not data.get('family_id') or not data.get('family_name'):
                return SetupWizardResponse(
                    success=False,
                    family_id="",
                    family_name="",
                    message="Invalid configuration data",
                    errors=["Missing required fields"]
                )
            
            # Create family object from imported data
            # This is simplified - in production you'd want more robust import handling
            
            return SetupWizardResponse(
                success=True,
                family_id=data.get('family_id', ''),
                family_name=data.get('family_name', ''),
                message="Configuration imported successfully",
                config_data=data
            )
            
        except Exception as e:
            return SetupWizardResponse(
                success=False,
                family_id="",
                family_name="",
                message=f"Import failed: {str(e)}",
                errors=[str(e)]
            )


# Example usage and testing
if __name__ == "__main__":
    # Create handler instance
    handler = SetupWizardHandler()
    
    # Example setup request
    example_request = SetupWizardRequest(
        parent1_name="Sarah",
        parent1_work_schedule="9-5_weekdays",
        parent1_pickup_pref="after_work",
        parent1_work_location="Downtown Office",
        parent2_name="Mike",
        parent2_work_schedule="flexible",
        parent2_pickup_pref="anytime",
        parent2_work_location="Home Office",
        num_children=2,
        children=[
            {
                "name": "Emma",
                "age": 8,
                "activities": [
                    {
                        "name": "Soccer",
                        "day": "Tuesday",
                        "time": "3:30 PM",
                        "location": "Community Park"
                    }
                ],
                "preferred_pickup_parent": "Sarah",
                "special_needs": None
            },
            {
                "name": "Jake",
                "age": 6,
                "activities": [
                    {
                        "name": "Swimming",
                        "day": "Thursday",
                        "time": "4:00 PM",
                        "location": "Community Pool"
                    }
                ],
                "preferred_pickup_parent": "Mike",
                "special_needs": None
            }
        ]
    )
    
    # Test the handler
    print("Testing SetupWizard Handler...")
    print("=" * 50)
    
    # Validate request
    is_valid = handler.validate_setup_request(example_request)
    print(f"Request validation: {'✅ PASSED' if is_valid else '❌ FAILED'}")
    
    if not is_valid:
        print("Validation errors:")
        for error in handler.validation_errors:
            print(f"  - {error}")
    
    # Create family configuration
    response = handler.create_family_config(example_request)
    print(f"\nConfiguration creation: {'✅ SUCCESS' if response.success else '❌ FAILED'}")
    
    if response.success:
        print(f"Family ID: {response.family_id}")
        print(f"Family Name: {response.family_name}")
        print(f"Message: {response.message}")
    else:
        print(f"Error: {response.message}")
        if response.errors:
            print("Errors:")
            for error in response.errors:
                print(f"  - {error}")
    
    print("\nSetupWizard Handler test completed!")
