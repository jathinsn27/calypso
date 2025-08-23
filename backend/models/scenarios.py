"""
Scenario Data Models

Data structures for progressive scenario testing and family coordination validation.
"""

from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any, Union
from datetime import datetime, timedelta
from enum import Enum
import uuid


class ScenarioType(str, Enum):
    """Types of coordination scenarios."""
    SINGLE_CANCELLATION = "single_cancellation"
    MULTI_CHILD = "multi_child"
    CRISIS_MANAGEMENT = "crisis_management"
    SCHEDULE_CONFLICT = "schedule_conflict"
    EMERGENCY_RESPONSE = "emergency_response"
    BACKUP_COORDINATION = "backup_coordination"
    ROUTINE_OPTIMIZATION = "routine_optimization"
    CUSTOM = "custom"


class ScenarioComplexity(str, Enum):
    """Complexity levels for scenarios."""
    BASIC = "basic"
    MODERATE = "moderate"
    COMPLEX = "complex"
    EXPERT = "expert"


class ScenarioStatus(str, Enum):
    """Status of scenario execution."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    TIMEOUT = "timeout"


class ScenarioSetup(BaseModel):
    """Configuration for scenario setup and parameters."""
    
    scenario_type: ScenarioType
    parameters: Dict[str, Any] = Field(default_factory=dict)
    
    # Family configuration requirements
    min_parents: int = 1
    min_children: int = 1
    required_activities: int = 1
    
    # Environment setup
    weather_conditions: Optional[str] = None
    traffic_conditions: Optional[str] = None
    time_of_day: Optional[str] = None
    day_of_week: Optional[str] = None
    
    # Crisis elements (for crisis scenarios)
    crisis_type: Optional[str] = None
    crisis_severity: Optional[str] = None
    available_resources: List[str] = Field(default_factory=list)
    
    def validate_setup(self, family) -> bool:
        """Validate that this scenario can run with the given family."""
        if len(family.parents) < self.min_parents:
            return False
        if len(family.children) < self.min_children:
            return False
        
        total_activities = sum(len(child.activities) for child in family.children)
        if total_activities < self.required_activities:
            return False
        
        return True


class ScenarioStep(BaseModel):
    """Individual step in scenario execution."""
    
    step_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    step_number: int
    name: str
    description: str
    step_type: str  # "trigger", "response", "validation", "measurement"
    
    # Step execution
    expected_duration: int = 30  # seconds
    timeout: int = 120  # seconds
    
    # Step parameters
    trigger_data: Dict[str, Any] = Field(default_factory=dict)
    expected_response: Dict[str, Any] = Field(default_factory=dict)
    success_criteria: List[str] = Field(default_factory=list)
    
    # Execution results
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    status: str = "pending"  # pending, running, completed, failed
    actual_response: Dict[str, Any] = Field(default_factory=dict)
    success: Optional[bool] = None
    error_message: Optional[str] = None
    
    def start_step(self) -> None:
        """Mark step as started."""
        self.started_at = datetime.now()
        self.status = "running"
    
    def complete_step(self, success: bool, response_data: Dict[str, Any] = None, error: str = None) -> None:
        """Mark step as completed."""
        self.completed_at = datetime.now()
        self.success = success
        self.status = "completed" if success else "failed"
        if response_data:
            self.actual_response = response_data
        if error:
            self.error_message = error
    
    def get_execution_time(self) -> Optional[float]:
        """Get step execution time in seconds."""
        if self.started_at and self.completed_at:
            return (self.completed_at - self.started_at).total_seconds()
        return None
    
    def is_within_timeout(self) -> bool:
        """Check if step is still within timeout period."""
        if not self.started_at:
            return True
        
        elapsed = (datetime.now() - self.started_at).total_seconds()
        return elapsed <= self.timeout


class Scenario(BaseModel):
    """
    Represents a coordination scenario for testing family logistics.
    Enhanced with progressive learning and AI analysis.
    """
    
    scenario_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    description: str
    complexity: ScenarioComplexity
    scenario_type: ScenarioType
    week: Optional[str] = None  # For progressive scenarios (e.g., "1-2")
    
    # Scenario configuration
    setup: ScenarioSetup
    steps: List[ScenarioStep] = Field(default_factory=list)
    
    # Requirements and prerequisites
    prerequisites: List[str] = Field(default_factory=list)  # Required completed scenarios
    learning_objectives: List[str] = Field(default_factory=list)
    skills_practiced: List[str] = Field(default_factory=list)
    
    # Timing and constraints
    estimated_duration: int = 300  # seconds
    max_duration: int = 600  # seconds
    cooldown_period: int = 3600  # seconds between runs
    
    # Scoring and evaluation
    max_score: int = 100
    passing_score: int = 70
    scoring_criteria: Dict[str, float] = Field(default_factory=dict)
    
    # Progressive learning
    difficulty_progression: Optional[float] = None  # 0-1 scale
    adaptive_parameters: Dict[str, Any] = Field(default_factory=dict)
    
    def validate_setup(self, family) -> bool:
        """Validate that this scenario can run with the given family."""
        return self.setup.validate_setup(family)
    
    def add_step(self, step: ScenarioStep) -> None:
        """Add a step to the scenario."""
        step.step_number = len(self.steps) + 1
        self.steps.append(step)
    
    def get_next_step(self) -> Optional[ScenarioStep]:
        """Get the next step to execute."""
        for step in self.steps:
            if step.status == "pending":
                return step
        return None
    
    def calculate_total_estimated_duration(self) -> int:
        """Calculate total estimated duration from all steps."""
        return sum(step.expected_duration for step in self.steps)


class ScenarioResult(BaseModel):
    """
    Results and metrics from scenario execution.
    Enhanced with detailed analytics and learning data.
    """
    
    result_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    scenario_id: str
    scenario_name: str
    family_id: str
    
    # Execution tracking
    status: ScenarioStatus
    started_at: datetime = Field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    execution_time: float = 0.0  # seconds
    
    # Results and scoring
    success: bool = False
    score: Optional[int] = None
    passing_grade: bool = False
    
    # Detailed results
    step_results: List[Dict[str, Any]] = Field(default_factory=list)
    metrics: Dict[str, float] = Field(default_factory=dict)
    performance_data: Dict[str, Any] = Field(default_factory=dict)
    
    # Analysis and insights
    strengths: List[str] = Field(default_factory=list)
    areas_for_improvement: List[str] = Field(default_factory=list)
    recommendations: List[str] = Field(default_factory=list)
    
    # Comparison and benchmarking
    benchmark_comparison: Optional[Dict[str, float]] = None
    previous_attempts: List[str] = Field(default_factory=list)
    improvement_over_previous: Optional[float] = None
    
    # Error handling
    error: Optional[str] = None
    error_details: Dict[str, Any] = Field(default_factory=dict)
    
    def is_successful(self) -> bool:
        """Check if scenario execution was successful."""
        return self.status == ScenarioStatus.COMPLETED and self.success
    
    def complete_execution(self, success: bool, score: int = None, error: str = None) -> None:
        """Complete scenario execution with results."""
        self.completed_at = datetime.now()
        self.execution_time = (self.completed_at - self.started_at).total_seconds()
        self.success = success
        self.status = ScenarioStatus.COMPLETED if success else ScenarioStatus.FAILED
        
        if score is not None:
            self.score = score
            self.passing_grade = score >= 70  # Default passing score
        
        if error:
            self.error = error
    
    def add_step_result(self, step: ScenarioStep) -> None:
        """Add step result to the scenario result."""
        step_result = {
            "step_id": step.step_id,
            "step_number": step.step_number,
            "name": step.name,
            "success": step.success,
            "execution_time": step.get_execution_time(),
            "expected_duration": step.expected_duration,
            "status": step.status,
            "error": step.error_message
        }
        self.step_results.append(step_result)
    
    def calculate_score(self, scenario: Scenario) -> int:
        """Calculate scenario score based on performance."""
        if not scenario.scoring_criteria:
            # Default scoring based on success and time
            base_score = 100 if self.success else 0
            
            if self.success and scenario.estimated_duration > 0:
                # Bonus for completing faster than estimated
                time_ratio = self.execution_time / scenario.estimated_duration
                if time_ratio < 1.0:
                    time_bonus = (1.0 - time_ratio) * 20  # Up to 20 bonus points
                    base_score = min(100, base_score + time_bonus)
            
            return int(base_score)
        
        # Custom scoring based on criteria
        total_score = 0
        for criterion, weight in scenario.scoring_criteria.items():
            criterion_score = self.metrics.get(criterion, 0)
            total_score += criterion_score * weight
        
        return min(scenario.max_score, int(total_score))
    
    def add_metric(self, metric_name: str, value: float) -> None:
        """Add a performance metric."""
        self.metrics[metric_name] = value
    
    def add_recommendation(self, recommendation: str) -> None:
        """Add a recommendation for improvement."""
        if recommendation not in self.recommendations:
            self.recommendations.append(recommendation)
    
    def compare_to_benchmark(self, benchmark_data: Dict[str, float]) -> None:
        """Compare results to benchmark data."""
        self.benchmark_comparison = {}
        for metric, benchmark_value in benchmark_data.items():
            if metric in self.metrics:
                actual_value = self.metrics[metric]
                improvement = ((actual_value - benchmark_value) / benchmark_value * 100) if benchmark_value > 0 else 0
                self.benchmark_comparison[metric] = improvement


class ProgressiveScenarioTrack(BaseModel):
    """
    Tracks a family's progress through progressive scenarios.
    Enhanced with adaptive learning and personalized progression.
    """
    
    track_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    family_id: str
    created_at: datetime = Field(default_factory=datetime.now)
    
    # Progression tracking
    current_week: int = 1
    completed_scenarios: List[str] = Field(default_factory=list)
    available_scenarios: List[str] = Field(default_factory=list)
    locked_scenarios: List[str] = Field(default_factory=list)
    
    # Performance tracking
    total_attempts: int = 0
    total_completions: int = 0
    average_score: Optional[float] = None
    best_score: Optional[int] = None
    
    # Learning analytics
    strengths: List[str] = Field(default_factory=list)
    challenges: List[str] = Field(default_factory=list)
    learning_velocity: Optional[float] = None  # scenarios per week
    
    # Adaptive learning
    difficulty_adjustment: float = 0.0  # -1 to +1 scale
    personalized_recommendations: List[str] = Field(default_factory=list)
    next_scenario_suggestions: List[str] = Field(default_factory=list)
    
    # Motivation and engagement
    achievement_badges: List[str] = Field(default_factory=list)
    milestone_rewards: List[str] = Field(default_factory=list)
    engagement_score: Optional[float] = None
    
    def advance_week(self) -> bool:
        """Advance to the next week if requirements are met."""
        # Check if current week scenarios are completed
        current_week_scenarios = [s for s in self.completed_scenarios if f"week_{self.current_week}" in s]
        
        if len(current_week_scenarios) > 0:  # At least one scenario completed
            self.current_week += 1
            return True
        
        return False
    
    def unlock_scenario(self, scenario_id: str) -> None:
        """Unlock a scenario for the family."""
        if scenario_id in self.locked_scenarios:
            self.locked_scenarios.remove(scenario_id)
            self.available_scenarios.append(scenario_id)
    
    def complete_scenario(self, scenario_id: str, result: ScenarioResult) -> None:
        """Mark a scenario as completed and update progress."""
        if scenario_id not in self.completed_scenarios:
            self.completed_scenarios.append(scenario_id)
        
        self.total_attempts += 1
        if result.is_successful():
            self.total_completions += 1
        
        # Update average score
        if result.score is not None:
            if self.average_score is None:
                self.average_score = float(result.score)
            else:
                # Running average
                total_scores = self.average_score * (self.total_attempts - 1) + result.score
                self.average_score = total_scores / self.total_attempts
            
            if self.best_score is None or result.score > self.best_score:
                self.best_score = result.score
        
        # Check for achievement badges
        self._check_achievements(result)
    
    def _check_achievements(self, result: ScenarioResult) -> None:
        """Check and award achievement badges."""
        # Perfect score badge
        if result.score == 100 and "perfect_score" not in self.achievement_badges:
            self.achievement_badges.append("perfect_score")
        
        # Speed demon badge (completed in less than 50% of estimated time)
        if (result.execution_time > 0 and 
            result.execution_time < 0.5 * 300 and  # Assuming 300s estimated
            "speed_demon" not in self.achievement_badges):
            self.achievement_badges.append("speed_demon")
        
        # Consistency badge (5 successful completions in a row)
        if (self.total_completions >= 5 and 
            "consistency_master" not in self.achievement_badges):
            self.achievement_badges.append("consistency_master")
        
        # Week completion badges
        week_badge = f"week_{self.current_week}_complete"
        current_week_completed = sum(1 for s in self.completed_scenarios 
                                   if f"week_{self.current_week}" in s)
        if current_week_completed >= 2 and week_badge not in self.achievement_badges:
            self.achievement_badges.append(week_badge)
    
    def get_completion_rate(self) -> float:
        """Get completion rate percentage."""
        if self.total_attempts == 0:
            return 0.0
        return (self.total_completions / self.total_attempts) * 100
    
    def get_progress_summary(self) -> Dict[str, Any]:
        """Get a summary of progress through scenarios."""
        return {
            "track_id": self.track_id,
            "family_id": self.family_id,
            "current_week": self.current_week,
            "completed_scenarios": len(self.completed_scenarios),
            "available_scenarios": len(self.available_scenarios),
            "total_attempts": self.total_attempts,
            "completion_rate": self.get_completion_rate(),
            "average_score": self.average_score,
            "best_score": self.best_score,
            "achievement_badges": len(self.achievement_badges),
            "strengths": self.strengths,
            "challenges": self.challenges
        }