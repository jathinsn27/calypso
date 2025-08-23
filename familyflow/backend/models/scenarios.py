"""
Scenario Models

Data structures for representing different coordination scenarios and their results.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from datetime import datetime
from enum import Enum


class ScenarioType(str, Enum):
    """Types of coordination scenarios."""
    SINGLE_CANCELLATION = "single_cancellation"
    MULTI_CHILD = "multi_child"
    CRISIS_MANAGEMENT = "crisis_management"


class ScenarioComplexity(str, Enum):
    """Complexity levels for scenarios."""
    BASIC = "Basic"
    MODERATE = "Moderate"
    COMPLEX = "Complex"


class ScenarioStatus(str, Enum):
    """Status of scenario execution."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class ScenarioSetup:
    """Configuration and setup data for a scenario."""
    
    scenario_type: ScenarioType
    child_indices: List[int] = field(default_factory=list)
    activity_indices: List[int] = field(default_factory=list)
    crisis_type: Optional[str] = None
    additional_params: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        """Validate scenario setup data."""
        if not self.scenario_type:
            raise ValueError("Scenario type is required")


@dataclass
class ScenarioResult:
    """Result of executing a scenario."""
    
    scenario_name: str
    complexity: ScenarioComplexity
    status: ScenarioStatus
    setup: ScenarioSetup
    result: Dict[str, Any] = field(default_factory=dict)
    messages: Dict[str, str] = field(default_factory=dict)
    error: Optional[str] = None
    execution_time: Optional[float] = None
    timestamp: datetime = field(default_factory=datetime.now)
    
    def is_successful(self) -> bool:
        """Check if scenario executed successfully."""
        return self.status == ScenarioStatus.COMPLETED and not self.error
    
    def get_summary(self) -> Dict[str, Any]:
        """Get a summary of the scenario result."""
        return {
            "scenario_name": self.scenario_name,
            "complexity": self.complexity,
            "status": self.status,
            "success": self.is_successful(),
            "error": self.error,
            "execution_time": self.execution_time,
            "timestamp": self.timestamp.isoformat()
        }


@dataclass
class Scenario:
    """Complete scenario definition with setup and execution logic."""
    
    name: str
    description: str
    complexity: ScenarioComplexity
    week: str  # e.g., "1-2", "3-4", "5-6"
    setup: ScenarioSetup
    scenario_id: str = field(init=False)
    
    def __post_init__(self):
        """Generate scenario ID and validate data."""
        if not self.name or not self.description:
            raise ValueError("Scenario name and description are required")
        
        # Generate unique scenario ID
        self.scenario_id = f"scenario_{self.week.replace('-', '_')}_{self.complexity.lower()}"
    
    def validate_setup(self, family) -> bool:
        """Validate that the family configuration supports this scenario."""
        if self.setup.scenario_type == ScenarioType.SINGLE_CANCELLATION:
            # Need at least one child with activities
            return len(family.children) > 0 and any(child.activities for child in family.children)
        
        elif self.setup.scenario_type == ScenarioType.MULTI_CHILD:
            # Need at least two children with activities
            return len(family.children) >= 2 and all(child.activities for child in family.children[:2])
        
        elif self.setup.scenario_type == ScenarioType.CRISIS_MANAGEMENT:
            # Need at least two parents
            return len(family.parents) >= 2
        
        return True
    
    def get_requirements(self) -> List[str]:
        """Get list of requirements for this scenario."""
        requirements = []
        
        if self.setup.scenario_type == ScenarioType.SINGLE_CANCELLATION:
            requirements.extend([
                "At least 1 child",
                "At least 1 activity scheduled"
            ])
        
        elif self.setup.scenario_type == ScenarioType.MULTI_CHILD:
            requirements.extend([
                "At least 2 children",
                "Activities scheduled for multiple children"
            ])
        
        elif self.setup.scenario_type == ScenarioType.CRISIS_MANAGEMENT:
            requirements.extend([
                "At least 2 parents",
                "Different parent availability levels"
            ])
        
        return requirements


@dataclass
class ProgressiveScenarioSet:
    """Collection of scenarios for progressive development."""
    
    scenarios: List[Scenario]
    family_id: str
    created_date: datetime = field(default_factory=datetime.now)
    
    def __post_init__(self):
        """Validate scenario set."""
        if not self.scenarios:
            raise ValueError("At least one scenario is required")
        
        if not self.family_id:
            raise ValueError("Family ID is required")
    
    def get_scenario_by_week(self, week: str) -> Optional[Scenario]:
        """Get scenario for a specific week."""
        for scenario in self.scenarios:
            if scenario.week == week:
                return scenario
        return None
    
    def get_scenarios_by_complexity(self, complexity: ScenarioComplexity) -> List[Scenario]:
        """Get all scenarios of a specific complexity level."""
        return [s for s in self.scenarios if s.complexity == complexity]
    
    def get_next_scenario(self, current_week: str) -> Optional[Scenario]:
        """Get the next scenario in the progression."""
        week_order = ["1-2", "3-4", "5-6"]
        try:
            current_index = week_order.index(current_week)
            if current_index + 1 < len(week_order):
                return self.get_scenario_by_week(week_order[current_index + 1])
        except ValueError:
            pass
        return None
    
    def get_progression_summary(self) -> Dict[str, Any]:
        """Get a summary of the progressive development path."""
        return {
            "total_scenarios": len(self.scenarios),
            "complexity_distribution": {
                complexity.value: len(self.get_scenarios_by_complexity(complexity))
                for complexity in ScenarioComplexity
            },
            "week_progression": [s.week for s in self.scenarios],
            "estimated_duration": f"{len(self.scenarios) * 2} weeks"
        }
