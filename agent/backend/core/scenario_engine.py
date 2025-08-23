"""
Scenario Engine

Executes different coordination scenarios for testing and development purposes.
"""

import time
from typing import Dict, List, Any, Optional
from datetime import datetime

from ..models.family import Family
from ..models.scenarios import (
    Scenario, ScenarioSetup, ScenarioResult, ScenarioStatus,
    ScenarioType, ScenarioComplexity
)
from ..models.coordination import CoordinationType, CoordinationPriority
from .coordinator import FamilyCoordinator


class ScenarioEngine:
    """
    Engine for executing coordination scenarios.
    
    Handles:
    - Single activity cancellation scenarios
    - Multi-child coordination scenarios
    - Crisis management scenarios
    - Progressive development testing
    """
    
    def __init__(self, family: Family):
        """Initialize scenario engine with family configuration."""
        self.family = family
        self.coordinator = FamilyCoordinator(family)
        self.scenario_results: List[ScenarioResult] = []
    
    def create_progressive_scenarios(self) -> List[Scenario]:
        """
        Create progressive development scenarios based on family configuration.
        
        Returns:
            List of scenarios for progressive development
        """
        scenarios = []
        
        # Scenario 1: Single Activity Cancellation (Basic)
        scenario1 = Scenario(
            name="Single Activity Cancellation",
            description="Basic coordination between two parents when one activity is cancelled",
            complexity=ScenarioComplexity.BASIC,
            week="1-2",
            setup=ScenarioSetup(
                scenario_type=ScenarioType.SINGLE_CANCELLATION,
                child_indices=[0],
                activity_indices=[0],
                crisis_type="weather_cancellation"
            )
        )
        scenarios.append(scenario1)
        
        # Scenario 2: Multiple Children Coordination (Moderate)
        if len(self.family.children) >= 2:
            scenario2 = Scenario(
                name="Multiple Children Coordination",
                description="Complex optimization when multiple children have overlapping activities",
                complexity=ScenarioComplexity.MODERATE,
                week="3-4",
                setup=ScenarioSetup(
                    scenario_type=ScenarioType.MULTI_CHILD,
                    child_indices=[0, 1],
                    crisis_type="schedule_conflict"
                )
            )
            scenarios.append(scenario2)
        
        # Scenario 3: Crisis Management (Complex)
        scenario3 = Scenario(
            name="Parent Unavailability Crisis",
            description="Emergency coordination when one parent becomes unavailable",
            complexity=ScenarioComplexity.COMPLEX,
            week="5-6",
            setup=ScenarioSetup(
                scenario_type=ScenarioType.CRISIS_MANAGEMENT,
                crisis_type="parent_unavailable",
                additional_params={
                    "scenarios": [
                        "parent_stuck_in_meeting",
                        "parent_car_broken",
                        "parent_emergency_work"
                    ]
                }
            )
        )
        scenarios.append(scenario3)
        
        return scenarios
    
    def execute_scenario(self, scenario: Scenario) -> ScenarioResult:
        """
        Execute a specific scenario and return the result.
        
        Args:
            scenario: Scenario to execute
            
        Returns:
            ScenarioResult with execution details
        """
        start_time = time.time()
        
        # Validate scenario can be executed with current family configuration
        if not scenario.validate_setup(self.family):
            return ScenarioResult(
                scenario_name=scenario.name,
                complexity=scenario.complexity,
                status=ScenarioStatus.FAILED,
                setup=scenario.setup,
                error="Family configuration does not support this scenario",
                execution_time=0.0
            )
        
        try:
            # Execute based on scenario type
            if scenario.setup.scenario_type == ScenarioType.SINGLE_CANCELLATION:
                result = self._execute_single_cancellation_scenario(scenario)
            elif scenario.setup.scenario_type == ScenarioType.MULTI_CHILD:
                result = self._execute_multi_child_scenario(scenario)
            elif scenario.setup.scenario_type == ScenarioType.CRISIS_MANAGEMENT:
                result = self._execute_crisis_management_scenario(scenario)
            else:
                raise ValueError(f"Unknown scenario type: {scenario.setup.scenario_type}")
            
            # Calculate execution time
            execution_time = time.time() - start_time
            
            # Update result with execution details
            result.execution_time = execution_time
            result.status = ScenarioStatus.COMPLETED
            
            # Store result
            self.scenario_results.append(result)
            
            return result
            
        except Exception as e:
            execution_time = time.time() - start_time
            return ScenarioResult(
                scenario_name=scenario.name,
                complexity=scenario.complexity,
                status=ScenarioStatus.FAILED,
                setup=scenario.setup,
                error=str(e),
                execution_time=execution_time
            )
    
    def _execute_single_cancellation_scenario(self, scenario: Scenario) -> ScenarioResult:
        """Execute single activity cancellation scenario."""
        # Get first child with activities
        child = self.family.children[0]
        if not child.activities:
            raise ValueError("No activities found for child")
        
        activity = child.activities[0]
        
        # Create pickup request
        request = self.coordinator.create_pickup_request(
            child_name=child.name,
            activity_name=activity.name,
            pickup_time=activity.time.split('-')[0] if '-' in activity.time else activity.time,
            pickup_day=activity.day,
            location=activity.location,
            reason="cancelled due to weather",
            urgency=CoordinationPriority.MEDIUM
        )
        
        # Get optimal pickup assignment
        assigned_parent, reasoning = self.coordinator.get_optimal_pickup_assignment(
            child_name=child.name,
            activity_name=activity.name,
            pickup_time=activity.time.split('-')[0] if '-' in activity.time else activity.time,
            pickup_day=activity.day
        )
        
        # Process coordination request
        result = self.coordinator.process_coordination_request(
            request_id=request.request_id,
            assigned_parent=assigned_parent,
            reasoning=reasoning,
            messages={
                assigned_parent: f"I'll pick up {child.name} from {activity.name} at {activity.time}.",
                "Coordinator": f"Pickup assigned to {assigned_parent} based on availability."
            }
        )
        
        return ScenarioResult(
            scenario_name=scenario.name,
            complexity=scenario.complexity,
            status=ScenarioStatus.COMPLETED,
            setup=scenario.setup,
            result={
                "assigned_parent": assigned_parent,
                "reasoning": reasoning,
                "coordination_time": result.coordination_time,
                "efficiency_score": result.get_efficiency_score()
            },
            messages=result.messages
        )
    
    def _execute_multi_child_scenario(self, scenario: Scenario) -> ScenarioResult:
        """Execute multi-child coordination scenario."""
        if len(self.family.children) < 2:
            raise ValueError("Need at least 2 children for multi-child scenario")
        
        child1, child2 = self.family.children[0], self.family.children[1]
        
        if not child1.activities or not child2.activities:
            raise ValueError("Both children need activities for multi-child scenario")
        
        activity1, activity2 = child1.activities[0], child2.activities[0]
        
        # Create pickup requests for both children
        request1 = self.coordinator.create_pickup_request(
            child_name=child1.name,
            activity_name=activity1.name,
            pickup_time=activity1.time.split('-')[0] if '-' in activity1.time else activity1.time,
            pickup_day=activity1.day,
            location=activity1.location,
            reason="overlapping schedule",
            urgency=CoordinationPriority.HIGH
        )
        
        request2 = self.coordinator.create_pickup_request(
            child_name=child2.name,
            activity_name=activity2.name,
            pickup_time=activity2.time.split('-')[0] if '-' in activity2.time else activity2.time,
            pickup_day=activity2.day,
            location=activity2.location,
            reason="overlapping schedule",
            urgency=CoordinationPriority.HIGH
        )
        
        # Assign parents based on availability and location optimization
        parent1, parent2 = self.family.parents[0], self.family.parents[1]
        
        # Simple strategy: divide and conquer
        result1 = self.coordinator.process_coordination_request(
            request_id=request1.request_id,
            assigned_parent=parent1.name,
            reasoning=f"Parent 1 assigned to {child1.name} for optimal route planning",
            messages={
                parent1.name: f"I'll pick up {child1.name} from {activity1.location}.",
                parent2.name: f"I'll handle {child2.name} from {activity2.location}."
            }
        )
        
        result2 = self.coordinator.process_coordination_request(
            request_id=request2.request_id,
            assigned_parent=parent2.name,
            reasoning=f"Parent 2 assigned to {child2.name} for optimal route planning",
            messages={
                parent1.name: f"I'll pick up {child1.name} from {activity1.location}.",
                parent2.name: f"I'll handle {child2.name} from {activity2.location}."
            }
        )
        
        return ScenarioResult(
            scenario_name=scenario.name,
            complexity=scenario.complexity,
            status=ScenarioStatus.COMPLETED,
            setup=scenario.setup,
            result={
                "strategy": "Divide and conquer",
                "assignments": [
                    {"parent": parent1.name, "child": child1.name, "location": activity1.location},
                    {"parent": parent2.name, "child": child2.name, "location": activity2.location}
                ],
                "coordination_times": [result1.coordination_time, result2.coordination_time]
            },
            messages={
                "Coordinator": "Both pickups coordinated efficiently using divide-and-conquer strategy."
            }
        )
    
    def _execute_crisis_management_scenario(self, scenario: Scenario) -> ScenarioResult:
        """Execute crisis management scenario."""
        # Simulate crisis: one parent becomes unavailable
        crisis_parent = self.family.parents[0]
        available_parent = self.family.parents[1]
        
        # Create emergency coordination request
        emergency_request = self.coordinator.create_pickup_request(
            child_name=self.family.children[0].name,
            activity_name=self.family.children[0].activities[0].name,
            pickup_time="16:00",
            pickup_day="tuesday",
            location="Emergency Location",
            reason="parent unavailable - emergency coordination required",
            urgency=CoordinationPriority.URGENT
        )
        
        # Process emergency request
        result = self.coordinator.process_coordination_request(
            request_id=emergency_request.request_id,
            assigned_parent=available_parent.name,
            reasoning=f"Emergency assignment: {crisis_parent.name} unavailable, {available_parent.name} must handle all pickups",
            messages={
                crisis_parent.name: "Emergency meeting running late. Can't pick up kids.",
                available_parent.name: "No problem! I'll handle all pickups today.",
                "Coordinator": "Crisis resolved. All children will be picked up safely."
            }
        )
        
        return ScenarioResult(
            scenario_name=scenario.name,
            complexity=scenario.complexity,
            status=ScenarioStatus.COMPLETED,
            setup=scenario.setup,
            result={
                "crisis_type": "parent_unavailable",
                "crisis_parent": crisis_parent.name,
                "available_parent": available_parent.name,
                "strategy": "Emergency coordination",
                "coordination_time": result.coordination_time
            },
            messages=result.messages
        )
    
    def run_all_scenarios(self) -> List[ScenarioResult]:
        """Run all progressive scenarios in sequence."""
        scenarios = self.create_progressive_scenarios()
        results = []
        
        for scenario in scenarios:
            result = self.execute_scenario(scenario)
            results.append(result)
            
            # Small delay between scenarios for realistic testing
            time.sleep(1)
        
        return results
    
    def get_scenario_summary(self) -> Dict[str, Any]:
        """Get summary of all executed scenarios."""
        if not self.scenario_results:
            return {"message": "No scenarios executed yet"}
        
        successful = [r for r in self.scenario_results if r.is_successful()]
        failed = [r for r in self.scenario_results if not r.is_successful()]
        
        return {
            "total_scenarios": len(self.scenario_results),
            "successful": len(successful),
            "failed": len(failed),
            "success_rate": len(successful) / len(self.scenario_results) * 100,
            "complexity_distribution": {
                complexity.value: len([r for r in self.scenario_results if r.complexity == complexity])
                for complexity in ScenarioComplexity
            },
            "average_execution_time": sum(r.execution_time or 0 for r in self.scenario_results) / len(self.scenario_results),
            "scenarios": [r.get_summary() for r in self.scenario_results]
        }
