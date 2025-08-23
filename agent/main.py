#!/usr/bin/env python3
"""
FamilyFlow Main Entry Point

Demonstrates the refactored architecture with clean separation of concerns.
"""

import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

from backend.config import FamilyConfigManager
from backend.core import FamilyCoordinator, ScenarioEngine
from backend.models.family import Family, Parent, Child, Activity
from backend.models.family import WorkSchedule, PickupPreference


def create_sample_family() -> Family:
    """Create a sample family for demonstration."""
    # Create parents
    sarah = Parent(
        name="Sarah",
        work_schedule=WorkSchedule.STANDARD_9_5,
        pickup_preference=PickupPreference.AFTER_WORK,
        work_location="Downtown Office"
    )
    
    mike = Parent(
        name="Mike",
        work_schedule=WorkSchedule.FLEXIBLE,
        pickup_preference=PickupPreference.ANYTIME,
        work_location="Home Office"
    )
    
    # Create children with activities
    emma_activities = [
        Activity(
            name="Soccer",
            day="Tuesday",
            time="16:00-17:00",
            location="Community Park",
            duration="1 hour",
            cancellation_probability=0.1
        ),
        Activity(
            name="Piano",
            day="Thursday",
            time="15:30-16:30",
            location="Music School",
            duration="1 hour",
            cancellation_probability=0.05
        )
    ]
    
    emma = Child(
        name="Emma",
        age=10,
        activities=emma_activities,
        preferred_pickup_parent="Sarah",
        special_needs=None
    )
    
    jake_activities = [
        Activity(
            name="Swimming",
            day="Wednesday",
            time="17:00-18:00",
            location="Aquatic Center",
            duration="1 hour",
            cancellation_probability=0.08
        )
    ]
    
    jake = Child(
        name="Jake",
        age=8,
        activities=jake_activities,
        preferred_pickup_parent="Mike",
        special_needs=None
    )
    
    # Create family
    family = Family(
        family_id="sarah_mike_family",
        family_name="The Sarah & Mike Family",
        parents=[sarah, mike],
        children=[emma, jake],
        preferences={
            "coordination_time_limit": 3,
            "prefer_child_preferences": True,
            "optimize_travel_time": True,
            "emergency_response_time": 2
        }
    )
    
    return family


def demonstrate_coordination(family: Family):
    """Demonstrate the coordination engine."""
    print("\n🎯 **Family Coordination Demo**")
    print("=" * 50)
    
    # Initialize coordinator
    coordinator = FamilyCoordinator(family)
    
    # Show family status
    status = coordinator.get_family_status()
    print(f"Family: {status['family_name']}")
    print(f"Children: {status['total_children']}")
    print(f"Activities: {status['total_activities']}")
    print(f"Parent Availability:")
    for parent_name, parent_info in status['parent_availability'].items():
        print(f"  {parent_name}: Score {parent_info['availability_score']}/10")
    
    # Create a pickup request
    print("\n📞 **Creating Pickup Request**")
    request = coordinator.create_pickup_request(
        child_name="Emma",
        activity_name="Soccer",
        pickup_time="16:00",
        pickup_day="Tuesday",
        location="Community Park",
        reason="cancelled due to weather",
        urgency="medium"
    )
    
    print(f"Request created: {request.request_id}")
    print(f"Type: {request.request_type.value}")
    print(f"Priority: {request.priority.value}")
    print(f"Status: {request.status.value}")
    
    # Get optimal pickup assignment
    print("\n🤔 **Determining Optimal Pickup Assignment**")
    assigned_parent, reasoning = coordinator.get_optimal_pickup_assignment(
        child_name="Emma",
        activity_name="Soccer",
        pickup_time="16:00",
        pickup_day="Tuesday"
    )
    
    print(f"Assigned Parent: {assigned_parent}")
    print(f"Reasoning: {reasoning}")
    
    # Process coordination request
    print("\n✅ **Processing Coordination Request**")
    result = coordinator.process_coordination_request(
        request_id=request.request_id,
        assigned_parent=assigned_parent,
        reasoning=reasoning,
        messages={
            assigned_parent: f"I'll pick up Emma from Soccer at 16:00.",
            "Coordinator": f"Pickup assigned to {assigned_parent} based on availability."
        }
    )
    
    print(f"Coordination completed in {result.coordination_time} seconds")
    print(f"Efficiency score: {result.get_efficiency_score()}/10")
    
    # Show coordination history
    print("\n📚 **Coordination History**")
    history = coordinator.get_coordination_history()
    for session in history:
        print(f"Session: {session['session_id']}")
        print(f"  Type: {session['request_type']}")
        print(f"  Status: {session['status']}")
        print(f"  Completed: {session['is_complete']}")


def demonstrate_scenarios(family: Family):
    """Demonstrate the scenario engine."""
    print("\n🧪 **Scenario Testing Demo**")
    print("=" * 50)
    
    # Initialize scenario engine
    engine = ScenarioEngine(family)
    
    # Create progressive scenarios
    scenarios = engine.create_progressive_scenarios()
    print(f"Created {len(scenarios)} progressive scenarios:")
    
    for scenario in scenarios:
        print(f"\n📋 **{scenario.name}**")
        print(f"  Week: {scenario.week}")
        print(f"  Complexity: {scenario.complexity.value}")
        print(f"  Description: {scenario.description}")
        
        # Validate scenario
        if scenario.validate_setup(family):
            print(f"  ✅ Valid for current family configuration")
        else:
            print(f"  ❌ Not valid for current family configuration")
    
    # Execute single scenario
    print("\n🚀 **Executing Single Scenario**")
    if scenarios:
        scenario = scenarios[0]  # First scenario
        result = engine.execute_scenario(scenario)
        
        print(f"Scenario: {result.scenario_name}")
        print(f"Status: {result.status.value}")
        print(f"Execution time: {result.execution_time:.2f} seconds")
        
        if result.is_successful():
            print(f"✅ Successfully executed")
            if result.result:
                print(f"Result: {result.result}")
        else:
            print(f"❌ Failed: {result.error}")
    
    # Run all scenarios
    print("\n🏃‍♂️ **Running All Scenarios**")
    all_results = engine.run_all_scenarios()
    
    print(f"Executed {len(all_results)} scenarios")
    successful = [r for r in all_results if r.is_successful()]
    print(f"Successful: {len(successful)}")
    print(f"Failed: {len(all_results) - len(successful)}")
    
    # Show scenario summary
    summary = engine.get_scenario_summary()
    print(f"\n📊 **Scenario Summary**")
    print(f"Success rate: {summary['success_rate']:.1f}%")
    print(f"Average execution time: {summary['average_execution_time']:.2f} seconds")
    
    for complexity, count in summary['complexity_distribution'].items():
        print(f"{complexity}: {count} scenarios")


def demonstrate_config_management():
    """Demonstrate configuration management."""
    print("\n⚙️ **Configuration Management Demo**")
    print("=" * 50)
    
    # Initialize config manager
    config_manager = FamilyConfigManager()
    
    # Create sample family
    family = create_sample_family()
    
    # Save configuration
    print("💾 **Saving Family Configuration**")
    if config_manager.save_family_config(family, "yaml"):
        print(f"✅ Configuration saved as {family.family_id}.yaml")
    else:
        print("❌ Failed to save configuration")
    
    # List configurations
    print("\n📁 **Available Configurations**")
    configs = config_manager.list_family_configs()
    if configs:
        for config_id in configs:
            print(f"  - {config_id}")
    else:
        print("  No configurations found")
    
    # Load configuration
    print("\n📂 **Loading Family Configuration**")
    loaded_family = config_manager.load_family_config(family.family_id)
    if loaded_family:
        print(f"✅ Configuration loaded successfully")
        print(f"Family: {loaded_family.family_name}")
        print(f"Parents: {[p.name for p in loaded_family.parents]}")
        print(f"Children: {[c.name for c in loaded_family.children]}")
    else:
        print("❌ Failed to load configuration")


def main():
    """Main entry point demonstrating the refactored architecture."""
    print("🏗️ **FamilyFlow Refactored Architecture Demo**")
    print("=" * 60)
    print("This demo showcases the clean, maintainable codebase structure")
    print("with clear separation of concerns between backend and frontend.")
    
    try:
        # Create sample family
        print("\n👨‍👩‍👧‍👦 **Creating Sample Family**")
        family = create_sample_family()
        print(f"✅ Created family: {family.family_name}")
        print(f"   Parents: {[p.name for p in family.parents]}")
        print(f"   Children: {[c.name for c in family.children]}")
        
        # Demonstrate coordination
        demonstrate_coordination(family)
        
        # Demonstrate scenarios
        demonstrate_scenarios(family)
        
        # Demonstrate config management
        demonstrate_config_management()
        
        print("\n🎉 **Demo Completed Successfully!**")
        print("\n🏗️ **Architecture Benefits Demonstrated:**")
        print("✅ Clean separation of concerns")
        print("✅ Type-safe data models")
        print("✅ Comprehensive error handling")
        print("✅ Easy to test and extend")
        print("✅ Clear API interfaces")
        print("✅ Maintainable code structure")
        
    except Exception as e:
        print(f"\n❌ **Demo failed with error:** {e}")
        print("This indicates an issue with the refactored architecture.")
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())