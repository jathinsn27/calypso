"""Simplified FamilyFlow Setup Wizard - Parent-to-Parent Coordination Focus"""

import yaml
import os
from typing import Dict, List, Any

def setup_parents() -> Dict[str, Any]:
    """Setup parent information with work schedules and preferences"""
    print("\n" + "="*50)
    print("    FamilyFlow Family Setup Wizard")
    print("="*50)
    print("\nLet's set up your family for smart pickup coordination!\n")
    
    parents = []
    
    # Parent 1 Setup
    print("--- Parent 1 Setup ---")
    parent1_name = input("Enter Parent 1 name (e.g., Sarah): ").strip()
    print(f"\nWork schedule options for {parent1_name}:")
    print("1. Standard 9-5 weekdays")
    print("2. Flexible hours")
    print("3. Work from home")
    print("4. Custom schedule")
    
    work_choice = input("Choose (1-4): ").strip()
    work_schedules = {
        "1": "9-5_weekdays",
        "2": "flexible",
        "3": "work_from_home",
        "4": "custom"
    }
    parent1_work = work_schedules.get(work_choice, "9-5_weekdays")
    
    if parent1_work == "custom":
        parent1_work = input(f"Describe {parent1_name}'s work schedule: ").strip()
    
    print(f"\nPickup preference for {parent1_name}:")
    print("1. After work only")
    print("2. Anytime (flexible)")
    print("3. Limited availability")
    
    pref_choice = input("Choose (1-3): ").strip()
    pickup_prefs = {
        "1": "after_work",
        "2": "anytime",
        "3": "limited"
    }
    parent1_pickup_pref = pickup_prefs.get(pref_choice, "anytime")
    
    parents.append({
        "name": parent1_name,
        "work_schedule": parent1_work,
        "pickup_preference": parent1_pickup_pref
    })
    
    # Parent 2 Setup
    print("\n--- Parent 2 Setup ---")
    parent2_name = input("Enter Parent 2 name (e.g., Mike): ").strip()
    print(f"\nWork schedule options for {parent2_name}:")
    print("1. Standard 9-5 weekdays")
    print("2. Flexible hours")
    print("3. Work from home")
    print("4. Custom schedule")
    
    work_choice2 = input("Choose (1-4): ").strip()
    parent2_work = work_schedules.get(work_choice2, "9-5_weekdays")
    
    if parent2_work == "custom":
        parent2_work = input(f"Describe {parent2_name}'s work schedule: ").strip()
    
    print(f"\nPickup preference for {parent2_name}:")
    print("1. After work only")
    print("2. Anytime (flexible)")
    print("3. Limited availability")
    
    pref_choice2 = input("Choose (1-3): ").strip()
    parent2_pickup_pref = pickup_prefs.get(pref_choice2, "anytime")
    
    parents.append({
        "name": parent2_name,
        "work_schedule": parent2_work,
        "pickup_preference": parent2_pickup_pref
    })
    
    return parents

def setup_children() -> List[Dict[str, Any]]:
    """Setup children and their activities"""
    print("\n--- Children Setup ---")
    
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
        print(f"\n--- Child {i+1} Setup ---")
        name = input("Child's name: ").strip()
        
        while True:
            try:
                age = int(input(f"{name}'s age: ").strip())
                if 3 <= age <= 18:
                    break
                else:
                    print("Please enter an age between 3 and 18")
            except ValueError:
                print("Please enter a valid age")
        
        # Activity setup
        activities = []
        print(f"\nLet's add activities for {name}")
        print("Common activities: soccer, basketball, swimming, piano, dance, tutoring, robotics")
        
        while True:
            add_activity = input(f"\nAdd an activity for {name}? (y/n): ").strip().lower()
            if add_activity != 'y':
                break
            
            activity_name = input("Activity name: ").strip()
            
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
            
            activities.append({
                "name": activity_name,
                "day": activity_day,
                "time": activity_time,
                "location": activity_location
            })
        
        # Child preferences
        preferred_parent = input(f"\nDoes {name} prefer pickup by a specific parent? (enter name or 'no'): ").strip()
        if preferred_parent.lower() == 'no' or not preferred_parent:
            preferred_parent = None
        
        children.append({
            "name": name,
            "age": age,
            "activities": activities,
            "preferred_pickup_parent": preferred_parent
        })
    
    return children

def create_family_config():
    """Create and save family configuration"""
    print("\n" + "="*50)
    print("   Welcome to FamilyFlow Setup")
    print("="*50)
    
    # Setup parents and children
    parents = setup_parents()
    children = setup_children()
    
    # Create family ID
    family_id = f"{parents[0]['name'].lower()}_{parents[1]['name'].lower()}_family"
    
    # Build configuration
    family_config = {
        "family_id": family_id,
        "family_name": f"The {parents[0]['name']} & {parents[1]['name']} Family",
        "parents": parents,
        "children": children,
        "preferences": {
            "coordination_time_limit": 3,  # minutes
            "prefer_child_preferences": True,
            "optimize_travel_time": True
        }
    }
    
    # Display summary
    print("\n" + "="*50)
    print("   Family Configuration Summary")
    print("="*50)
    print(f"\nFamily: {family_config['family_name']}")
    print(f"\nParents:")
    for parent in parents:
        print(f"  • {parent['name']}: {parent['work_schedule']} schedule, {parent['pickup_preference']} pickup")
    
    print(f"\nChildren:")
    for child in children:
        print(f"  • {child['name']} (age {child['age']})")
        if child['activities']:
            for activity in child['activities']:
                print(f"    - {activity['name']} on {activity['day']} at {activity['time']}")
        else:
            print(f"    - No activities scheduled")
    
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
        print("\n🚀 Your family is ready for intelligent pickup coordination!")
        
        # Show next steps
        print("\n" + "="*50)
        print("   Next Steps")
        print("="*50)
        print("1. Set your GEMINI_API_KEY in .env file")
        print("2. Run: python scenario_runner.py --config " + config_file)
        print("3. Test scenarios with your family configuration")
        
        return family_config, config_file
    else:
        print("\n❌ Configuration not saved. Please run setup again.")
        return None, None

def quick_demo_family():
    """Create a quick demo family for testing"""
    demo_config = {
        "family_id": "demo_family",
        "family_name": "Demo Family",
        "parents": [
            {
                "name": "Sarah",
                "work_schedule": "9-5_weekdays",
                "pickup_preference": "after_work"
            },
            {
                "name": "Mike",
                "work_schedule": "flexible",
                "pickup_preference": "anytime"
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
                        "location": "Community Park"
                    },
                    {
                        "name": "piano",
                        "day": "thursday",
                        "time": "17:00-17:45",
                        "location": "Music Academy"
                    }
                ],
                "preferred_pickup_parent": "Mike"
            },
            {
                "name": "Jake",
                "age": 6,
                "activities": [
                    {
                        "name": "swimming",
                        "day": "wednesday",
                        "time": "16:30-17:30",
                        "location": "Aquatic Center"
                    }
                ],
                "preferred_pickup_parent": None
            }
        ],
        "preferences": {
            "coordination_time_limit": 3,
            "prefer_child_preferences": True,
            "optimize_travel_time": True
        }
    }
    
    # Save demo config
    os.makedirs('configs', exist_ok=True)
    config_file = "configs/demo_family.yaml"
    with open(config_file, 'w') as f:
        yaml.dump(demo_config, f, default_flow_style=False, sort_keys=False)
    
    print(f"✅ Demo family configuration created: {config_file}")
    return demo_config, config_file

if __name__ == "__main__":
    print("\n" + "="*60)
    print("   FamilyFlow - Parent-to-Parent Pickup Coordination")
    print("="*60)
    print("\n1. Setup your family")
    print("2. Use demo family")
    
    choice = input("\nChoose option (1-2): ").strip()
    
    if choice == "2":
        config, file = quick_demo_family()
        print("\nDemo family created with:")
        print("• Parents: Sarah (9-5) and Mike (flexible)")
        print("• Children: Emma (8) and Jake (6)")
        print("• Activities: Soccer, Piano, Swimming")
    else:
        config, file = create_family_config()
    
    if config:
        print(f"\n✨ Setup complete! Configuration saved to: {file}")
        print("\nRun scenarios with: python scenario_runner.py --config " + file)