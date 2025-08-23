"""Main entry point for FamilyFlow system"""

import asyncio
from datetime import datetime, timedelta
from coordinator import FamilyFlowCoordinator
from models import ScheduleChange, Location, ActivityStatus
from config import Config

async def main():
    """Main function to demonstrate FamilyFlow system"""
    
    print("=" * 50)
    print("FamilyFlow - Emergency Pick-up Coordination System")
    print("=" * 50)
    
    # Family configuration
    family_config = {
        'family_name': 'Johnson',
        'children': ['Maya', 'Alex'],
        'parents': ['Mom', 'Dad'],
        'guardians': ['Grandma'],
        'preferences': {
            'max_travel_time': 30,
            'preferred_pickup_buffer': 10,
            'allow_automated_decisions': True,
            'require_confirmation': True
        }
    }
    
    # Initialize coordinator
    coordinator = FamilyFlowCoordinator(family_config)
    
    print(f"\nFamily: {family_config['family_name']}")
    print(f"Children: {', '.join(family_config['children'])}")
    print(f"Parents: {', '.join(family_config['parents'])}")
    print("-" * 50)
    
    # Simulate a schedule change scenario
    print("\n🚨 SCENARIO: Maya's soccer practice is suddenly canceled")
    print("Time: 3:00 PM (30 minutes before pickup)")
    print("-" * 50)
    
    # Create schedule change event
    schedule_change = ScheduleChange(
        activity_id="soccer_practice_001",
        change_type="cancellation",
        original_time=datetime.now() + timedelta(minutes=30),
        original_location=Location(
            name="City Sports Complex",
            address="123 Sports Ave",
            latitude=37.7749,
            longitude=-122.4194
        ),
        reason="Weather conditions - heavy rain",
        reported_by="child_maya",
        timestamp=datetime.now()
    )
    
    # Handle the schedule change
    print("\n📱 Child Agent: 'Soccer practice canceled due to rain'")
    print("🤖 Coordinator: Processing schedule change...")
    
    try:
        # Process coordination
        response = await coordinator.handle_schedule_change(schedule_change)
        
        print("\n✅ Coordination Complete!")
        print("-" * 50)
        
        if response.proposed_arrangement:
            arrangement = response.proposed_arrangement
            print(f"📋 Arrangement Details:")
            print(f"   • Assigned to: {arrangement.assigned_to}")
            print(f"   • Pickup time: {arrangement.pickup_time.strftime('%I:%M %p')}")
            print(f"   • Location: {arrangement.pickup_location.name}")
            print(f"   • Estimated travel time: {arrangement.estimated_travel_time} minutes")
            print(f"   • Confirmed: {'Yes' if arrangement.confirmed else 'Pending'}")
            print(f"   • Confidence: {response.confidence_score * 100:.0f}%")
            
            if arrangement.backup_options:
                print(f"   • Backup options: {', '.join(arrangement.backup_options)}")
        else:
            print("⚠️ Unable to arrange pickup automatically")
            print(f"   Reason: {response.reasoning}")
    
    except Exception as e:
        print(f"\n❌ Error during coordination: {e}")
    
    print("\n" + "=" * 50)
    print("Demonstration Complete")
    print("=" * 50)

async def simulate_multiple_scenarios():
    """Simulate multiple coordination scenarios"""
    
    print("\n" + "=" * 50)
    print("Running Multiple Scenarios")
    print("=" * 50)
    
    family_config = {
        'family_name': 'Smith',
        'children': ['Emma', 'Oliver', 'Sophia'],
        'parents': ['Sarah', 'John'],
        'guardians': [],
        'preferences': {
            'max_travel_time': 25,
            'preferred_pickup_buffer': 15,
            'allow_automated_decisions': False,
            'require_confirmation': True
        }
    }
    
    coordinator = FamilyFlowCoordinator(family_config)
    
    scenarios = [
        {
            'name': 'Morning Practice Cancellation',
            'child': 'Emma',
            'activity': 'swimming_practice',
            'time_until': 45,  # minutes
            'reason': 'Pool maintenance'
        },
        {
            'name': 'After-school Activity Delay',
            'child': 'Oliver',
            'activity': 'chess_club',
            'time_until': 60,
            'reason': 'Teacher running late'
        },
        {
            'name': 'Emergency Early Dismissal',
            'child': 'Sophia',
            'activity': 'school',
            'time_until': 15,  # Urgent!
            'reason': 'Power outage at school'
        }
    ]
    
    for i, scenario in enumerate(scenarios, 1):
        print(f"\n{'='*30}")
        print(f"Scenario {i}: {scenario['name']}")
        print(f"Child: {scenario['child']}")
        print(f"Time until pickup: {scenario['time_until']} minutes")
        print(f"Reason: {scenario['reason']}")
        print(f"{'='*30}")
        
        change = ScheduleChange(
            activity_id=f"{scenario['activity']}_{i:03d}",
            change_type="cancellation" if scenario['time_until'] < 30 else "delay",
            original_time=datetime.now() + timedelta(minutes=scenario['time_until']),
            original_location=Location(name=f"{scenario['child']}'s Activity Location"),
            reason=scenario['reason'],
            reported_by=f"child_{scenario['child'].lower()}",
            timestamp=datetime.now()
        )
        
        try:
            response = await coordinator.handle_schedule_change(change)
            
            if response.proposed_arrangement:
                print(f"✅ Pickup arranged: {response.proposed_arrangement.assigned_to}")
                print(f"   Confidence: {response.confidence_score * 100:.0f}%")
            else:
                print(f"⚠️ Manual intervention needed: {response.reasoning}")
        
        except Exception as e:
            print(f"❌ Error: {e}")
        
        # Small delay between scenarios
        await asyncio.sleep(1)
    
    print("\n" + "=" * 50)
    print("All Scenarios Complete")
    print("=" * 50)

def run_interactive_demo():
    """Run an interactive demonstration"""
    print("\n" + "=" * 50)
    print("FamilyFlow Interactive Demo")
    print("=" * 50)
    
    # Get family information
    print("\nLet's set up your family:")
    family_name = input("Family name: ") or "TestFamily"
    
    children = []
    print("\nEnter children's names (press Enter when done):")
    while True:
        child = input(f"Child {len(children) + 1}: ")
        if not child:
            break
        children.append(child)
    
    if not children:
        children = ['Child1']
    
    parents = []
    print("\nEnter parents' names (press Enter when done):")
    while True:
        parent = input(f"Parent {len(parents) + 1}: ")
        if not parent:
            break
        parents.append(parent)
    
    if not parents:
        parents = ['Parent1', 'Parent2']
    
    family_config = {
        'family_name': family_name,
        'children': children,
        'parents': parents,
        'guardians': [],
        'preferences': Config.DEFAULT_PREFERENCES
    }
    
    print("\n" + "-" * 50)
    print("Family Configuration:")
    print(f"  Family: {family_name}")
    print(f"  Children: {', '.join(children)}")
    print(f"  Parents: {', '.join(parents)}")
    print("-" * 50)
    
    # Simulate an event
    print("\nSelect a scenario:")
    print("1. Activity cancellation (urgent)")
    print("2. Schedule delay (routine)")
    print("3. Location change")
    
    choice = input("\nChoice (1-3): ") or "1"
    
    child_name = children[0]
    
    if choice == "1":
        change_type = "cancellation"
        reason = "Activity canceled unexpectedly"
        time_delta = 20
    elif choice == "2":
        change_type = "delay"
        reason = "Activity delayed by 30 minutes"
        time_delta = 60
    else:
        change_type = "location_change"
        reason = "Activity moved to different location"
        time_delta = 45
    
    print(f"\n🚨 Simulating: {child_name}'s activity {change_type}")
    print(f"   Reason: {reason}")
    print(f"   Time until pickup: {time_delta} minutes")
    
    # Create and run coordinator
    coordinator = FamilyFlowCoordinator(family_config)
    
    schedule_change = ScheduleChange(
        activity_id="activity_001",
        change_type=change_type,
        original_time=datetime.now() + timedelta(minutes=time_delta),
        original_location=Location(name="Activity Center"),
        reason=reason,
        reported_by=f"child_{child_name.lower()}",
        timestamp=datetime.now()
    )
    
    # Run async coordination
    response = asyncio.run(coordinator.handle_schedule_change(schedule_change))
    
    print("\n" + "=" * 50)
    print("Coordination Result:")
    print("=" * 50)
    
    if response.proposed_arrangement:
        arr = response.proposed_arrangement
        print(f"✅ Success! Pickup arranged")
        print(f"   • Assigned to: {arr.assigned_to}")
        print(f"   • Pickup time: {arr.pickup_time.strftime('%I:%M %p')}")
        print(f"   • Confidence: {response.confidence_score * 100:.0f}%")
    else:
        print(f"⚠️ Manual coordination needed")
        print(f"   • Reason: {response.reasoning}")

if __name__ == "__main__":
    # Check configuration
    if not Config.validate_config():
        print("\n⚠️ Warning: Missing configuration values")
        print("Please set up your .env file with:")
        print("  - OPENAI_API_KEY")
        print("  - CONVEX_URL")
        print("  - CONVEX_DEPLOY_KEY (optional)")
        print("\nContinuing with demo mode...\n")
    
    # Run main demonstration
    print("\nSelect demo mode:")
    print("1. Basic demonstration")
    print("2. Multiple scenarios")
    print("3. Interactive demo")
    
    choice = input("\nChoice (1-3): ") or "1"
    
    if choice == "1":
        asyncio.run(main())
    elif choice == "2":
        asyncio.run(simulate_multiple_scenarios())
    else:
        run_interactive_demo()