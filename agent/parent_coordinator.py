"""Parent-to-Parent Coordination System using CrewAI and Gemini"""

from crewai import Agent, Task, Crew, Process
from langchain_google_genai import ChatGoogleGenerativeAI
import yaml
import os
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()

class ParentCoordinationSystem:
    """Core system for coordinating pickups between parents only"""
    
    def __init__(self, config_file: str = 'configs/family_config.yaml'):
        """Initialize the coordination system with family configuration"""
        
        # Load family configuration
        if os.path.exists(config_file):
            with open(config_file, 'r') as f:
                self.family_config = yaml.safe_load(f)
        else:
            raise FileNotFoundError(f"Family configuration not found: {config_file}")
        
        # Initialize Gemini LLM
        self.gemini_llm = ChatGoogleGenerativeAI(
            model="gemini-pro",
            google_api_key=os.getenv("GEMINI_API_KEY"),
            temperature=0.3  # Lower temperature for consistent decisions
        )
        
        # Create agents based on family configuration
        self.create_agents()
        
        print(f"✅ Coordination system initialized for: {self.family_config['family_name']}")
    
    def create_agents(self):
        """Create dynamic agents based on family configuration"""
        
        # Extract parent names for easy reference
        self.parent1 = self.family_config['parents'][0]
        self.parent2 = self.family_config['parents'][1]
        
        # Create Family Coordinator Agent
        self.coordinator = Agent(
            role="Family Pickup Coordinator",
            goal=f"""Coordinate pickup logistics between {self.parent1['name']} and {self.parent2['name']} 
                    for {len(self.family_config['children'])} children. Make intelligent decisions based on 
                    work schedules, preferences, and logistics.""",
            backstory=f"""You are an intelligent coordinator for {self.family_config['family_name']}. 
                         You understand that {self.parent1['name']} has a {self.parent1['work_schedule']} schedule 
                         with {self.parent1['pickup_preference']} pickup preference, while {self.parent2['name']} 
                         has a {self.parent2['work_schedule']} schedule with {self.parent2['pickup_preference']} 
                         pickup preference. You optimize pickups considering child preferences and parent availability.""",
            llm=self.gemini_llm,
            verbose=True,
            allow_delegation=False,
            max_iter=3
        )
        
        # Create Parent Availability Agents
        self.parent1_agent = Agent(
            role=f"{self.parent1['name']}'s Availability Manager",
            goal=f"""Assess {self.parent1['name']}'s availability for pickups based on their 
                    {self.parent1['work_schedule']} work schedule.""",
            backstory=f"""{self.parent1['name']} works a {self.parent1['work_schedule']} schedule and 
                         prefers {self.parent1['pickup_preference']} pickup arrangements. Consider work 
                         commitments and travel time when assessing availability.""",
            llm=self.gemini_llm,
            verbose=False,
            allow_delegation=False,
            max_iter=2
        )
        
        self.parent2_agent = Agent(
            role=f"{self.parent2['name']}'s Availability Manager",
            goal=f"""Assess {self.parent2['name']}'s availability for pickups based on their 
                    {self.parent2['work_schedule']} work schedule.""",
            backstory=f"""{self.parent2['name']} works a {self.parent2['work_schedule']} schedule and 
                         prefers {self.parent2['pickup_preference']} pickup arrangements. Consider work 
                         commitments and travel time when assessing availability.""",
            llm=self.gemini_llm,
            verbose=False,
            allow_delegation=False,
            max_iter=2
        )
        
        # Create Child Activity Monitor Agents
        self.child_agents = []
        for child in self.family_config['children']:
            activities_str = ", ".join([a['name'] for a in child['activities']]) if child['activities'] else "no scheduled activities"
            
            agent = Agent(
                role=f"{child['name']}'s Activity Monitor",
                goal=f"""Monitor {child['name']}'s activities and report any changes or cancellations.""",
                backstory=f"""{child['name']} is {child['age']} years old and participates in {activities_str}. 
                             {f"They prefer pickup by {child['preferred_pickup_parent']}." if child.get('preferred_pickup_parent') else "They have no parent preference for pickup."}""",
                llm=self.gemini_llm,
                verbose=False,
                allow_delegation=False,
                max_iter=2
            )
            self.child_agents.append(agent)
    
    def analyze_parent_availability(self, pickup_time: str, pickup_day: str) -> Dict[str, Any]:
        """Analyze which parent is more available for a specific pickup"""
        
        analysis = {
            self.parent1['name']: {
                'available': False,
                'score': 0,
                'reasoning': ''
            },
            self.parent2['name']: {
                'available': False,
                'score': 0,
                'reasoning': ''
            }
        }
        
        # Parse pickup time
        hour = int(pickup_time.split(':')[0])
        
        # Analyze Parent 1
        if self.parent1['work_schedule'] == '9-5_weekdays' and pickup_day in ['monday', 'tuesday', 'wednesday', 'thursday', 'friday']:
            if hour < 17:
                analysis[self.parent1['name']]['available'] = False
                analysis[self.parent1['name']]['reasoning'] = f"Working until 5pm"
            else:
                analysis[self.parent1['name']]['available'] = True
                analysis[self.parent1['name']]['score'] = 70
                analysis[self.parent1['name']]['reasoning'] = f"Available after work"
        elif self.parent1['work_schedule'] == 'flexible':
            analysis[self.parent1['name']]['available'] = True
            analysis[self.parent1['name']]['score'] = 90
            analysis[self.parent1['name']]['reasoning'] = f"Flexible schedule allows pickup"
        elif self.parent1['work_schedule'] == 'work_from_home':
            analysis[self.parent1['name']]['available'] = True
            analysis[self.parent1['name']]['score'] = 95
            analysis[self.parent1['name']]['reasoning'] = f"Working from home, can handle pickup"
        
        # Analyze Parent 2
        if self.parent2['work_schedule'] == '9-5_weekdays' and pickup_day in ['monday', 'tuesday', 'wednesday', 'thursday', 'friday']:
            if hour < 17:
                analysis[self.parent2['name']]['available'] = False
                analysis[self.parent2['name']]['reasoning'] = f"Working until 5pm"
            else:
                analysis[self.parent2['name']]['available'] = True
                analysis[self.parent2['name']]['score'] = 70
                analysis[self.parent2['name']]['reasoning'] = f"Available after work"
        elif self.parent2['work_schedule'] == 'flexible':
            analysis[self.parent2['name']]['available'] = True
            analysis[self.parent2['name']]['score'] = 90
            analysis[self.parent2['name']]['reasoning'] = f"Flexible schedule allows pickup"
        elif self.parent2['work_schedule'] == 'work_from_home':
            analysis[self.parent2['name']]['available'] = True
            analysis[self.parent2['name']]['score'] = 95
            analysis[self.parent2['name']]['reasoning'] = f"Working from home, can handle pickup"
        
        # Adjust scores based on pickup preferences
        if self.parent1['pickup_preference'] == 'anytime':
            analysis[self.parent1['name']]['score'] += 10
        elif self.parent1['pickup_preference'] == 'limited':
            analysis[self.parent1['name']]['score'] -= 20
            
        if self.parent2['pickup_preference'] == 'anytime':
            analysis[self.parent2['name']]['score'] += 10
        elif self.parent2['pickup_preference'] == 'limited':
            analysis[self.parent2['name']]['score'] -= 20
        
        return analysis
    
    def coordinate_single_pickup(self, child_name: str, activity_name: str, 
                                pickup_time: str, pickup_day: str, 
                                reason: str = "activity cancelled") -> Dict[str, Any]:
        """Coordinate a single pickup between parents"""
        
        print(f"\n🔄 Coordinating pickup for {child_name}")
        print(f"   Activity: {activity_name} ({reason})")
        print(f"   Time: {pickup_time} on {pickup_day}")
        
        # Get child preferences
        child_data = next((c for c in self.family_config['children'] if c['name'] == child_name), None)
        preferred_parent = child_data.get('preferred_pickup_parent') if child_data else None
        
        # Analyze parent availability
        availability = self.analyze_parent_availability(pickup_time, pickup_day)
        
        # Create coordination task
        coordination_task = Task(
            description=f"""
            Coordinate pickup for {child_name} at {pickup_time} on {pickup_day}.
            Reason: {activity_name} {reason}
            
            Parent Availability Analysis:
            - {self.parent1['name']}: {availability[self.parent1['name']]['reasoning']}
              Available: {availability[self.parent1['name']]['available']}
              Score: {availability[self.parent1['name']]['score']}
            
            - {self.parent2['name']}: {availability[self.parent2['name']]['reasoning']}
              Available: {availability[self.parent2['name']]['available']}
              Score: {availability[self.parent2['name']]['score']}
            
            Child Preference: {preferred_parent if preferred_parent else 'No preference'}
            
            Make a decision on:
            1. Which parent should handle the pickup
            2. What time they should leave to arrive on time
            3. Any adjustments needed to their schedule
            
            Generate a clear coordination message for both parents.
            """,
            agent=self.coordinator,
            expected_output="Parent assignment decision and coordination messages"
        )
        
        # Create crew with relevant agents
        crew = Crew(
            agents=[self.coordinator, self.parent1_agent, self.parent2_agent],
            tasks=[coordination_task],
            process=Process.sequential,
            verbose=True
        )
        
        # Execute coordination
        result = crew.kickoff()
        
        # Parse result and create structured response
        best_parent = None
        if availability[self.parent1['name']]['available'] and availability[self.parent2['name']]['available']:
            # Both available - choose based on score and preference
            if preferred_parent and availability[preferred_parent]['available']:
                best_parent = preferred_parent
            elif availability[self.parent1['name']]['score'] > availability[self.parent2['name']]['score']:
                best_parent = self.parent1['name']
            else:
                best_parent = self.parent2['name']
        elif availability[self.parent1['name']]['available']:
            best_parent = self.parent1['name']
        elif availability[self.parent2['name']]['available']:
            best_parent = self.parent2['name']
        
        coordination_result = {
            'child': child_name,
            'activity': activity_name,
            'pickup_time': pickup_time,
            'pickup_day': pickup_day,
            'assigned_parent': best_parent,
            'reasoning': availability[best_parent]['reasoning'] if best_parent else "No parent available",
            'parent1_status': availability[self.parent1['name']],
            'parent2_status': availability[self.parent2['name']],
            'messages': {
                self.parent1['name']: f"{self.parent1['name']}: {'You will pick up' if best_parent == self.parent1['name'] else 'No action needed,'} {child_name} at {pickup_time}. {activity_name} was {reason}.",
                self.parent2['name']: f"{self.parent2['name']}: {'You will pick up' if best_parent == self.parent2['name'] else 'No action needed,'} {child_name} at {pickup_time}. {activity_name} was {reason}."
            },
            'crew_output': str(result)
        }
        
        return coordination_result
    
    def coordinate_multiple_pickups(self, pickup_requests: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Coordinate multiple pickups optimizing between parents"""
        
        print(f"\n🔄 Coordinating {len(pickup_requests)} pickups")
        
        # Build comprehensive task description
        requests_str = "\n".join([
            f"- {req['child']}: {req['activity']} at {req['time']} on {req['day']} ({req.get('location', 'TBD')})"
            for req in pickup_requests
        ])
        
        multi_coordination_task = Task(
            description=f"""
            Coordinate multiple pickups between {self.parent1['name']} and {self.parent2['name']}:
            
            Pickup Requests:
            {requests_str}
            
            Parent Schedules:
            - {self.parent1['name']}: {self.parent1['work_schedule']} schedule, {self.parent1['pickup_preference']} pickup
            - {self.parent2['name']}: {self.parent2['work_schedule']} schedule, {self.parent2['pickup_preference']} pickup
            
            Optimization Goals:
            1. Minimize travel time for each parent
            2. Respect child preferences where possible
            3. Balance pickup load between parents
            4. Avoid conflicts and overlaps
            
            Create an optimized pickup plan assigning each pickup to the best parent.
            Consider travel time between locations and parent availability.
            
            Generate clear coordination messages for both parents with their assignments.
            """,
            agent=self.coordinator,
            expected_output="Optimized multi-pickup plan with parent assignments"
        )
        
        crew = Crew(
            agents=[self.coordinator, self.parent1_agent, self.parent2_agent] + self.child_agents[:len(pickup_requests)],
            tasks=[multi_coordination_task],
            process=Process.sequential,
            verbose=True
        )
        
        result = crew.kickoff()
        
        return {
            'pickup_count': len(pickup_requests),
            'requests': pickup_requests,
            'optimization_result': str(result),
            'timestamp': datetime.now().isoformat()
        }
    
    def handle_crisis_situation(self, crisis_details: Dict[str, Any]) -> Dict[str, Any]:
        """Handle situations where one or both parents have conflicts"""
        
        print(f"\n🚨 CRISIS COORDINATION")
        print(f"   Situation: {crisis_details.get('situation', 'Unknown')}")
        
        crisis_task = Task(
            description=f"""
            URGENT CRISIS SITUATION requiring immediate coordination:
            
            Crisis Details:
            - Situation: {crisis_details.get('situation')}
            - {self.parent1['name']} Status: {crisis_details.get('parent1_status', 'Unknown')}
            - {self.parent2['name']} Status: {crisis_details.get('parent2_status', 'Unknown')}
            - Children Needing Pickup: {', '.join(crisis_details.get('affected_children', []))}
            - Time Critical: {crisis_details.get('time_remaining', 'Unknown')} minutes
            
            Find creative solutions:
            1. Can one parent handle all pickups?
            2. Can pickup times be adjusted?
            3. Can one parent leave work early?
            4. Can parents share transportation?
            5. Can activities be rescheduled?
            
            Priority: Ensure all children are picked up safely.
            
            Generate an emergency coordination plan with clear actions for each parent.
            """,
            agent=self.coordinator,
            expected_output="Emergency coordination plan with specific parent actions"
        )
        
        # Use all agents for crisis resolution
        crew = Crew(
            agents=[self.coordinator, self.parent1_agent, self.parent2_agent] + self.child_agents,
            tasks=[crisis_task],
            process=Process.sequential,
            verbose=True
        )
        
        result = crew.kickoff()
        
        return {
            'crisis_type': crisis_details.get('situation'),
            'resolution': str(result),
            'timestamp': datetime.now().isoformat(),
            'priority': 'URGENT'
        }
    
    def get_family_summary(self) -> Dict[str, Any]:
        """Get a summary of the family configuration"""
        
        total_activities = sum(len(child['activities']) for child in self.family_config['children'])
        
        return {
            'family_name': self.family_config['family_name'],
            'parents': [
                f"{p['name']} ({p['work_schedule']}, {p['pickup_preference']})" 
                for p in self.family_config['parents']
            ],
            'children': [
                f"{c['name']} (age {c['age']}, {len(c['activities'])} activities)" 
                for c in self.family_config['children']
            ],
            'total_activities': total_activities,
            'coordination_ready': True
        }