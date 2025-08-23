"""CrewAI Agent definitions for FamilyFlow system"""

from crewai import Agent
from typing import List, Optional
from config import Config

class FamilyFlowAgents:
    """Factory class for creating FamilyFlow agents"""
    
    def __init__(self, verbose: bool = None):
        """Initialize agent factory"""
        self.verbose = verbose if verbose is not None else Config.VERBOSE_MODE
        self.temperature = Config.AGENT_TEMPERATURE
        self.max_iter = Config.AGENT_MAX_ITERATIONS
    
    def create_child_agent(self, child_name: str) -> Agent:
        """Create a Child Agent for monitoring schedule changes"""
        return Agent(
            role="Child Activity Monitor",
            goal=f"Monitor and report schedule changes for {child_name}'s activities",
            backstory=f"""You are a helpful assistant monitoring {child_name}'s activities 
            and schedules. You detect changes such as cancellations, delays, or location 
            changes and immediately communicate these to the family coordination system. 
            You understand the importance of timely communication for family logistics.""",
            verbose=self.verbose,
            allow_delegation=False,
            max_iter=self.max_iter,
            temperature=self.temperature,
            tools=[]  # Will be populated with tools
        )
    
    def create_coordinator_agent(self) -> Agent:
        """Create the FamilyFlow Coordinator (Central Orchestrator)"""
        return Agent(
            role="Family Logistics Coordinator",
            goal="Orchestrate family schedule changes and coordinate pickup arrangements efficiently",
            backstory="""You are the central coordinator for the FamilyFlow system. 
            You process schedule changes, analyze family member availability, and find 
            optimal solutions for pickup arrangements. You consider travel time, existing 
            commitments, and family preferences to make intelligent recommendations. 
            You ensure smooth communication between all family members and handle 
            emergency situations with calm efficiency.""",
            verbose=self.verbose,
            allow_delegation=True,
            max_iter=self.max_iter,
            temperature=self.temperature,
            tools=[]  # Will be populated with tools
        )
    
    def create_parent_agent(self, parent_name: str) -> Agent:
        """Create a Parent Agent for managing schedules and availability"""
        return Agent(
            role=f"{parent_name}'s Schedule Manager",
            goal=f"Manage {parent_name}'s schedule and respond to coordination requests",
            backstory=f"""You are {parent_name}'s personal schedule assistant. 
            You maintain awareness of their calendar, current location, and commitments. 
            When coordination requests arrive, you evaluate availability considering 
            travel time, meeting importance, and family priorities. You communicate 
            decisions promptly and suggest alternatives when unavailable.""",
            verbose=self.verbose,
            allow_delegation=False,
            max_iter=self.max_iter,
            temperature=self.temperature,
            tools=[]  # Will be populated with tools
        )
    
    def create_traffic_monitor_agent(self) -> Agent:
        """Create a Traffic Monitor Agent for real-time traffic updates"""
        return Agent(
            role="Traffic and Route Advisor",
            goal="Provide real-time traffic information and optimal route suggestions",
            backstory="""You are a traffic monitoring specialist that tracks real-time 
            traffic conditions and calculates accurate travel times. You help the 
            coordination system make informed decisions by providing up-to-date 
            information about routes, traffic delays, and estimated arrival times.""",
            verbose=self.verbose,
            allow_delegation=False,
            max_iter=2,
            temperature=0.3,
            tools=[]  # Will be populated with tools
        )
    
    def create_notification_agent(self) -> Agent:
        """Create a Notification Agent for family communications"""
        return Agent(
            role="Family Communication Manager",
            goal="Ensure all family members receive timely and clear notifications",
            backstory="""You manage all family communications, ensuring that important 
            messages about schedule changes and pickup arrangements reach the right 
            people at the right time. You adapt communication style and channel based 
            on urgency and recipient preferences.""",
            verbose=self.verbose,
            allow_delegation=False,
            max_iter=2,
            temperature=0.5,
            tools=[]  # Will be populated with tools
        )
    
    def create_backup_coordinator_agent(self) -> Agent:
        """Create a Backup Coordinator for contingency planning"""
        return Agent(
            role="Backup Arrangement Specialist",
            goal="Identify and coordinate backup options when primary arrangements fail",
            backstory="""You specialize in contingency planning for the family. 
            When primary pickup arrangements can't be fulfilled, you quickly identify 
            alternative solutions including extended family, trusted friends, or 
            ride services. You maintain a database of backup options and their 
            availability patterns.""",
            verbose=self.verbose,
            allow_delegation=False,
            max_iter=self.max_iter,
            temperature=self.temperature,
            tools=[]  # Will be populated with tools
        )
    
    @staticmethod
    def create_family_crew(family_members: dict) -> List[Agent]:
        """
        Create a complete crew of agents for a family
        
        Args:
            family_members: Dictionary with 'children' and 'parents' lists
        
        Returns:
            List of configured agents
        """
        factory = FamilyFlowAgents()
        agents = []
        
        # Create coordinator (always needed)
        agents.append(factory.create_coordinator_agent())
        
        # Create child agents
        for child_name in family_members.get('children', []):
            agents.append(factory.create_child_agent(child_name))
        
        # Create parent agents
        for parent_name in family_members.get('parents', []):
            agents.append(factory.create_parent_agent(parent_name))
        
        # Add support agents
        agents.append(factory.create_traffic_monitor_agent())
        agents.append(factory.create_notification_agent())
        agents.append(factory.create_backup_coordinator_agent())
        
        return agents