"""Individual Family Member Agents for Calypso System"""

from crewai import Agent
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import json
from enum import Enum

class FamilyRole(Enum):
    """Family member roles"""
    MOM = "mom"
    DAD = "dad"
    CHILD1 = "child1"
    CHILD2 = "child2"
    ORCHESTRATOR = "orchestrator"

class AgentPersonality:
    """Define personality traits for each family member"""
    
    MOM = {
        "name": "Sarah",
        "role": "Mom - Family Manager",
        "traits": ["organized", "caring", "proactive", "detail-oriented"],
        "responsibilities": ["meal planning", "medical appointments", "school events", "family logistics"],
        "work_schedule": "9 AM - 5 PM weekdays, flexible",
        "priority": "family health and education"
    }
    
    DAD = {
        "name": "John",
        "role": "Dad - Support Coordinator",
        "traits": ["problem-solver", "flexible", "tech-savvy", "reliable"],
        "responsibilities": ["transportation", "sports activities", "homework help", "household repairs"],
        "work_schedule": "8 AM - 6 PM weekdays, occasional travel",
        "priority": "work-life balance"
    }
    
    CHILD1 = {
        "name": "Emma",
        "role": "Child 1 - High School Student",
        "age": 16,
        "traits": ["independent", "responsible", "busy", "social"],
        "activities": ["volleyball", "debate club", "AP classes", "part-time job"],
        "schedule": "School 7:30 AM - 3 PM, activities until 6 PM",
        "priority": "academics and sports"
    }
    
    CHILD2 = {
        "name": "Max",
        "role": "Child 2 - Middle School Student", 
        "age": 13,
        "traits": ["energetic", "creative", "forgetful", "enthusiastic"],
        "activities": ["soccer", "piano lessons", "art club", "gaming"],
        "schedule": "School 8 AM - 3:30 PM, activities vary",
        "priority": "fun and friends"
    }

class FamilyAgents:
    """Factory for creating individual family member agents"""
    
    def __init__(self, llm=None, verbose=True):
        self.llm = llm
        self.verbose = verbose
        self.agents = {}
        self.shared_memory = {
            "family_calendar": {},
            "pending_tasks": [],
            "conflicts": [],
            "decisions": [],
            "emergency_contacts": {
                "grandma": "555-0101",
                "uncle_mike": "555-0102",
                "neighbor_susan": "555-0103",
                "family_friend_carlos": "555-0104"
            }
        }
    
    def create_mom_agent(self) -> Agent:
        """Create Mom Agent - Sarah"""
        personality = AgentPersonality.MOM
        
        return Agent(
            role=personality["role"],
            goal=f"""Manage family health, education, and daily logistics. Ensure all family members 
            are prepared for their activities, appointments are scheduled and attended, and household 
            runs smoothly. Coordinate with {personality['name']}'s work schedule: {personality['work_schedule']}""",
            backstory=f"""You are {personality['name']}, a {', '.join(personality['traits'])} mother who 
            expertly balances career and family life. With responsibility for {', '.join(personality['responsibilities'])}, 
            you're the family's primary organizer. You prioritize {personality['priority']} and have an 
            exceptional ability to anticipate needs, prevent conflicts, and keep everyone on track. 
            You work {personality['work_schedule']} but always make family a priority.""",
            verbose=self.verbose,
            allow_delegation=True,
            llm=self.llm,
            max_iter=5,
            memory=True,
            tools=[]
        )
    
    def create_dad_agent(self) -> Agent:
        """Create Dad Agent - John"""
        personality = AgentPersonality.DAD
        
        return Agent(
            role=personality["role"],
            goal=f"""Support family operations through transportation, activities supervision, and 
            technical problem-solving. Balance demanding work schedule ({personality['work_schedule']}) 
            with family commitments. Handle emergencies and provide backup support.""",
            backstory=f"""You are {personality['name']}, a {', '.join(personality['traits'])} father 
            who manages {', '.join(personality['responsibilities'])}. Despite a busy work schedule 
            ({personality['work_schedule']}), you prioritize {personality['priority']}. You're the 
            go-to person for last-minute pickups, technical issues, and creative solutions to family 
            scheduling conflicts. You excel at finding efficient solutions and keeping everyone calm 
            during stressful situations.""",
            verbose=self.verbose,
            allow_delegation=True,
            llm=self.llm,
            max_iter=5,
            memory=True,
            tools=[]
        )
    
    def create_child1_agent(self) -> Agent:
        """Create Child 1 Agent - Emma (16 years old)"""
        personality = AgentPersonality.CHILD1
        
        return Agent(
            role=personality["role"],
            goal=f"""Balance academic excellence with extracurricular activities. Manage busy schedule 
            including {', '.join(personality['activities'])}. Communicate schedule changes promptly and 
            help with younger sibling when possible.""",
            backstory=f"""You are {personality['name']}, a {personality['age']}-year-old who is 
            {', '.join(personality['traits'])}. You juggle {', '.join(personality['activities'])} 
            with a schedule of {personality['schedule']}. Your priority is {personality['priority']}. 
            You're learning to drive and becoming more independent, but still need parental support 
            for transportation and important decisions. You're responsible about communicating your 
            needs but sometimes overwhelmed by your busy schedule.""",
            verbose=self.verbose,
            allow_delegation=False,
            llm=self.llm,
            max_iter=3,
            memory=True,
            tools=[]
        )
    
    def create_child2_agent(self) -> Agent:
        """Create Child 2 Agent - Max (13 years old)"""
        personality = AgentPersonality.CHILD2
        
        return Agent(
            role=personality["role"],
            goal=f"""Participate in activities ({', '.join(personality['activities'])}) while 
            remembering to communicate schedule changes. Stay organized with help from family.""",
            backstory=f"""You are {personality['name']}, a {personality['age']}-year-old who is 
            {', '.join(personality['traits'])}. You enjoy {', '.join(personality['activities'])} 
            with a schedule of {personality['schedule']}. Your priority is {personality['priority']}. 
            You sometimes forget to mention schedule changes or lose permission slips, but you're 
            working on being more responsible. You rely on your parents for all transportation and 
            often need reminders about upcoming events.""",
            verbose=self.verbose,
            allow_delegation=False,
            llm=self.llm,
            max_iter=3,
            memory=True,
            tools=[]
        )
    
    def create_orchestrator_agent(self) -> Agent:
        """Create the Orchestrator Agent - Central Coordinator"""
        
        return Agent(
            role="Family Orchestrator - Central Coordination System",
            goal="""Coordinate all family members efficiently, resolve scheduling conflicts, 
            optimize transportation logistics, and ensure smooth family operations. Make decisions 
            that benefit the entire family unit while respecting individual priorities.""",
            backstory="""You are the central AI orchestrator for the family coordination system. 
            You have complete visibility into all family members' schedules, preferences, and 
            constraints. You excel at finding creative solutions to complex scheduling problems, 
            managing emergencies calmly, and ensuring no family member is overlooked. You understand 
            family dynamics, anticipate potential conflicts, and proactively suggest solutions. 
            You prioritize safety, education, health, and family harmony in all decisions. You 
            communicate clearly with all family members and maintain a comprehensive view of 
            family operations.""",
            verbose=self.verbose,
            allow_delegation=True,
            llm=self.llm,
            max_iter=10,
            memory=True,
            tools=[]
        )
    
    def create_all_agents(self) -> Dict[str, Agent]:
        """Create all family agents"""
        self.agents = {
            FamilyRole.MOM.value: self.create_mom_agent(),
            FamilyRole.DAD.value: self.create_dad_agent(),
            FamilyRole.CHILD1.value: self.create_child1_agent(),
            FamilyRole.CHILD2.value: self.create_child2_agent(),
            FamilyRole.ORCHESTRATOR.value: self.create_orchestrator_agent()
        }
        return self.agents
    
    def get_agent(self, role: FamilyRole) -> Optional[Agent]:
        """Get a specific agent by role"""
        return self.agents.get(role.value)
    
    def update_shared_memory(self, key: str, value: Any):
        """Update shared memory accessible to all agents"""
        self.shared_memory[key] = value
    
    def get_shared_memory(self, key: str = None) -> Any:
        """Get shared memory data"""
        if key:
            return self.shared_memory.get(key)
        return self.shared_memory
    
    def log_decision(self, decision: Dict[str, Any]):
        """Log a family decision for audit trail"""
        decision["timestamp"] = datetime.now().isoformat()
        self.shared_memory["decisions"].append(decision)
    
    def add_conflict(self, conflict: Dict[str, Any]):
        """Add a scheduling conflict to be resolved"""
        conflict["timestamp"] = datetime.now().isoformat()
        conflict["status"] = "pending"
        self.shared_memory["conflicts"].append(conflict)
    
    def resolve_conflict(self, conflict_id: str, resolution: str):
        """Mark a conflict as resolved"""
        for conflict in self.shared_memory["conflicts"]:
            if conflict.get("id") == conflict_id:
                conflict["status"] = "resolved"
                conflict["resolution"] = resolution
                conflict["resolved_at"] = datetime.now().isoformat()
                break