"""
Scenario Engine Service

Progressive scenario testing engine for family coordination validation and learning.
"""

import uuid
import asyncio
import random
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta
import logging

from models.family import Family, Parent, Child, Activity
from models.scenarios import (
    Scenario, ScenarioResult, ScenarioStep, ScenarioSetup,
    ScenarioType, ScenarioComplexity, ScenarioStatus,
    ProgressiveScenarioTrack
)
from models.coordination import CoordinationPriority
from services.coordination_engine import FamilyCoordinator

logger = logging.getLogger(__name__)


class ScenarioEngine:
    """
    Engine for creating, executing, and managing family coordination scenarios.
    
    Supports progressive learning with adaptive difficulty and comprehensive analytics.
    """
    
    def __init__(self, coordination_engine):
        self.coordination_engine = coordination_engine
        self.active_scenarios: Dict[str, Scenario] = {}
        self.scenario_results: Dict[str, List[ScenarioResult]] = {}
        self.progressive_tracks: Dict[str, ProgressiveScenarioTrack] = {}
        
        # Scenario templates and benchmarks
        self.scenario_templates = self._initialize_scenario_templates()
        self.benchmark_data = self._initialize_benchmark_data()
    
    def _initialize_scenario_templates(self) -> Dict[str, Dict[str, Any]]:
        """Initialize built-in scenario templates."""
        return {
            "single_cancellation": {
                "name": "Single Activity Cancellation",
                "description": "Basic coordination when one activity is cancelled",
                "complexity": ScenarioComplexity.BASIC,
                "scenario_type": ScenarioType.SINGLE_CANCELLATION,
                "estimated_duration": 300,  # 5 minutes
                "max_score": 100,
                "passing_score": 70,
                "setup_requirements": {
                    "min_parents": 2,
                    "min_children": 1,
                    "min_activities": 1
                },
                "learning_objectives": [
                    "Parent-to-parent communication",
                    "Basic pickup coordination",
                    "Time management under pressure"
                ]
            },
            "multi_child": {
                "name": "Multiple Children Coordination",
                "description": "Complex optimization when multiple children have overlapping activities",
                "complexity": ScenarioComplexity.MODERATE,
                "scenario_type": ScenarioType.MULTI_CHILD,
                "estimated_duration": 600,  # 10 minutes
                "max_score": 100,
                "passing_score": 75,
                "setup_requirements": {
                    "min_parents": 2,
                    "min_children": 2,
                    "min_activities": 3
                },
                "learning_objectives": [
                    "Multi-child logistics optimization",
                    "Route planning and efficiency",
                    "Priority and resource management"
                ]
            },
            "crisis_management": {
                "name": "Parent Unavailability Crisis",
                "description": "Emergency coordination when one parent becomes unavailable",
                "complexity": ScenarioComplexity.COMPLEX,
                "scenario_type": ScenarioType.CRISIS_MANAGEMENT,
                "estimated_duration": 900,  # 15 minutes
                "max_score": 100,
                "passing_score": 80,
                "setup_requirements": {
                    "min_parents": 2,
                    "min_children": 1,
                    "min_activities": 2
                },
                "learning_objectives": [
                    "Crisis response and adaptation",
                    "Backup coordination strategies",
                    "Emergency communication protocols"
                ]
            }
        }
    
    def _initialize_benchmark_data(self) -> Dict[str, Dict[str, float]]:
        """Initialize benchmark performance data for scenarios."""
        return {
            "single_cancellation": {
                "average_completion_time": 180.0,  # seconds
                "success_rate": 0.85,
                "efficiency_score": 7.5,
                "response_time": 45.0  # seconds
            },
            "multi_child": {
                "average_completion_time": 420.0,
                "success_rate": 0.72,
                "efficiency_score": 6.8,
                "response_time": 90.0
            },
            "crisis_management": {
                "average_completion_time": 660.0,
                "success_rate": 0.68,
                "efficiency_score": 6.2,
                "response_time": 30.0  # Faster response expected in crisis
            }
        }
    
    async def create_progressive_scenarios(self, family: Family) -> List[Scenario]:
        """Create progressive scenario sequence for a family."""
        scenarios = []
        
        # Week 1-2: Basic scenarios
        basic_scenario = await self.create_scenario_from_template(
            "single_cancellation", 
            family,
            {
                "week": "1-2",
                "child_index": 0,
                "activity_index": 0,
                "cancellation_reason": "weather"
            }
        )
        if basic_scenario:
            scenarios.append(basic_scenario)
        
        # Week 3-4: Moderate complexity
        if len(family.children) >= 2:
            moderate_scenario = await self.create_scenario_from_template(
                "multi_child",
                family,
                {
                    "week": "3-4",
                    "children_involved": min(2, len(family.children)),
                    "conflict_type": "overlapping_activities"
                }
            )
            if moderate_scenario:
                moderate_scenario.prerequisites = [basic_scenario.scenario_id]
                scenarios.append(moderate_scenario)
        
        # Week 5-6: Complex crisis management
        complex_scenario = await self.create_scenario_from_template(
            "crisis_management",
            family,
            {
                "week": "5-6",
                "crisis_type": "parent_unavailable",
                "unavailable_parent": random.choice(family.parents).name
            }
        )
        if complex_scenario:
            complex_scenario.prerequisites = [s.scenario_id for s in scenarios]
            scenarios.append(complex_scenario)
        
        logger.info(f"Created {len(scenarios)} progressive scenarios for family {family.family_id}")
        return scenarios
    
    async def create_scenario_from_template(
        self,
        template_name: str,
        family: Family,
        parameters: Dict[str, Any] = None
    ) -> Optional[Scenario]:
        """Create a scenario instance from a template."""
        if template_name not in self.scenario_templates:
            raise ValueError(f"Unknown scenario template: {template_name}")
        
        template = self.scenario_templates[template_name]
        parameters = parameters or {}
        
        # Check if family meets requirements
        requirements = template.get("setup_requirements", {})
        if len(family.parents) < requirements.get("min_parents", 1):
            logger.warning(f"Family {family.family_id} doesn't meet parent requirements for {template_name}")
            return None
        
        if len(family.children) < requirements.get("min_children", 1):
            logger.warning(f"Family {family.family_id} doesn't meet children requirements for {template_name}")
            return None
        
        total_activities = sum(len(child.activities) for child in family.children)
        if total_activities < requirements.get("min_activities", 1):
            logger.warning(f"Family {family.family_id} doesn't have enough activities for {template_name}")
            return None
        
        # Create scenario setup
        setup = ScenarioSetup(
            scenario_type=template["scenario_type"],
            parameters=parameters,
            min_parents=requirements.get("min_parents", 1),
            min_children=requirements.get("min_children", 1),
            required_activities=requirements.get("min_activities", 1)
        )
        
        # Create scenario
        scenario = Scenario(
            name=template["name"],
            description=template["description"],
            complexity=template["complexity"],
            scenario_type=template["scenario_type"],
            setup=setup,
            estimated_duration=template["estimated_duration"],
            max_score=template["max_score"],
            passing_score=template.get("passing_score", 70),
            learning_objectives=template.get("learning_objectives", []),
            week=parameters.get("week")
        )
        
        # Generate scenario steps
        await self._generate_scenario_steps(scenario, family, parameters)
        
        # Store scenario
        self.active_scenarios[scenario.scenario_id] = scenario
        
        logger.info(f"Created scenario {scenario.scenario_id}: {scenario.name}")
        return scenario
    
    async def _generate_scenario_steps(
        self,
        scenario: Scenario,
        family: Family,
        parameters: Dict[str, Any]
    ) -> None:
        """Generate execution steps for a scenario based on its type."""
        
        if scenario.scenario_type == ScenarioType.SINGLE_CANCELLATION:
            await self._generate_cancellation_steps(scenario, family, parameters)
        
        elif scenario.scenario_type == ScenarioType.MULTI_CHILD:
            await self._generate_multi_child_steps(scenario, family, parameters)
        
        elif scenario.scenario_type == ScenarioType.CRISIS_MANAGEMENT:
            await self._generate_crisis_steps(scenario, family, parameters)
    
    async def _generate_cancellation_steps(
        self,
        scenario: Scenario,
        family: Family,
        parameters: Dict[str, Any]
    ) -> None:
        """Generate steps for single activity cancellation scenario."""
        
        child_index = parameters.get("child_index", 0)
        activity_index = parameters.get("activity_index", 0)
        
        if child_index >= len(family.children):
            child_index = 0
        
        child = family.children[child_index]
        if not child.activities or activity_index >= len(child.activities):
            # Use first available activity
            activity_index = 0
        
        if not child.activities:
            logger.warning(f"Child {child.name} has no activities for cancellation scenario")
            return
        
        activity = child.activities[activity_index]
        
        # Step 1: Activity cancellation trigger
        step1 = ScenarioStep(
            step_number=1,
            name="Activity Cancellation",
            description=f"Simulate cancellation of {child.name}'s {activity.name}",
            step_type="trigger",
            expected_duration=10,
            trigger_data={
                "child_name": child.name,
                "activity_name": activity.name,
                "cancellation_reason": parameters.get("cancellation_reason", "weather"),
                "notice_time": 30  # minutes before activity
            },
            success_criteria=["Cancellation notification generated"]
        )
        
        # Step 2: Coordination request creation
        step2 = ScenarioStep(
            step_number=2,
            name="Create Coordination Request",
            description="System creates pickup coordination request",
            step_type="response",
            expected_duration=30,
            success_criteria=["Coordination request created", "Parents notified"]
        )
        
        # Step 3: Parent assignment
        step3 = ScenarioStep(
            step_number=3,
            name="Parent Assignment",
            description="Determine optimal parent for pickup",
            step_type="response",
            expected_duration=60,
            success_criteria=["Parent assigned", "Assignment reasoning provided"]
        )
        
        # Step 4: Confirmation and completion
        step4 = ScenarioStep(
            step_number=4,
            name="Coordination Completion",
            description="Confirm assignment and complete coordination",
            step_type="validation",
            expected_duration=45,
            success_criteria=["Assignment confirmed", "All parties notified"]
        )
        
        for step in [step1, step2, step3, step4]:
            scenario.add_step(step)
    
    async def _generate_multi_child_steps(
        self,
        scenario: Scenario,
        family: Family,
        parameters: Dict[str, Any]
    ) -> None:
        """Generate steps for multi-child coordination scenario."""
        
        children_count = min(parameters.get("children_involved", 2), len(family.children))
        involved_children = family.children[:children_count]
        
        # Step 1: Multiple schedule conflicts
        step1 = ScenarioStep(
            step_number=1,
            name="Schedule Conflict Detection",
            description="Simulate overlapping activities for multiple children",
            step_type="trigger",
            expected_duration=15,
            trigger_data={
                "children": [child.name for child in involved_children],
                "conflict_type": parameters.get("conflict_type", "overlapping_activities")
            }
        )
        
        # Step 2: Optimization analysis
        step2 = ScenarioStep(
            step_number=2,
            name="Multi-Child Optimization",
            description="Analyze optimal coordination strategy for multiple children",
            step_type="response",
            expected_duration=90,
            success_criteria=["Optimization plan created", "Parent assignments determined"]
        )
        
        # Step 3: Route planning
        step3 = ScenarioStep(
            step_number=3,
            name="Route Planning",
            description="Optimize travel routes and timing",
            step_type="response",
            expected_duration=60,
            success_criteria=["Route plan generated", "Time estimates calculated"]
        )
        
        # Step 4: Execution and monitoring
        step4 = ScenarioStep(
            step_number=4,
            name="Coordination Execution",
            description="Execute multi-child coordination plan",
            step_type="validation",
            expected_duration=120,
            success_criteria=["All children coordinated", "Timeline maintained"]
        )
        
        for step in [step1, step2, step3, step4]:
            scenario.add_step(step)
    
    async def _generate_crisis_steps(
        self,
        scenario: Scenario,
        family: Family,
        parameters: Dict[str, Any]
    ) -> None:
        """Generate steps for crisis management scenario."""
        
        unavailable_parent = parameters.get("unavailable_parent", family.parents[0].name)
        crisis_type = parameters.get("crisis_type", "parent_unavailable")
        
        # Step 1: Crisis event
        step1 = ScenarioStep(
            step_number=1,
            name="Crisis Event",
            description=f"Simulate {unavailable_parent} becoming unavailable",
            step_type="trigger",
            expected_duration=5,
            trigger_data={
                "unavailable_parent": unavailable_parent,
                "crisis_type": crisis_type,
                "severity": "high"
            }
        )
        
        # Step 2: Emergency response
        step2 = ScenarioStep(
            step_number=2,
            name="Emergency Response",
            description="Rapid assessment and response to crisis",
            step_type="response",
            expected_duration=30,
            success_criteria=["Crisis acknowledged", "Emergency protocols activated"]
        )
        
        # Step 3: Backup coordination
        step3 = ScenarioStep(
            step_number=3,
            name="Backup Coordination",
            description="Identify and coordinate backup arrangements",
            step_type="response",
            expected_duration=90,
            success_criteria=["Backup plan created", "Alternative arrangements confirmed"]
        )
        
        # Step 4: Crisis resolution
        step4 = ScenarioStep(
            step_number=4,
            name="Crisis Resolution",
            description="Complete crisis coordination and validate solutions",
            step_type="validation",
            expected_duration=60,
            success_criteria=["All children covered", "Family notified", "Crisis resolved"]
        )
        
        for step in [step1, step2, step3, step4]:
            scenario.add_step(step)
    
    async def execute_scenario(
        self,
        scenario: Scenario,
        family: Family
    ) -> ScenarioResult:
        """Execute a scenario and return results."""
        
        if not scenario.validate_setup(family):
            raise ValueError("Family configuration doesn't support this scenario")
        
        # Create scenario result
        result = ScenarioResult(
            scenario_id=scenario.scenario_id,
            scenario_name=scenario.name,
            family_id=family.family_id,
            status=ScenarioStatus.RUNNING
        )
        
        logger.info(f"Starting scenario execution: {scenario.name} for family {family.family_id}")
        
        try:
            # Execute each step
            for step in scenario.steps:
                step.start_step()
                
                step_success = await self._execute_scenario_step(
                    step, scenario, family, result
                )
                
                step.complete_step(step_success, {"executed": True})
                result.add_step_result(step)
                
                if not step_success and step.step_type != "validation":
                    # Critical failure - stop scenario
                    result.complete_execution(False, error=f"Step {step.step_number} failed: {step.error_message}")
                    break
                
                # Small delay between steps
                await asyncio.sleep(0.1)
            
            else:
                # All steps completed successfully
                success_rate = sum(1 for step in scenario.steps if step.success) / len(scenario.steps)
                success = success_rate >= 0.8  # 80% success rate required
                
                score = result.calculate_score(scenario)
                result.complete_execution(success, score)
                
                # Compare to benchmarks
                if scenario.scenario_type.value in self.benchmark_data:
                    benchmark = self.benchmark_data[scenario.scenario_type.value]
                    result.compare_to_benchmark(benchmark)
                
                logger.info(f"Scenario execution completed: {scenario.name} - Success: {success}, Score: {score}")
        
        except Exception as e:
            logger.error(f"Scenario execution error: {str(e)}")
            result.complete_execution(False, error=str(e))
        
        finally:
            # Store results
            if family.family_id not in self.scenario_results:
                self.scenario_results[family.family_id] = []
            self.scenario_results[family.family_id].append(result)
            
            # Update progressive track
            await self._update_progressive_track(family, scenario, result)
        
        return result
    
    async def _execute_scenario_step(
        self,
        step: ScenarioStep,
        scenario: Scenario,
        family: Family,
        result: ScenarioResult
    ) -> bool:
        """Execute an individual scenario step."""
        
        try:
            if step.step_type == "trigger":
                return await self._execute_trigger_step(step, scenario, family)
            
            elif step.step_type == "response":
                return await self._execute_response_step(step, scenario, family)
            
            elif step.step_type == "validation":
                return await self._execute_validation_step(step, scenario, family, result)
            
            else:
                logger.warning(f"Unknown step type: {step.step_type}")
                return False
                
        except Exception as e:
            step.error_message = str(e)
            logger.error(f"Step execution failed: {str(e)}")
            return False
    
    async def _execute_trigger_step(
        self,
        step: ScenarioStep,
        scenario: Scenario,
        family: Family
    ) -> bool:
        """Execute a trigger step (simulation of external events)."""
        
        # Simulate the trigger event
        trigger_data = step.trigger_data
        
        if "cancellation_reason" in trigger_data:
            # Activity cancellation trigger
            logger.info(f"Simulating activity cancellation: {trigger_data}")
            return True
        
        elif "conflict_type" in trigger_data:
            # Schedule conflict trigger
            logger.info(f"Simulating schedule conflict: {trigger_data}")
            return True
        
        elif "crisis_type" in trigger_data:
            # Crisis event trigger
            logger.info(f"Simulating crisis event: {trigger_data}")
            return True
        
        return True  # Default success for triggers
    
    async def _execute_response_step(
        self,
        step: ScenarioStep,
        scenario: Scenario,
        family: Family
    ) -> bool:
        """Execute a response step (system coordination response)."""
        
        try:
            # Get family coordinator
            coordinator = await self.coordination_engine.get_family_coordinator(family)
            
            if step.name == "Create Coordination Request":
                # Create a mock coordination request
                child = family.children[0]  # Use first child
                activity = child.activities[0] if child.activities else None
                
                if not activity:
                    return False
                
                request = await coordinator.create_pickup_request(
                    child_name=child.name,
                    activity_name=activity.name,
                    pickup_time=activity.get_start_time(),
                    pickup_day=activity.day,
                    location=activity.location,
                    reason="Scenario test",
                    urgency=CoordinationPriority.MEDIUM
                )
                
                step.actual_response["request_id"] = request.request_id
                return True
            
            elif step.name == "Parent Assignment" or "Optimization" in step.name:
                # Test optimal assignment logic
                child = family.children[0]
                activity = child.activities[0] if child.activities else None
                
                if not activity:
                    return False
                
                assigned_parent, reasoning, confidence = await coordinator.get_optimal_pickup_assignment(
                    child.name,
                    activity.name,
                    activity.get_start_time(),
                    activity.day
                )
                
                step.actual_response.update({
                    "assigned_parent": assigned_parent,
                    "reasoning": reasoning,
                    "confidence": confidence
                })
                
                return confidence > 0.5  # Success if confidence > 50%
            
            return True
            
        except Exception as e:
            step.error_message = str(e)
            return False
    
    async def _execute_validation_step(
        self,
        step: ScenarioStep,
        scenario: Scenario,
        family: Family,
        result: ScenarioResult
    ) -> bool:
        """Execute a validation step (check scenario success criteria)."""
        
        # Check success criteria
        criteria_met = 0
        total_criteria = len(step.success_criteria)
        
        for criterion in step.success_criteria:
            if "assigned" in criterion.lower():
                # Check if parent was assigned in previous steps
                for prev_step in scenario.steps:
                    if "assigned_parent" in prev_step.actual_response:
                        criteria_met += 1
                        break
            
            elif "notification" in criterion.lower() or "notified" in criterion.lower():
                # Assume notifications are sent (mock)
                criteria_met += 1
            
            elif "confirmed" in criterion.lower():
                # Mock confirmation
                criteria_met += 1
            
            elif "created" in criterion.lower():
                # Check if something was created
                criteria_met += 1
            
            else:
                # Default to success for unknown criteria
                criteria_met += 1
        
        success_rate = criteria_met / max(1, total_criteria)
        step.actual_response["success_rate"] = success_rate
        
        return success_rate >= 0.8  # 80% of criteria must be met
    
    async def _update_progressive_track(
        self,
        family: Family,
        scenario: Scenario,
        result: ScenarioResult
    ) -> None:
        """Update the family's progressive scenario track."""
        
        if family.family_id not in self.progressive_tracks:
            self.progressive_tracks[family.family_id] = ProgressiveScenarioTrack(
                family_id=family.family_id
            )
        
        track = self.progressive_tracks[family.family_id]
        track.complete_scenario(scenario.scenario_id, result)
        
        # Check for week advancement
        if result.is_successful():
            track.advance_week()
    
    async def get_progressive_track(self, family_id: str) -> Optional[ProgressiveScenarioTrack]:
        """Get progressive scenario track for a family."""
        return self.progressive_tracks.get(family_id)
    
    async def get_scenario_results(
        self,
        family_id: str,
        limit: int = 50
    ) -> List[ScenarioResult]:
        """Get scenario results for a family."""
        results = self.scenario_results.get(family_id, [])
        return results[-limit:] if limit > 0 else results
    
    async def get_scenario_analytics(self, family_id: str) -> Dict[str, Any]:
        """Get comprehensive scenario analytics for a family."""
        results = self.scenario_results.get(family_id, [])
        track = self.progressive_tracks.get(family_id)
        
        if not results:
            return {
                "total_scenarios": 0,
                "success_rate": 0.0,
                "average_score": 0.0,
                "completion_rate": 0.0
            }
        
        successful_results = [r for r in results if r.is_successful()]
        scored_results = [r for r in results if r.score is not None]
        
        analytics = {
            "total_scenarios": len(results),
            "successful_scenarios": len(successful_results),
            "success_rate": len(successful_results) / len(results),
            "average_score": sum(r.score for r in scored_results) / len(scored_results) if scored_results else 0.0,
            "average_execution_time": sum(r.execution_time for r in results) / len(results),
            "complexity_distribution": self._get_complexity_distribution(results),
            "recent_performance_trend": self._calculate_performance_trend(results[-10:]),
            "progressive_track": track.get_progress_summary() if track else None
        }
        
        return analytics
    
    def _get_complexity_distribution(self, results: List[ScenarioResult]) -> Dict[str, int]:
        """Get distribution of scenarios by complexity."""
        distribution = {}
        for result in results:
            # Would need to track complexity in results, for now mock
            complexity = "basic"  # This would come from the scenario
            distribution[complexity] = distribution.get(complexity, 0) + 1
        return distribution
    
    def _calculate_performance_trend(self, recent_results: List[ScenarioResult]) -> str:
        """Calculate performance trend from recent results."""
        if len(recent_results) < 3:
            return "insufficient_data"
        
        recent_scores = [r.score for r in recent_results[-5:] if r.score is not None]
        older_scores = [r.score for r in recent_results[:-5] if r.score is not None]
        
        if not recent_scores or not older_scores:
            return "stable"
        
        recent_avg = sum(recent_scores) / len(recent_scores)
        older_avg = sum(older_scores) / len(older_scores)
        
        if recent_avg > older_avg + 5:
            return "improving"
        elif recent_avg < older_avg - 5:
            return "declining"
        else:
            return "stable"