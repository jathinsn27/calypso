"""Enhanced FamilyFlow Setup Wizard - Progressive Development Approach"""

import yaml
import os
from typing import Dict, List, Any
from datetime import datetime

def setup_parents() -> Dict[str, Any]:
    """Setup parent information with work schedules and preferences"""
    print("\n" + "="*60)
    print("    🏠 FamilyFlow Enhanced Family Setup Wizard")
    print("="*60)
    print("\n🎯 Let's set up YOUR family for intelligent pickup coordination!")
    print("   This will create a progressive development path from simple to complex scenarios.\n")
    
    parents = []
    
    # Parent 1 Setup
    print("--- 👨‍💼 Parent 1 Setup ---")
    parent1_name = input("Enter Parent 1 name (e.g., Sarah): ").strip()
    if not parent1_name:
        parent1_name = "Sarah"
    
    print(f"\n💼 Work schedule options for {parent1_name}:")
    print("1. Standard 9-5 weekdays")
    print("2. Flexible hours")
    print("3. Work from home")
    print("4. Shift work")
    print("5. Custom schedule")
    
    work_choice = input("Choose (1-5): ").strip()
    work_schedules = {
        "1": "9-5_weekdays",
        "2": "flexible",
        "3": "work_from_home",
        "4": "shift_work",
        "5": "custom"
    }
    parent1_work = work_schedules.get(work_choice, "9-5_weekdays")
    
    if parent1_work == "custom":
        parent1_work = input(f"Describe {parent1_name}'s work schedule: ").strip()
    
    print(f"\n🚗 Pickup preference for {parent1_name}:")
    print("1. After work only")
    print("2. Anytime (flexible)")
    print("3. Limited availability")
    print("4. Emergency only")
    
    pref_choice = input("Choose (1-4): ").strip()
    pickup_prefs = {
        "1": "after_work",
        "2": "anytime",
        "3": "limited",
        "4": "emergency_only"
    }
    parent1_pickup_pref = pickup_prefs.get(pref_choice, "anytime")
    
    # Add work location for travel optimization
    work_location = input(f"📍 {parent1_name}'s work location (or press Enter for 'Office'): ").strip()
    if not work_location:
        work_location = "Office"
    
    parents.append({
        "name": parent1_name,
        "work_schedule": parent1_work,
        "pickup_preference": parent1_pickup_pref,
        "work_location": work_location,
        "availability_score": 8 if parent1_pickup_pref == "anytime" else 5
    })
    
    # Parent 2 Setup
    print("\n--- 👩‍💼 Parent 2 Setup ---")
    parent2_name = input("Enter Parent 2 name (e.g., Mike): ").strip()
    if not parent2_name:
        parent2_name = "Mike"
    
    print(f"\n💼 Work schedule options for {parent2_name}:")
    print("1. Standard 9-5 weekdays")
    print("2. Flexible hours")
    print("3. Work from home")
    print("4. Shift work")
    print("5. Custom schedule")
    
    work_choice2 = input("Choose (1-5): ").strip()
    parent2_work = work_schedules.get(work_choice2, "flexible")
    
    if parent2_work == "custom":
        parent2_work = input(f"Describe {parent2_name}'s work schedule: ").strip()
    
    print(f"\n🚗 Pickup preference for {parent2_name}:")
    print("1. After work only")
    print("2. Anytime (flexible)")
    print("3. Limited availability")
    print("4. Emergency only")
    
    pref_choice2 = input("Choose (1-4): ").strip()
    parent2_pickup_pref = pickup_prefs.get(pref_choice2, "anytime")
    
    work_location2 = input(f"📍 {parent2_name}'s work location (or press Enter for 'Office'): ").strip()
    if not work_location2:
        work_location2 = "Office"
    
    parents.append({
        "name": parent2_name,
        "work_schedule": parent2_work,
        "pickup_preference": parent2_pickup_pref,
        "work_location": work_location2,
        "availability_score": 8 if parent2_pickup_pref == "anytime" else 5
    })
    
    return parents

def setup_children() -> List[Dict[str, Any]]:
    """Setup children and their activities with progressive complexity"""
    print("\n--- 👶 Children Setup ---")
    
    while True:
        try:
            num_kids = int(input("How many children? (1-4 recommended): ").strip())
            if 1 <= num_kids <= 4:
                break
            else:
                print("Please enter a number between 1 and 4")
        except ValueError:
            print("Please enter a valid number")
    
    children = []
    
    for i in range(num_kids):
        print(f"\n--- 👶 Child {i+1} Setup ---")
        name = input("Child's name: ").strip()
        if not name:
            name = f"Child{i+1}"
        
        while True:
            try:
                age = int(input(f"{name}'s age: ").strip())
                if 3 <= age <= 18:
                    break
                else:
                    print("Please enter an age between 3 and 18")
            except ValueError:
                print("Please enter a valid age")
        
        # Activity setup with realistic examples
        activities = []
        print(f"\n🎯 Let's add activities for {name}")
        print("Common activities: soccer, basketball, swimming, piano, dance, tutoring, robotics, art, karate")
        
        activity_count = 0
        while True:
            add_activity = input(f"\nAdd an activity for {name}? (y/n): ").strip().lower()
            if add_activity != 'y':
                break
            
            activity_name = input("Activity name: ").strip()
            if not activity_name:
                activity_name = "activity"
            
            print("Select day:")
            days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
            for idx, day in enumerate(days, 1):
                print(f"{idx}. {day}")
            
            day_choice = input("Choose day (1-7): ").strip()
            try:
                activity_day = days[int(day_choice) - 1].lower()
            except:
                activity_day = "tuesday"
            
            activity_time = input(f"Time for {activity_name} (e.g., 16:00-17:00): ").strip()
            if not activity_time:
                activity_time = "16:00-17:00"
            
            activity_location = input(f"Location for {activity_name}: ").strip()
            if not activity_location:
                activity_location = "Activity Center"
            
            # Add activity complexity for progressive scenarios
            activities.append({
                "name": activity_name,
                "day": activity_day,
                "time": activity_time,
                "location": activity_location,
                "duration": "1 hour",
                "cancellation_probability": 0.1,  # 10% chance of cancellation
                "emergency_contact": "Coach/Instructor"
            })
            
            activity_count += 1
            if activity_count >= 3:  # Limit to 3 activities per child for complexity management
                print(f"✅ {name} has {activity_count} activities - good for testing scenarios!")
                break
        
        # Child preferences and special needs
        preferred_parent = input(f"\nDoes {name} prefer pickup by a specific parent? (enter name or 'no'): ").strip()
        if preferred_parent.lower() == 'no' or not preferred_parent:
            preferred_parent = None
        
        # Add special considerations for crisis scenarios
        special_needs = input(f"Any special considerations for {name}? (allergies, medical needs, etc.): ").strip()
        
        children.append({
            "name": name,
            "age": age,
            "activities": activities,
            "preferred_pickup_parent": preferred_parent,
            "special_needs": special_needs if special_needs else None,
            "emergency_contact": "911"
        })
    
    return children

def create_progressive_scenarios(family_config: Dict[str, Any]) -> Dict[str, Any]:
    """Create progressive development scenarios based on family configuration"""
    
    scenarios = {
        "scenario_1": {
            "name": "Single Activity Cancellation",
            "description": "Basic coordination between two parents",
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
    
    # Add Scenario 2 if multiple children
    if len(family_config['children']) >= 2:
        scenarios["scenario_2"] = {
            "name": "Multiple Kids, Overlapping Activities",
            "description": "Complex optimization between parents",
            "complexity": "Moderate",
            "week": "3-4",
            "setup": {
                "type": "overlapping_activities",
                "children_involved": [0, 1],
                "crisis_type": "schedule_conflict"
            }
        }
    
    # Add Scenario 3 for crisis management
    scenarios["scenario_3"] = {
        "name": "Parent Unavailability Crisis",
        "description": "Parents must solve it between themselves",
        "complexity": "Complex",
        "week": "5-6",
        "setup": {
            "type": "parent_crisis",
            "crisis_type": "parent_unavailable",
            "scenarios": [
                "parent_stuck_in_meeting",
                "parent_car_broken",
                "parent_emergency_work"
            ]
        }
    }
    
    return scenarios

def create_family_config():
    """Create and save family configuration with progressive scenarios"""
    print("\n" + "="*60)
    print("   🚀 FamilyFlow Enhanced Setup")
    print("="*60)
    
    # Setup parents and children
    parents = setup_parents()
    children = setup_children()
    
    # Create family ID
    family_id = f"{parents[0]['name'].lower()}_{parents[1]['name'].lower()}_family"
    
    # Build configuration
    family_config = {
        "family_id": family_id,
        "family_name": f"The {parents[0]['name']} & {parents[1]['name']} Family",
        "setup_date": datetime.now().isoformat(),
        "parents": parents,
        "children": children,
        "preferences": {
            "coordination_time_limit": 3,  # minutes
            "prefer_child_preferences": True,
            "optimize_travel_time": True,
            "emergency_response_time": 2  # minutes
        },
        "progressive_scenarios": create_progressive_scenarios({
            "children": children,
            "parents": parents
        })
    }
    
    # Display comprehensive summary
    print("\n" + "="*60)
    print("   🎯 Family Configuration Summary")
    print("="*60)
    print(f"\n🏠 Family: {family_config['family_name']}")
    print(f"📅 Setup Date: {datetime.now().strftime('%B %d, %Y')}")
    
    print(f"\n👨‍💼 Parents:")
    for parent in parents:
        print(f"  • {parent['name']}: {parent['work_schedule']} schedule")
        print(f"    - Pickup preference: {parent['pickup_preference']}")
        print(f"    - Work location: {parent['work_location']}")
        print(f"    - Availability score: {parent['availability_score']}/10")
    
    print(f"\n👶 Children:")
    for child in children:
        print(f"  • {child['name']} (age {child['age']})")
        if child['activities']:
            for activity in child['activities']:
                print(f"    - {activity['name']} on {activity['day']} at {activity['time']}")
                print(f"      Location: {activity['location']}")
        else:
            print(f"    - No activities scheduled")
        if child['special_needs']:
            print(f"    - Special considerations: {child['special_needs']}")
    
    print(f"\n🎯 Progressive Development Path:")
    for key, scenario in family_config['progressive_scenarios'].items():
        print(f"  • Week {scenario['week']}: {scenario['name']} ({scenario['complexity']})")
        print(f"    {scenario['description']}")
    
    # Save configuration
    save_config = input("\n✅ Save this configuration? (y/n): ").strip().lower()
    if save_config == 'y':
        # Create configs directory if it doesn't exist
        os.makedirs('configs', exist_ok=True)
        
        # Save to YAML
        config_file = f"configs/{family_id}.yaml"
        with open(config_file, 'w') as f:
            yaml.dump(family_config, f, default_flow_style=False, sort_keys=False)
        
        print(f"\n✅ Family configuration saved to: {config_file}")
        print("\n🚀 Your family is ready for progressive scenario testing!")
        
        # Show next steps
        print("\n" + "="*60)
        print("   🎯 Next Steps - Progressive Development")
        print("="*60)
        print("1. Set your GEMINI_API_KEY in .env file")
        print("2. Test Scenario 1 (Week 1-2):")
        print(f"   python scenario_runner.py --config {config_file} --scenario 1")
        print("3. Test Scenario 2 (Week 3-4):")
        print(f"   python scenario_runner.py --config {config_file} --scenario 2")
        print("4. Test Scenario 3 (Week 5-6):")
        print(f"   python scenario_runner.py --config {config_file} --scenario 3")
        print("5. Run all scenarios in progression:")
        print(f"   python scenario_runner.py --config {config_file} --all")
        
        return family_config, config_file
    else:
        print("\n❌ Configuration not saved. Please run setup again.")
        return None, None

def quick_demo_family():
    """Create a quick demo family for testing with progressive scenarios"""
    demo_config = {
        "family_id": "demo_family",
        "family_name": "Demo Family - Sarah & Mike",
        "setup_date": datetime.now().isoformat(),
        "parents": [
            {
                "name": "Sarah",
                "work_schedule": "9-5_weekdays",
                "pickup_preference": "after_work",
                "work_location": "Downtown Office",
                "availability_score": 5
            },
            {
                "name": "Mike",
                "work_schedule": "flexible",
                "pickup_preference": "anytime",
                "work_location": "Home Office",
                "availability_score": 8
            }
        ],
        "children": [
            {
                "name": "Emma",
                "age": 8,
                "activities": [
                    {
                        "name": "soccer",
                        "day": "tuesday",
                        "time": "16:00-17:00",
                        "location": "Community Park",
                        "duration": "1 hour",
                        "cancellation_probability": 0.1,
                        "emergency_contact": "Coach"
                    },
                    {
                        "name": "piano",
                        "day": "thursday",
                        "time": "17:00-17:45",
                        "location": "Music Academy",
                        "duration": "45 minutes",
                        "cancellation_probability": 0.05,
                        "emergency_contact": "Instructor"
                    }
                ],
                "preferred_pickup_parent": "Mike",
                "special_needs": None,
                "emergency_contact": "911"
            },
            {
                "name": "Jake",
                "age": 6,
                "activities": [
                    {
                        "name": "swimming",
                        "day": "wednesday",
                        "time": "16:30-17:30",
                        "location": "Aquatic Center",
                        "duration": "1 hour",
                        "cancellation_probability": 0.15,
                        "emergency_contact": "Lifeguard"
                    }
                ],
                "preferred_pickup_parent": None,
                "special_needs": None,
                "emergency_contact": "911"
            }
        ],
        "preferences": {
            "coordination_time_limit": 3,
            "prefer_child_preferences": True,
            "optimize_travel_time": True,
            "emergency_response_time": 2
        },
        "progressive_scenarios": {
            "scenario_1": {
                "name": "Single Activity Cancellation",
                "description": "Basic coordination between two parents",
                "complexity": "Basic",
                "week": "1-2",
                "setup": {
                    "type": "single_cancellation",
                    "child_index": 0,
                    "activity_index": 0,
                    "crisis_type": "weather_cancellation"
                }
            },
            "scenario_2": {
                "name": "Multiple Kids, Overlapping Activities",
                "description": "Complex optimization between parents",
                "complexity": "Moderate",
                "week": "3-4",
                "setup": {
                    "type": "overlapping_activities",
                    "children_involved": [0, 1],
                    "crisis_type": "schedule_conflict"
                }
            },
            "scenario_3": {
                "name": "Parent Unavailability Crisis",
                "description": "Parents must solve it between themselves",
                "complexity": "Complex",
                "week": "5-6",
                "setup": {
                    "type": "parent_crisis",
                    "crisis_type": "parent_unavailable",
                    "scenarios": [
                        "parent_stuck_in_meeting",
                        "parent_car_broken",
                        "parent_emergency_work"
                    ]
                }
            }
        }
    }
    
    # Save demo config
    os.makedirs('configs', exist_ok=True)
    config_file = "configs/demo_family.yaml"
    with open(config_file, 'w') as f:
        yaml.dump(demo_config, f, default_flow_style=False, sort_keys=False)
    
    print(f"✅ Demo family configuration created: {config_file}")
    print("\n🎯 Demo family includes:")
    print("• Parents: Sarah (9-5) and Mike (flexible)")
    print("• Children: Emma (8) and Jake (6)")
    print("• Activities: Soccer, Piano, Swimming")
    print("• Progressive scenarios: Week 1-6 development path")
    
    return demo_config, config_file

if __name__ == "__main__":
    print("\n" + "="*70)
    print("   🚀 FamilyFlow Enhanced Setup Wizard")
    print("   Progressive Development Approach")
    print("="*70)
    print("\n🎯 Choose your setup approach:")
    print("1. Setup YOUR family (recommended)")
    print("2. Use demo family for testing")
    
    choice = input("\nChoose option (1-2): ").strip()
    
    if choice == "2":
        config, file = quick_demo_family()
        print(f"\n✅ Demo family ready! Configuration: {file}")
        print("\n🚀 Test scenarios with:")
        print(f"   python scenario_runner.py --config {file} --scenario 1")
    else:
        config, file = create_family_config()
    
    if config:
        print(f"\n✨ Setup complete! Configuration saved to: {file}")
        print("\n🎯 Your progressive development path is ready!")
        print("\nRun scenarios with:")
        print(f"   python scenario_runner.py --config {file} --scenario 1")
        print(f"   python scenario_runner.py --config {file} --scenario 2")
        print(f"   python scenario_runner.py --config {file} --scenario 3")
        print(f"   python scenario_runner.py --config {file} --all")
