#!/usr/bin/env python3
"""Enhanced FamilyFlow Scenario Runner - Progressive Development Approach"""

import argparse
import os
import sys
import json
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import our modules
from parent_coordinator import ParentCoordinationSystem
from scenarios import (
    Scenario1_SingleCancellation,
    Scenario2_MultiChild,
    Scenario3_Crisis,
    ScenarioProgressionTest
)

def check_environment():
    """Check if environment is properly configured"""
    
    issues = []
    
    # Check for Gemini API key
    if not os.getenv("GEMINI_API_KEY"):
        issues.append("❌ GEMINI_API_KEY not found in environment")
        print("⚠️  Note: You can still run the setup wizard and view configurations without the API key")
    else:
        print("✅ Gemini API key configured")
    
    # Check for configs directory
    if not os.path.exists("configs"):
        os.makedirs("configs", exist_ok=True)
        print("📁 Created configs directory")
    
    if issues:
        print("\n⚠️  Environment Issues:")
        for issue in issues:
            print(f"   {issue}")
        print("\n💡 To run AI-powered scenarios, add GEMINI_API_KEY to your .env file")
        print("   For now, you can still use the setup wizard and view configurations")
    
    return True

def display_family_summary(config_file: str):
    """Display a comprehensive summary of the family configuration"""
    
    try:
        import yaml
        with open(config_file, 'r') as f:
            config = yaml.safe_load(f)
        
        print("\n" + "="*70)
        print("   🏠 Family Configuration Summary")
        print("="*70)
        print(f"\n🏠 Family: {config.get('family_name', 'Unknown')}")
        print(f"📅 Setup Date: {config.get('setup_date', 'Unknown')}")
        
        # Parents
        print(f"\n👨‍💼 Parents:")
        for parent in config.get('parents', []):
            print(f"  • {parent['name']}: {parent['work_schedule']} schedule")
            print(f"    - Pickup preference: {parent['pickup_preference']}")
            print(f"    - Work location: {parent.get('work_location', 'Unknown')}")
            print(f"    - Availability score: {parent.get('availability_score', 'N/A')}/10")
        
        # Children
        print(f"\n👶 Children:")
        for child in config.get('children', []):
            print(f"  • {child['name']} (age {child['age']})")
            if child.get('activities'):
                for activity in child['activities']:
                    print(f"    - {activity['name']} on {activity['day']} at {activity['time']}")
                    print(f"      Location: {activity['location']}")
                    if 'duration' in activity:
                        print(f"      Duration: {activity['duration']}")
            else:
                print(f"    - No activities scheduled")
            if child.get('special_needs'):
                print(f"    - Special considerations: {child['special_needs']}")
        
        # Progressive scenarios
        print(f"\n🎯 Progressive Development Path:")
        scenarios = config.get('progressive_scenarios', {})
        for key, scenario in scenarios.items():
            print(f"  • Week {scenario['week']}: {scenario['name']} ({scenario['complexity']})")
            print(f"    {scenario['description']}")
        
        return config
        
    except Exception as e:
        print(f"❌ Error reading configuration: {e}")
        return None

def run_single_scenario(config_file: str, scenario_num: int):
    """Run a specific scenario with enhanced feedback"""
    
    print(f"\n🚀 Running Scenario {scenario_num}...")
    
    # Check if API key is available
    if not os.getenv("GEMINI_API_KEY"):
        print("⚠️  No GEMINI_API_KEY found - running in simulation mode")
        print("💡 Add your API key to .env file for AI-powered coordination")
        
        # Simulate scenario results
        simulate_scenario(config_file, scenario_num)
        return
    
    try:
        coordinator = ParentCoordinationSystem(config_file)
        
        if scenario_num == 1:
            scenario = Scenario1_SingleCancellation(coordinator)
        elif scenario_num == 2:
            scenario = Scenario2_MultiChild(coordinator)
        elif scenario_num == 3:
            scenario = Scenario3_Crisis(coordinator)
        else:
            print(f"❌ Invalid scenario number: {scenario_num}")
            return
        
        print(f"\n🚀 Running Scenario {scenario_num}: {scenario.scenario_name}")
        print(f"📊 Complexity: {scenario.complexity}")
        
        result = scenario.run()
        
        # Save result with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        result_file = f"scenario_{scenario_num}_result_{timestamp}.json"
        
        with open(result_file, 'w') as f:
            json.dump({
                'scenario': scenario.scenario_name,
                'complexity': scenario.complexity,
                'timestamp': datetime.now().isoformat(),
                'family_config': config_file,
                'result': result
            }, f, indent=2)
        
        print(f"\n📁 Result saved to: {result_file}")
        
    except Exception as e:
        print(f"\n❌ Error running scenario: {e}")
        import traceback
        traceback.print_exc()

def simulate_scenario(config_file: str, scenario_num: int):
    """Simulate scenario results when API key is not available"""
    
    scenario_names = {
        1: "Single Activity Cancellation",
        2: "Multiple Children Coordination", 
        3: "Parent Crisis Management"
    }
    
    print(f"\n🎭 Simulating Scenario {scenario_num}: {scenario_names.get(scenario_num, 'Unknown')}")
    print("💡 This is a simulation - add GEMINI_API_KEY for real AI coordination")
    
    # Load config to show realistic simulation
    config = display_family_summary(config_file)
    if not config:
        return
    
    # Simulate based on scenario type
    if scenario_num == 1:
        simulate_single_cancellation(config)
    elif scenario_num == 2:
        simulate_multi_child(config)
    elif scenario_num == 3:
        simulate_crisis_management(config)

def simulate_single_cancellation(config):
    """Simulate single activity cancellation scenario"""
    
    children = config.get('children', [])
    if not children:
        print("❌ No children found in configuration")
        return
    
    child = children[0]
    if not child.get('activities'):
        print("❌ No activities found for child")
        return
    
    activity = child['activities'][0]
    
    print(f"\n📅 Simulated Scenario Setup:")
    print(f"   • Child: {child['name']} (age {child['age']})")
    print(f"   • Activity: {activity['name']} on {activity['day']}")
    print(f"   • Time: {activity['time']}")
    print(f"   • Location: {activity['location']}")
    print(f"   • Status: CANCELLED (simulated)")
    
    # Simulate coordination result
    parents = config.get('parents', [])
    if len(parents) >= 2:
        # Simple logic: prefer more available parent
        parent1, parent2 = parents[0], parents[1]
        assigned_parent = parent1 if parent1.get('availability_score', 0) > parent2.get('availability_score', 0) else parent2
        
        print(f"\n✅ Simulated Coordination Result:")
        print(f"   • Assigned Parent: {assigned_parent['name']}")
        print(f"   • Reasoning: Based on availability score ({assigned_parent.get('availability_score', 'N/A')}/10)")
        print(f"   • Work Schedule: {assigned_parent['work_schedule']}")
        print(f"   • Pickup Preference: {assigned_parent['pickup_preference']}")

def simulate_multi_child(config):
    """Simulate multi-child coordination scenario"""
    
    children = config.get('children', [])
    if len(children) < 2:
        print("❌ Need at least 2 children for this scenario")
        return
    
    print(f"\n📅 Simulated Multi-Child Scenario:")
    print(f"   • Children involved: {children[0]['name']} and {children[1]['name']}")
    
    # Simulate overlapping activities
    if children[0].get('activities') and children[1].get('activities'):
        activity1 = children[0]['activities'][0]
        activity2 = children[1]['activities'][0]
        
        print(f"   • {children[0]['name']}: {activity1['name']} at {activity1['time']}")
        print(f"   • {children[1]['name']}: {activity2['name']} at {activity2['time']}")
        print(f"   • Challenge: Overlapping pickup times")
    
    # Simulate coordination strategy
    parents = config.get('parents', [])
    if len(parents) >= 2:
        print(f"\n✅ Simulated Coordination Strategy:")
        print(f"   • {parents[0]['name']}: Pickup {children[0]['name']}")
        print(f"   • {parents[1]['name']}: Pickup {children[1]['name']}")
        print(f"   • Strategy: Divide and conquer based on work locations")

def simulate_crisis_management(config):
    """Simulate crisis management scenario"""
    
    print(f"\n📅 Simulated Crisis Scenario:")
    print(f"   • Type: Parent Unavailability Crisis")
    print(f"   • Challenge: One parent becomes unavailable")
    
    parents = config.get('parents', [])
    if len(parents) >= 2:
        # Simulate crisis
        crisis_parent = parents[0]
        available_parent = parents[1]
        
        print(f"\n🚨 Crisis Simulation:")
        print(f"   • {crisis_parent['name']} becomes unavailable")
        print(f"   • Reason: Stuck in emergency meeting")
        print(f"   • {available_parent['name']} must handle all pickups")
        
        print(f"\n✅ Crisis Resolution Strategy:")
        print(f"   • Primary coordinator: {available_parent['name']}")
        print(f"   • Backup plan: Emergency contacts notified")
        print(f"   • Communication: Immediate parent-to-parent coordination")

def run_all_scenarios(config_file: str):
    """Run all scenarios in progression with enhanced feedback"""
    
    print("\n🎯 Running All Scenarios in Progressive Order...")
    
    # Check if API key is available
    if not os.getenv("GEMINI_API_KEY"):
        print("⚠️  No GEMINI_API_KEY found - running simulations")
        print("💡 Add your API key to .env file for real AI coordination")
        
        for scenario_num in [1, 2, 3]:
            simulate_scenario(config_file, scenario_num)
            print("\n" + "-"*50)
        return
    
    try:
        test = ScenarioProgressionTest(config_file)
        test.run_all_scenarios()
        test.save_results()
        
    except Exception as e:
        print(f"\n❌ Error running scenarios: {e}")
        import traceback
        traceback.print_exc()

def interactive_mode():
    """Interactive scenario selection with enhanced UI"""
    
    print("\n" + "="*70)
    print("   🎯 FamilyFlow Interactive Scenario Runner")
    print("   Progressive Development Approach")
    print("="*70)
    
    # List available configs
    configs = list(Path("configs").glob("*.yaml"))
    
    if not configs:
        print("\n❌ No family configurations found!")
        print("💡 Run the enhanced setup wizard first:")
        print("   python enhanced_setup_wizard.py")
        return
    
    print("\n📁 Available Family Configurations:")
    for i, config in enumerate(configs, 1):
        print(f"{i}. {config.name}")
    
    # Select config
    while True:
        try:
            choice = input(f"\nSelect configuration (1-{len(configs)}): ").strip()
            config_idx = int(choice) - 1
            if 0 <= config_idx < len(configs):
                config_file = str(configs[config_idx])
                break
            else:
                print("Invalid choice, please try again")
        except ValueError:
            print("Please enter a number")
    
    # Show family summary
    display_family_summary(config_file)
    
    # Select scenario
    print("\n" + "="*70)
    print("   🎯 Select Scenario to Run")
    print("="*70)
    print("\n1. Single Activity Cancellation (Week 1-2)")
    print("   • One child's activity cancelled")
    print("   • Simple parent coordination")
    print("   • Complexity: Basic")
    print("\n2. Multiple Children Coordination (Week 3-4)")
    print("   • Overlapping pickup times")
    print("   • Multi-child optimization")
    print("   • Complexity: Moderate")
    print("\n3. Parent Crisis Management (Week 5-6)")
    print("   • Parent unavailability")
    print("   • Emergency coordination")
    print("   • Complexity: Complex")
    print("\n4. Run All Scenarios (Full Progressive Test)")
    print("   • Week 1-6 development path")
    print("   • Complete system progression")
    print("\n5. View Family Configuration")
    print("   • Detailed family summary")
    print("   • No scenarios run")
    
    scenario_choice = input("\nSelect option (1-5): ").strip()
    
    if scenario_choice == "4":
        run_all_scenarios(config_file)
    elif scenario_choice == "5":
        display_family_summary(config_file)
    elif scenario_choice in ["1", "2", "3"]:
        run_single_scenario(config_file, int(scenario_choice))
    else:
        print("Invalid choice")

def main():
    """Main entry point with enhanced functionality"""
    
    parser = argparse.ArgumentParser(
        description="FamilyFlow Enhanced Scenario Runner - Progressive Development Approach"
    )
    
    parser.add_argument(
        "--config",
        type=str,
        help="Path to family configuration YAML file"
    )
    
    parser.add_argument(
        "--scenario",
        type=int,
        choices=[1, 2, 3],
        help="Run specific scenario (1: Single, 2: Multi-child, 3: Crisis)"
    )
    
    parser.add_argument(
        "--all",
        action="store_true",
        help="Run all scenarios in sequence (progressive development)"
    )
    
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Use demo family configuration"
    )
    
    parser.add_argument(
        "--summary",
        action="store_true",
        help="Display family configuration summary only"
    )
    
    args = parser.parse_args()
    
    # Print header
    print("\n" + "="*70)
    print("   🚀 FamilyFlow Enhanced Scenario Runner")
    print("   Progressive Development Approach")
    print("="*70)
    
    # Check environment
    check_environment()
    
    # Handle demo mode
    if args.demo:
        print("\n📋 Using demo family configuration")
        from enhanced_setup_wizard import quick_demo_family
        config, config_file = quick_demo_family()
        
        if args.summary:
            display_family_summary(config_file)
        elif args.scenario:
            run_single_scenario(config_file, args.scenario)
        else:
            run_all_scenarios(config_file)
    
    # Handle specific config file
    elif args.config:
        if not os.path.exists(args.config):
            print(f"\n❌ Configuration file not found: {args.config}")
            sys.exit(1)
        
        if args.summary:
            display_family_summary(args.config)
        elif args.all:
            run_all_scenarios(args.config)
        elif args.scenario:
            run_single_scenario(args.config, args.scenario)
        else:
            # No scenario specified, show summary and ask
            display_family_summary(args.config)
            print("\n💡 Use --scenario 1,2,3 or --all to run scenarios")
    
    # Interactive mode
    else:
        interactive_mode()
    
    print("\n✅ Enhanced scenario runner complete!")
    print("\n💡 Next steps:")
    print("   • Run setup wizard: python enhanced_setup_wizard.py")
    print("   • View configurations: --summary flag")
    print("   • Test scenarios: --scenario 1,2,3 or --all")

if __name__ == "__main__":
    main()
