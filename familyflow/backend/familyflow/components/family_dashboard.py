#!/usr/bin/env python3
"""
FamilyDashboard Backend Handler

Handles family dashboard data, statistics, and real-time updates.
"""

import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import asdict, dataclass
from pathlib import Path

from ..models.family import Family, Parent, Child, Activity
from ..config.family_config import FamilyConfigManager
from ..core.coordinator import FamilyCoordinator


@dataclass
class DashboardStats:
    """Dashboard statistics and metrics."""
    total_family_members: int
    total_activities: int
    total_scenarios: int
    avg_parent_availability: float
    today_activities: List[Dict[str, Any]]
    weekly_overview: Dict[str, int]
    recent_events: List[Dict[str, Any]]
    coordination_summary: Dict[str, Any]


@dataclass
class DashboardRequest:
    """Request for dashboard data."""
    family_id: str
    view_type: str = "overview"  # overview, schedule, coordination
    date: Optional[str] = None  # ISO date string, defaults to today


@dataclass
class DashboardResponse:
    """Response containing dashboard data."""
    success: bool
    family_id: str
    family_name: str
    stats: Optional[DashboardStats] = None
    message: str = ""
    errors: Optional[List[str]] = None


class FamilyDashboardHandler:
    """
    Backend handler for the FamilyDashboard component.
    
    Handles:
    - Dashboard statistics calculation
    - Real-time activity tracking
    - Schedule overview and coordination status
    - Performance metrics and analytics
    """
    
    def __init__(self, config_dir: str = "configs"):
        """Initialize the dashboard handler."""
        self.config_manager = FamilyConfigManager(config_dir)
        self.coordinator = None  # Will be initialized when family is loaded
    
    def get_dashboard_data(self, request: DashboardRequest) -> DashboardResponse:
        """Get comprehensive dashboard data for a family."""
        try:
            # Load family configuration
            family = self.config_manager.load_family_config(request.family_id)
            if not family:
                return DashboardResponse(
                    success=False,
                    family_id=request.family_id,
                    family_name="",
                    message="Family configuration not found",
                    errors=["Family ID not found"]
                )
            
            # Initialize coordinator if not already done
            if self.coordinator is None or self.coordinator.family.family_id != request.family_id:
                self.coordinator = FamilyCoordinator(family)
            
            # Calculate dashboard statistics
            stats = self._calculate_dashboard_stats(family, request)
            
            return DashboardResponse(
                success=True,
                family_id=family.family_id,
                family_name=family.family_name,
                stats=stats,
                message="Dashboard data retrieved successfully"
            )
            
        except Exception as e:
            return DashboardResponse(
                success=False,
                family_id=request.family_id,
                family_name="",
                message=f"Error retrieving dashboard data: {str(e)}",
                errors=[str(e)]
            )
    
    def _calculate_dashboard_stats(self, family: Family, request: DashboardRequest) -> DashboardStats:
        """Calculate comprehensive dashboard statistics."""
        # Basic counts
        total_family_members = len(family.parents) + len(family.children)
        total_activities = sum(len(child.activities) for child in family.children)
        total_scenarios = len(family.progressive_scenarios)
        
        # Parent availability
        avg_parent_availability = sum(parent.availability_score for parent in family.parents) / len(family.parents)
        
        # Today's activities
        target_date = request.date or datetime.now().strftime("%Y-%m-%d")
        today_activities = self._get_activities_for_date(family, target_date)
        
        # Weekly overview
        weekly_overview = self._get_weekly_overview(family)
        
        # Recent coordination events
        recent_events = self._get_recent_coordination_events(family)
        
        # Coordination summary
        coordination_summary = self._get_coordination_summary(family)
        
        return DashboardStats(
            total_family_members=total_family_members,
            total_activities=total_activities,
            total_scenarios=total_scenarios,
            avg_parent_availability=round(avg_parent_availability, 1),
            today_activities=today_activities,
            weekly_overview=weekly_overview,
            recent_events=recent_events,
            coordination_summary=coordination_summary
        )
    
    def _get_activities_for_date(self, family: Family, date_str: str) -> List[Dict[str, Any]]:
        """Get activities scheduled for a specific date."""
        try:
            target_date = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
            day_name = target_date.strftime("%A")  # Full day name
            
            activities = []
            for child in family.children:
                for activity in child.activities:
                    if activity.day.lower() == day_name.lower():
                        activities.append({
                            "child": child.name,
                            "name": activity.name,
                            "time": activity.time,
                            "location": activity.location,
                            "duration": activity.duration,
                            "emergency_contact": activity.emergency_contact,
                            "cancellation_probability": activity.cancellation_probability
                        })
            
            return activities
            
        except Exception:
            # If date parsing fails, return empty list
            return []
    
    def _get_weekly_overview(self, family: Family) -> Dict[str, int]:
        """Get weekly activity overview."""
        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        weekly_overview = {}
        
        for day in days:
            count = 0
            for child in family.children:
                for activity in child.activities:
                    if activity.day.lower() == day.lower():
                        count += 1
            weekly_overview[day] = count
        
        return weekly_overview
    
    def _get_recent_coordination_events(self, family: Family) -> List[Dict[str, Any]]:
        """Get recent coordination events (mock data for now)."""
        # In a real implementation, this would query the coordination database
        # For now, we'll generate mock events based on family configuration
        
        events = []
        
        # Generate mock events based on family activities
        for child in family.children:
            if child.activities:
                # Mock activity cancellation event
                events.append({
                    "id": len(events) + 1,
                    "type": "activity_cancellation",
                    "description": f"{child.name}'s {child.activities[0].name} cancelled",
                    "time": "2 hours ago",
                    "status": "resolved",
                    "child": child.name,
                    "activity": child.activities[0].name
                })
                
                # Mock schedule change event
                if len(child.activities) > 1:
                    events.append({
                        "id": len(events) + 1,
                        "type": "schedule_change",
                        "description": f"{child.name}'s {child.activities[1].name} time changed",
                        "time": "1 day ago",
                        "status": "pending",
                        "child": child.name,
                        "activity": child.activities[1].name
                    })
        
        # Sort by time (most recent first)
        events.sort(key=lambda x: x["id"], reverse=True)
        
        return events[:5]  # Return only the 5 most recent events
    
    def _get_coordination_summary(self, family: Family) -> Dict[str, Any]:
        """Get coordination system summary."""
        # Calculate coordination metrics
        total_coordination_requests = len(self._get_recent_coordination_events(family))
        resolved_requests = len([e for e in self._get_recent_coordination_events(family) if e["status"] == "resolved"])
        pending_requests = total_coordination_requests - resolved_requests
        
        # Calculate efficiency based on parent availability
        avg_availability = sum(parent.availability_score for parent in family.parents) / len(family.parents)
        efficiency_score = min(100, max(0, avg_availability * 10))  # Convert 0-10 to 0-100
        
        return {
            "total_requests": total_coordination_requests,
            "resolved_requests": resolved_requests,
            "pending_requests": pending_requests,
            "efficiency_score": round(efficiency_score, 1),
            "system_status": "active" if efficiency_score > 50 else "degraded",
            "last_update": datetime.now().isoformat()
        }
    
    def get_family_members_details(self, family_id: str) -> Dict[str, Any]:
        """Get detailed information about family members."""
        family = self.config_manager.load_family_config(family_id)
        if not family:
            return {}
        
        members_details = {
            "parents": [],
            "children": []
        }
        
        # Parent details
        for parent in family.parents:
            members_details["parents"].append({
                "name": parent.name,
                "work_schedule": parent.work_schedule.value,
                "pickup_preference": parent.pickup_preference.value,
                "work_location": parent.work_location,
                "availability_score": parent.availability_score,
                "status": self._get_parent_status(parent)
            })
        
        # Child details
        for child in family.children:
            members_details["children"].append({
                "name": child.name,
                "age": child.age,
                "activities_count": len(child.activities),
                "preferred_pickup_parent": child.preferred_pickup_parent,
                "special_needs": child.special_needs,
                "emergency_contact": child.emergency_contact,
                "status": self._get_child_status(child)
            })
        
        return members_details
    
    def _get_parent_status(self, parent: Parent) -> str:
        """Get current status of a parent."""
        # Mock status based on availability score
        if parent.availability_score >= 8:
            return "highly_available"
        elif parent.availability_score >= 6:
            return "available"
        elif parent.availability_score >= 4:
            return "limited_availability"
        else:
            return "unavailable"
    
    def _get_child_status(self, child: Child) -> str:
        """Get current status of a child."""
        # Mock status based on activities
        if not child.activities:
            return "no_activities"
        elif len(child.activities) <= 2:
            return "light_schedule"
        elif len(child.activities) <= 4:
            return "moderate_schedule"
        else:
            return "busy_schedule"
    
    def get_schedule_data(self, family_id: str, date_range: Optional[Tuple[str, str]] = None) -> Dict[str, Any]:
        """Get schedule data for a specific date range."""
        family = self.config_manager.load_family_config(family_id)
        if not family:
            return {}
        
        # Default to current week if no range specified
        if not date_range:
            today = datetime.now()
            start_date = today - timedelta(days=today.weekday())
            end_date = start_date + timedelta(days=6)
            date_range = (start_date.strftime("%Y-%m-%d"), end_date.strftime("%Y-%m-%d"))
        
        schedule_data = {
            "date_range": date_range,
            "daily_schedules": {},
            "conflicts": [],
            "optimization_suggestions": []
        }
        
        # Generate daily schedules
        start_date = datetime.fromisoformat(date_range[0])
        for i in range(7):
            current_date = start_date + timedelta(days=i)
            day_name = current_date.strftime("%A")
            
            day_activities = []
            for child in family.children:
                for activity in child.activities:
                    if activity.day.lower() == day_name.lower():
                        day_activities.append({
                            "child": child.name,
                            "name": activity.name,
                            "time": activity.time,
                            "location": activity.location,
                            "duration": activity.duration,
                            "assigned_parent": self._get_assigned_parent(family, child, activity)
                        })
            
            schedule_data["daily_schedules"][day_name] = day_activities
        
        # Detect conflicts
        schedule_data["conflicts"] = self._detect_schedule_conflicts(family)
        
        # Generate optimization suggestions
        schedule_data["optimization_suggestions"] = self._generate_optimization_suggestions(family)
        
        return schedule_data
    
    def _get_assigned_parent(self, family: Family, child: Child, activity: Activity) -> str:
        """Get the parent assigned to pick up a child for an activity."""
        # Simple assignment logic - prefer child's preferred parent if available
        if child.preferred_pickup_parent:
            for parent in family.parents:
                if parent.name == child.preferred_pickup_parent and parent.availability_score >= 6:
                    return parent.name
        
        # Otherwise, assign to most available parent
        available_parents = [p for p in family.parents if p.availability_score >= 5]
        if available_parents:
            return max(available_parents, key=lambda p: p.availability_score).name
        
        return "Unassigned"
    
    def _detect_schedule_conflicts(self, family: Family) -> List[Dict[str, Any]]:
        """Detect scheduling conflicts in the family."""
        conflicts = []
        
        # Check for overlapping activities for the same child
        for child in family.children:
            activities = child.activities
            for i, activity1 in enumerate(activities):
                for j, activity2 in enumerate(activities[i+1:], i+1):
                    if activity1.day == activity2.day:
                        # Simple time conflict detection (in real app, would parse actual times)
                        if activity1.time == activity2.time:
                            conflicts.append({
                                "type": "time_conflict",
                                "child": child.name,
                                "activities": [activity1.name, activity2.name],
                                "day": activity1.day,
                                "time": activity1.time,
                                "severity": "high"
                            })
        
        # Check for parent availability conflicts
        for parent in family.parents:
            if parent.availability_score < 4:
                conflicts.append({
                    "type": "parent_unavailable",
                    "parent": parent.name,
                    "availability_score": parent.availability_score,
                    "severity": "medium" if parent.availability_score >= 2 else "high"
                })
        
        return conflicts
    
    def _generate_optimization_suggestions(self, family: Family) -> List[Dict[str, Any]]:
        """Generate optimization suggestions for the family schedule."""
        suggestions = []
        
        # Route optimization suggestions
        if len(family.children) >= 2:
            suggestions.append({
                "type": "route_optimization",
                "description": "Combine pickup routes for multiple children",
                "potential_savings": "15-30 minutes travel time",
                "difficulty": "easy",
                "priority": "medium"
            })
        
        # Schedule adjustment suggestions
        for child in family.children:
            if len(child.activities) > 3:
                suggestions.append({
                    "type": "schedule_adjustment",
                    "description": f"Consider reducing {child.name}'s activities to prevent burnout",
                    "potential_savings": "Better child well-being",
                    "difficulty": "medium",
                    "priority": "low"
                })
        
        # Parent coordination suggestions
        if len(family.parents) == 2:
            parent1, parent2 = family.parents
            if abs(parent1.availability_score - parent2.availability_score) > 3:
                suggestions.append({
                    "type": "coordination_improvement",
                    "description": "Balance pickup responsibilities between parents",
                    "potential_savings": "Fairer workload distribution",
                    "difficulty": "medium",
                    "priority": "medium"
                })
        
        return suggestions
    
    def update_dashboard_preferences(self, family_id: str, preferences: Dict[str, Any]) -> bool:
        """Update dashboard display preferences."""
        family = self.config_manager.load_family_config(family_id)
        if not family:
            return False
        
        # Update preferences (this would be stored in user preferences)
        # For now, we'll just return success
        return True
    
    def export_dashboard_report(self, family_id: str, report_type: str = "summary") -> Optional[str]:
        """Export dashboard data as a report."""
        family = self.config_manager.load_family_config(family_id)
        if not family:
            return None
        
        if report_type == "summary":
            return self._generate_summary_report(family)
        elif report_type == "detailed":
            return self._generate_detailed_report(family)
        else:
            raise ValueError(f"Unsupported report type: {report_type}")
    
    def _generate_summary_report(self, family: Family) -> str:
        """Generate a summary dashboard report."""
        stats = self._calculate_dashboard_stats(family, DashboardRequest(family_id=family.family_id))
        
        report = f"""
FamilyFlow Dashboard Summary Report
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

Family: {family.family_name}
Family ID: {family.family_id}

Summary Statistics:
- Total Family Members: {stats.total_family_members}
- Total Activities: {stats.total_activities}
- Total Scenarios: {stats.total_scenarios}
- Average Parent Availability: {stats.avg_parent_availability}/10

Weekly Activity Overview:
"""
        
        for day, count in stats.weekly_overview.items():
            report += f"- {day}: {count} activities\n"
        
        report += f"""
Coordination Summary:
- Total Requests: {stats.coordination_summary['total_requests']}
- Resolved: {stats.coordination_summary['resolved_requests']}
- Pending: {stats.coordination_summary['pending_requests']}
- Efficiency Score: {stats.coordination_summary['efficiency_score']}%
- System Status: {stats.coordination_summary['system_status']}
"""
        
        return report
    
    def _generate_detailed_report(self, family: Family) -> str:
        """Generate a detailed dashboard report."""
        # This would include much more detailed information
        # For now, return the summary report
        return self._generate_summary_report(family)


# Example usage and testing
if __name__ == "__main__":
    # Create handler instance
    handler = FamilyDashboardHandler()
    
    # Example dashboard request
    example_request = DashboardRequest(
        family_id="sarah_mike_family_12345",
        view_type="overview"
    )
    
    # Test the handler
    print("Testing FamilyDashboard Handler...")
    print("=" * 50)
    
    # Get dashboard data
    response = handler.get_dashboard_data(example_request)
    print(f"Dashboard data retrieval: {'✅ SUCCESS' if response.success else '❌ FAILED'}")
    
    if response.success:
        print(f"Family ID: {response.family_id}")
        print(f"Family Name: {response.family_name}")
        print(f"Message: {response.message}")
        
        if response.stats:
            print(f"\nDashboard Statistics:")
            print(f"  - Total Family Members: {response.stats.total_family_members}")
            print(f"  - Total Activities: {response.stats.total_activities}")
            print(f"  - Total Scenarios: {response.stats.total_scenarios}")
            print(f"  - Avg Parent Availability: {response.stats.avg_parent_availability}/10")
            
            print(f"\nToday's Activities: {len(response.stats.today_activities)}")
            print(f"Weekly Overview: {response.stats.weekly_overview}")
            print(f"Recent Events: {len(response.stats.recent_events)}")
            print(f"Coordination Summary: {response.stats.coordination_summary}")
    else:
        print(f"Error: {response.message}")
        if response.errors:
            print("Errors:")
            for error in response.errors:
                print(f"  - {error}")
    
    print("\nFamilyDashboard Handler test completed!")
