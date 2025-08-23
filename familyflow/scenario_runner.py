#!/usr/bin/env python3
"""Main Scenario Runner for FamilyFlow Parent Coordination System"""

import argparse
import os
import sys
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
        print("\nPlease add GEMINI_API_KEY to your .env file")
        return False
    
    return True

def run_single_scenario(config_file: str, scenario_num: int):
    """Run a specific scenario"""
    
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
        result = scenario.run()
        
        # Save result
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        result_file = f"scenario_{scenario_num}_result_{timestamp}.json"
        
        import json
        with open(result_file, 'w') as f:
            json.dump({
                'scenario': scenario.scenario_name,
                'complexity': scenario.complexity,
                'timestamp': datetime.now().isoformat(),
                'family_config': config_file
            }, f, indent=2)
        
        print(f"\n📁 Result saved to: {result_file}")
        
    except Exception as e:
        print(f"\n❌ Error running scenario: {e}")
        import traceback
        traceback.print_exc()

def run_all_scenarios(config_file: str):
    """Run all scenarios in progression"""
    
    try:
        test = ScenarioProgressionTest(config_file)
        test.run_all_scenarios()
        test.save_results()
        
    except Exception as e:
        print(f"\n❌ Error running scenarios: {e}")
        import traceback
        traceback.print_exc()

def interactive_mode():
    """Interactive scenario selection"""
    
    print("\n" + "="*60)
    print("   FamilyFlow Interactive Scenario Runner")
    print("="*60)
    
    # List available configs
    configs = list(Path("configs").glob("*.yaml"))
    
    if not configs:
        print("\n❌ No family configurations found!")
        print("Run: python simple_setup_wizard.py to create one")
        return
    
    print("\nAvailable Family Configurations:")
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
    
    # Select scenario
    print("\n" + "="*60)
    print("   Select Scenario to Run")
    print("="*60)
    print("\n1. Single Activity Cancellation (Basic)")
    print("   - One child's activity cancelled")
    print("   - Simple parent coordination")
    print("\n2. Multiple Children Coordination (Moderate)")
    print("   - Overlapping pickup times")
    print("   - Multi-child optimization")
    print("\n3. Parent Crisis Management (Complex)")
    print("   - Parent unavailability")
    print("   - Emergency coordination")
    print("\n4. Run All Scenarios (Full Test)")
    print("   - Progressive complexity")
    print("   - Complete system test")
    
    scenario_choice = input("\nSelect scenario (1-4): ").strip()
    
    if scenario_choice == "4":
        run_all_scenarios(config_file)
    elif scenario_choice in ["1", "2", "3"]:
        run_single_scenario(config_file, int(scenario_choice))
    else:
        print("Invalid choice")

def main():
    """Main entry point"""
    
    parser = argparse.ArgumentParser(
        description="FamilyFlow Scenario Runner - Test parent-to-parent pickup coordination"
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
        help="Run all scenarios in sequence"
    )
    
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Use demo family configuration"
    )
    
    args = parser.parse_args()
    
    # Print header
    print("\n" + "="*70)
    print("   FamilyFlow - Parent-to-Parent Pickup Coordination")
    print("="*70)
    
    # Check environment
    if not check_environment():
        sys.exit(1)
    
    # Handle demo mode
    if args.demo:
        print("\n📋 Using demo family configuration")
        from simple_setup_wizard import quick_demo_family
        config, config_file = quick_demo_family()
        
        if args.scenario:
            run_single_scenario(config_file, args.scenario)
        else:
            run_all_scenarios(config_file)
    
    # Handle specific config file
    elif args.config:
        if not os.path.exists(args.config):
            print(f"\n❌ Configuration file not found: {args.config}")
            sys.exit(1)
        
        if args.all:
            run_all_scenarios(args.config)
        elif args.scenario:
            run_single_scenario(args.config, args.scenario)
        else:
            # No scenario specified, run all
            run_all_scenarios(args.config)
    
    # Interactive mode
    else:
        interactive_mode()
    
    print("\n✅ Scenario runner complete!")

if __name__ == "__main__":
    main()