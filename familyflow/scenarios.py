"""Progressive Scenario Implementations for FamilyFlow"""

from parent_coordinator import ParentCoordinationSystem
from typing import Dict, Any, List
import json
from datetime import datetime

class Scenario1_SingleCancellation:
    """Scenario 1: Handle single activity cancellation - Basic coordination between two parents"""
    
    def __init__(self, coordinator: ParentCoordinationSystem):
        self.coordinator = coordinator
        self.scenario_name = "Single Activity Cancellation"
        self.complexity = "Basic"
    
    def run(self) -> Dict[str, Any]:
        """Execute single cancellation scenario"""
        
        print("\n" + "="*60)
        print(f"   SCENARIO 1: {self.scenario_name}")
        print("="*60)
        
        # Get first child with activities
        children = self.coordinator.family_config['children']
        if not children or not children[0]['activities']:
            return {
                'error': 'No children with activities found in configuration',
                'scenario': self.scenario_name
            }
        
        child = children[0]
        activity = child['activities'][0] if child['activities'] else None
        
        if not activity:
            return {
                'error': 'No activities found for child',
                'scenario': self.scenario_name
            }
        
        print(f"\n📅 Scenario Setup:")
        print(f"   • Child: {child['name']} (age {child['age']})")
        print(f"   • Activity: {activity['name']} on {activity['day']}")
        print(f"   • Normal time: {activity['time']}")
        print(f"   • Location: {activity['location']}")
        print(f"   • Status: CANCELLED")
        
        # Extract pickup time from activity time (use start time)
        pickup_time = activity['time'].split('-')[0] if '-' in activity['time'] else activity['time']
        
        # Coordinate the pickup
        result = self.coordinator.coordinate_single_pickup(
            child_name=child['name'],
            activity_name=activity['name'],
            pickup_time=pickup_time,
            pickup_day=activity['day'],
            reason="cancelled due to weather"
        )
        
        # Display results
        print(f"\n✅ Coordination Complete:")
        print(f"   • Assigned Parent: {result['assigned_parent']}")
        print(f"   • Reasoning: {result['reasoning']}")
        
        print(f"\n📱 Parent Messages:")
        for parent, message in result['messages'].items():
            print(f"   {message}")
        
        return {
            'scenario': self.scenario_name,
            'complexity': self.complexity,
            'success': result['assigned_parent'] is not None,
            'result': result
        }

class Scenario2_MultiChild:
    """Scenario 2: Coordinate multiple children with overlapping activities"""
    
    def __init__(self, coordinator: ParentCoordinationSystem):
        self.coordinator = coordinator
        self.scenario_name = "Multiple Children Coordination"
        self.complexity = "Moderate"
    
    def run(self) -> Dict[str, Any]:
        """Execute multi-child coordination scenario"""
        
        print("\n" + "="*60)
        print(f"   SCENARIO 2: {self.scenario_name}")
        print("="*60)
        
        children = self.coordinator.family_config['children']
        
        # Build pickup requests for multiple children
        pickup_requests = []
        
        # Simulate overlapping pickups on the same day
        if len(children) >= 2:
            # Child 1: Activity cancelled, needs early pickup
            if children[0]['activities']:
                activity1 = children[0]['activities'][0]
                pickup_requests.append({
                    'child': children[0]['name'],
                    'activity': f"{activity1['name']} (cancelled)",
                    'time': activity1['time'].split('-')[0],
                    'day': activity1['day'],
                    'location': activity1['location']
                })
            
            # Child 2: Different activity at overlapping time
            if len(children) > 1 and children[1]['activities']:
                activity2 = children[1]['activities'][0]
                # Modify time to create overlap
                pickup_requests.append({
                    'child': children[1]['name'],
                    'activity': activity2['name'],
                    'time': "16:30",  # Overlapping time
                    'day': activity1['day'] if 'activity1' in locals() else 'tuesday',
                    'location': activity2['location']
                })
        
        if not pickup_requests:
            # Fallback: Create synthetic requests
            pickup_requests = [
                {
                    'child': 'Emma',
                    'activity': 'Soccer (cancelled)',
                    'time': '16:00',
                    'day': 'tuesday',
                    'location': 'Community Park'
                },
                {
                    'child': 'Jake',
                    'activity': 'Swimming',
                    'time': '16:30',
                    'day': 'tuesday',
                    'location': 'Aquatic Center'
                }
            ]
        
        print(f"\n📅 Scenario Setup:")
        print(f"   • Number of pickups: {len(pickup_requests)}")
        print(f"   • Overlapping times: Yes")
        print(f"\n   Pickup Details:")
        for req in pickup_requests:
            print(f"   • {req['child']}: {req['activity']} at {req['time']} ({req['location']})")
        
        # Coordinate multiple pickups
        result = self.coordinator.coordinate_multiple_pickups(pickup_requests)
        
        print(f"\n✅ Multi-Child Coordination Complete")
        print(f"   • Pickups coordinated: {result['pickup_count']}")
        print(f"\n📋 Optimization Result:")
        print(f"{result['optimization_result'][:500]}...")  # Show first 500 chars
        
        return {
            'scenario': self.scenario_name,
            'complexity': self.complexity,
            'pickup_count': result['pickup_count'],
            'result': result
        }

class Scenario3_Crisis:
    """Scenario 3: Handle crisis when one or both parents unavailable"""
    
    def __init__(self, coordinator: ParentCoordinationSystem):
        self.coordinator = coordinator
        self.scenario_name = "Parent Unavailability Crisis"
        self.complexity = "Complex"
    
    def run(self) -> Dict[str, Any]:
        """Execute crisis management scenario"""
        
        print("\n" + "="*60)
        print(f"   SCENARIO 3: {self.scenario_name}")
        print("="*60)
        
        # Get family members for crisis
        parents = self.coordinator.family_config['parents']
        children = self.coordinator.family_config['children']
        
        # Define crisis situation
        crisis_details = {
            'situation': 'Both parents have conflicts',
            'parent1_status': f"{parents[0]['name']} stuck in important meeting until 7pm",
            'parent2_status': f"{parents[1]['name']}'s car broke down, no transportation",
            'affected_children': [child['name'] for child in children],
            'time_remaining': 45,
            'pickups_needed': []
        }
        
        # Add pickup needs
        for child in children:
            if child['activities']:
                activity = child['activities'][0]
                crisis_details['pickups_needed'].append({
                    'child': child['name'],
                    'activity': activity['name'],
                    'time': activity['time'].split('-')[1] if '-' in activity['time'] else '17:00',
                    'location': activity['location']
                })
        
        print(f"\n🚨 Crisis Details:")
        print(f"   • Situation: {crisis_details['situation']}")
        print(f"   • {parents[0]['name']}: {crisis_details['parent1_status']}")
        print(f"   • {parents[1]['name']}: {crisis_details['parent2_status']}")
        print(f"   • Time until pickup: {crisis_details['time_remaining']} minutes")
        print(f"   • Children affected: {', '.join(crisis_details['affected_children'])}")
        
        # Handle crisis
        result = self.coordinator.handle_crisis_situation(crisis_details)
        
        print(f"\n✅ Crisis Resolution:")
        print(f"   • Priority: {result['priority']}")
        print(f"\n📋 Emergency Plan:")
        print(f"{result['resolution'][:600]}...")  # Show first 600 chars
        
        return {
            'scenario': self.scenario_name,
            'complexity': self.complexity,
            'crisis_type': result['crisis_type'],
            'result': result
        }

class ScenarioProgressionTest:
    """Test all scenarios in progression"""
    
    def __init__(self, config_file: str):
        self.coordinator = ParentCoordinationSystem(config_file)
        self.scenarios = [
            Scenario1_SingleCancellation(self.coordinator),
            Scenario2_MultiChild(self.coordinator),
            Scenario3_Crisis(self.coordinator)
        ]
        self.results = []
    
    def run_all_scenarios(self):
        """Run all scenarios in sequence"""
        
        print("\n" + "="*70)
        print("   FamilyFlow Scenario Progression Test")
        print("="*70)
        
        # Display family summary
        summary = self.coordinator.get_family_summary()
        print(f"\nFamily: {summary['family_name']}")
        print(f"Parents: {', '.join(summary['parents'])}")
        print(f"Children: {', '.join(summary['children'])}")
        print(f"Total Activities: {summary['total_activities']}")
        
        # Run each scenario
        for i, scenario in enumerate(self.scenarios, 1):
            print(f"\n{'='*70}")
            print(f"   Running Scenario {i} of {len(self.scenarios)}")
            print(f"{'='*70}")
            
            try:
                result = scenario.run()
                self.results.append(result)
                
                # Pause between scenarios
                input(f"\n⏸️  Press Enter to continue to next scenario...")
                
            except Exception as e:
                print(f"\n❌ Error in scenario: {e}")
                self.results.append({
                    'scenario': scenario.scenario_name,
                    'error': str(e)
                })
        
        # Display summary
        self.display_summary()
    
    def display_summary(self):
        """Display test summary"""
        
        print("\n" + "="*70)
        print("   Scenario Test Summary")
        print("="*70)
        
        for i, result in enumerate(self.results, 1):
            print(f"\nScenario {i}: {result.get('scenario', 'Unknown')}")
            print(f"   Complexity: {result.get('complexity', 'Unknown')}")
            
            if 'error' in result:
                print(f"   Status: ❌ Error - {result['error']}")
            elif result.get('success', False) or 'result' in result:
                print(f"   Status: ✅ Complete")
            else:
                print(f"   Status: ⚠️ Partial")
        
        print("\n" + "="*70)
        print("   All scenarios completed!")
        print("="*70)
    
    def save_results(self, filename: str = "scenario_results.json"):
        """Save results to JSON file"""
        
        # Convert results to serializable format
        serializable_results = []
        for result in self.results:
            serializable = {
                'scenario': result.get('scenario'),
                'complexity': result.get('complexity'),
                'timestamp': datetime.now().isoformat()
            }
            
            # Add relevant fields based on scenario
            if 'success' in result:
                serializable['success'] = result['success']
            if 'pickup_count' in result:
                serializable['pickup_count'] = result['pickup_count']
            if 'crisis_type' in result:
                serializable['crisis_type'] = result['crisis_type']
            if 'error' in result:
                serializable['error'] = result['error']
            
            serializable_results.append(serializable)
        
        with open(filename, 'w') as f:
            json.dump(serializable_results, f, indent=2)
        
        print(f"\n📁 Results saved to: {filename}")