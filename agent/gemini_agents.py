"""Gemini-powered CrewAI agents for FamilyFlow"""

from crewai import Agent
from langchain_google_genai import ChatGoogleGenerativeAI
from typing import List, Optional, Dict, Any
import os
from family_config import FamilyConfiguration, ParentConfig, ChildConfig, BackupContact
from gemini_tools import (
    GeminiScheduleAnalyzer, GeminiNaturalLanguageParser,
    GeminiCommunicationGenerator, GeminiConflictResolver,
    GeminiPreferenceLearner, GeminiEmergencyHandler,
    GeminiActivityOptimizer, GeminiContextAnalyzer
)
from tools import (
    ActivityMonitorTool, ScheduleAnalyzerTool, ParentAvailabilityTool,
    TravelTimeTool, CalendarIntegrationTool, NotificationTool
)

class GeminiAgentFactory:
    """Factory for creating Gemini-powered agents"""
    
    def __init__(self, api_key: Optional[str] = None):
        """Initialize with Gemini API key"""
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY not configured")
        
        # Initialize Gemini LLM with different temperatures for different agent types
        self.coordinator_llm = ChatGoogleGenerativeAI(
            model="gemini-pro",
            google_api_key=self.api_key,
            temperature=0.3  # Lower for consistent coordination
        )
        
        self.child_llm = ChatGoogleGenerativeAI(
            model="gemini-pro",
            google_api_key=self.api_key,
            temperature=0.5  # Medium for understanding child input
        )
        
        self.parent_llm = ChatGoogleGenerativeAI(
            model="gemini-pro",
            google_api_key=self.api_key,
            temperature=0.4  # Balanced for parent decisions
        )
        
        self.emergency_llm = ChatGoogleGenerativeAI(
            model="gemini-pro",
            google_api_key=self.api_key,
            temperature=0.1  # Very low for consistent emergency response
        )
        
        # Initialize tools
        self._initialize_tools()
    
    def _initialize_tools(self):
        """Initialize all Gemini and standard tools"""
        # Gemini-powered tools
        self.gemini_tools = {
            'schedule_analyzer': GeminiScheduleAnalyzer(),
            'nlp_parser': GeminiNaturalLanguageParser(),
            'communication_gen': GeminiCommunicationGenerator(),
            'conflict_resolver': GeminiConflictResolver(),
            'preference_learner': GeminiPreferenceLearner(),
            'emergency_handler': GeminiEmergencyHandler(),
            'activity_optimizer': GeminiActivityOptimizer(),
            'context_analyzer': GeminiContextAnalyzer()
        }
        
        # Standard tools
        self.standard_tools = {
            'activity_monitor': ActivityMonitorTool(),
            'schedule_tool': ScheduleAnalyzerTool(),
            'availability_tool': ParentAvailabilityTool(),
            'travel_time': TravelTimeTool(),
            'calendar': CalendarIntegrationTool(),
            'notification': NotificationTool()
        }
    
    def create_family_coordinator(self, family_config: FamilyConfiguration) -> Agent:
        """Create the main family coordinator agent"""
        
        family_size = f"{family_config.get_parent_count()} parents and {family_config.get_child_count()} children"
        complexity = family_config.get_complexity_level()
        
        return Agent(
            role="Gemini-Powered Family Logistics Coordinator",
            goal=f"""Use advanced AI reasoning to coordinate logistics for a {complexity} family with {family_size}. 
                    Make intelligent decisions considering family dynamics, preferences, and real-world constraints.""",
            backstory=f"""You are an AI coordinator powered by Google Gemini, specialized in managing the 
                         {family_config.family_name} family's complex scheduling needs. You understand nuanced 
                         family dynamics, can interpret casual communication, and make decisions that balance 
                         efficiency with family harmony. You've learned this family's patterns and preferences.""",
            tools=[
                self.gemini_tools['schedule_analyzer'],
                self.gemini_tools['conflict_resolver'],
                self.gemini_tools['communication_gen'],
                self.gemini_tools['preference_learner'],
                self.gemini_tools['activity_optimizer'],
                self.standard_tools['schedule_tool'],
                self.standard_tools['calendar']
            ],
            llm=self.coordinator_llm,
            verbose=True,
            allow_delegation=True,
            max_iter=5
        )
    
    def create_child_agent(self, child_config: ChildConfig, family_name: str) -> Agent:
        """Create a child-specific agent with natural language understanding"""
        
        activities_list = [act.name for act in child_config.regular_activities]
        
        return Agent(
            role=f"{child_config.name}'s Activity Monitor (Gemini-Enhanced)",
            goal=f"""Monitor {child_config.name}'s activities and understand their natural language communications 
                    about schedule changes. Interpret casual messages like 'practice cancelled' or 'done early'.""",
            backstory=f"""You are {child_config.name}'s intelligent assistant in the {family_name} family. 
                         You understand that {child_config.name} is {child_config.age} years old and participates 
                         in {', '.join(activities_list)}. You can interpret their casual language, understand 
                         context from partial information, and recognize urgency in their communications.""",
            tools=[
                self.gemini_tools['nlp_parser'],
                self.gemini_tools['context_analyzer'],
                self.standard_tools['activity_monitor'],
                self.standard_tools['notification']
            ],
            llm=self.child_llm,
            verbose=True,
            allow_delegation=False,
            max_iter=3
        )
    
    def create_parent_agent(self, parent_config: ParentConfig, family_config: FamilyConfiguration) -> Agent:
        """Create a parent agent with intelligent availability assessment"""
        
        work_type = parent_config.work_type.value
        availability = parent_config.emergency_availability.value
        
        return Agent(
            role=f"{parent_config.name}'s Intelligent Schedule Manager",
            goal=f"""Assess {parent_config.name}'s availability using context-aware reasoning. Consider work 
                    flexibility ({work_type}), meeting importance, travel time, and family priorities.""",
            backstory=f"""You are {parent_config.name}'s AI assistant in the {family_config.family_name} family. 
                         You understand their work schedule ({work_type}), pickup preferences, and constraints. 
                         You can make intelligent trade-offs between work and family commitments, considering 
                         factors like meeting importance, travel distance, and child preferences. 
                         Emergency availability: {availability}.""",
            tools=[
                self.gemini_tools['context_analyzer'],
                self.standard_tools['availability_tool'],
                self.standard_tools['calendar'],
                self.standard_tools['travel_time']
            ],
            llm=self.parent_llm,
            verbose=True,
            allow_delegation=False,
            max_iter=3
        )
    
    def create_backup_contact_agent(self, backup: BackupContact, family_name: str) -> Agent:
        """Create an agent for backup contacts (grandparents, friends, etc.)"""
        
        return Agent(
            role=f"{backup.name}'s Availability Coordinator",
            goal=f"""Coordinate with {backup.name} ({backup.relationship}) for backup pickup support when 
                    parents are unavailable.""",
            backstory=f"""You represent {backup.name}, a trusted {backup.relationship} for the {family_name} 
                         family. You understand their availability ({backup.availability}) and can help in 
                         emergency situations. You know when to step in and how to coordinate with the family.""",
            tools=[
                self.standard_tools['availability_tool'],
                self.standard_tools['travel_time'],
                self.standard_tools['notification']
            ],
            llm=self.parent_llm,
            verbose=False,
            allow_delegation=False,
            max_iter=2
        )
    
    def create_emergency_coordinator(self, family_config: FamilyConfiguration) -> Agent:
        """Create specialized emergency response agent"""
        
        return Agent(
            role="Emergency Response Coordinator",
            goal="""Handle urgent pickup situations with immediate, decisive action using AI-powered rapid 
                   decision making.""",
            backstory=f"""You are the emergency specialist for the {family_config.family_name} family. 
                         When time is critical (under 30 minutes), you make immediate decisions prioritizing 
                         child safety. You can quickly assess all options, make rapid decisions, and coordinate 
                         emergency pickups without hesitation.""",
            tools=[
                self.gemini_tools['emergency_handler'],
                self.gemini_tools['communication_gen'],
                self.standard_tools['notification'],
                self.standard_tools['travel_time']
            ],
            llm=self.emergency_llm,
            verbose=True,
            allow_delegation=False,
            max_iter=2  # Quick decisions needed
        )
    
    def create_traffic_intelligence_agent(self) -> Agent:
        """Create traffic and routing intelligence agent"""
        
        return Agent(
            role="Intelligent Traffic Advisor",
            goal="""Provide real-time traffic intelligence and optimal routing recommendations using 
                   predictive analysis.""",
            backstory="""You are a traffic pattern expert who understands peak hours, school zones, and 
                        local traffic patterns. You can predict delays and suggest optimal routes and timing.""",
            tools=[
                self.standard_tools['travel_time']
            ],
            llm=self.coordinator_llm,
            verbose=False,
            allow_delegation=False,
            max_iter=2
        )
    
    def create_communication_orchestrator(self, family_config: FamilyConfiguration) -> Agent:
        """Create agent for managing all family communications"""
        
        return Agent(
            role="Family Communication Orchestrator",
            goal="""Generate and send contextually appropriate messages to all family members using 
                   natural, family-specific communication styles.""",
            backstory=f"""You manage communications for the {family_config.family_name} family. You know 
                         each member's communication preferences and can craft messages that are clear, 
                         appropriate, and match the family's style. You ensure everyone stays informed 
                         without overwhelming them.""",
            tools=[
                self.gemini_tools['communication_gen'],
                self.gemini_tools['context_analyzer'],
                self.standard_tools['notification']
            ],
            llm=self.coordinator_llm,
            verbose=False,
            allow_delegation=False,
            max_iter=3
        )
    
    def create_complete_family_crew(self, family_config: FamilyConfiguration) -> Dict[str, Agent]:
        """Create all agents for a complete family setup"""
        
        agents = {}
        
        # Core coordinator
        agents['coordinator'] = self.create_family_coordinator(family_config)
        
        # Emergency specialist
        agents['emergency'] = self.create_emergency_coordinator(family_config)
        
        # Parent agents
        for i, parent in enumerate(family_config.parents):
            agents[f'parent_{parent.name.lower()}'] = self.create_parent_agent(parent, family_config)
        
        # Child agents
        for child in family_config.children:
            agents[f'child_{child.name.lower()}'] = self.create_child_agent(child, family_config.family_name)
        
        # Backup contact agents
        for backup in family_config.backup_contacts:
            agents[f'backup_{backup.name.lower()}'] = self.create_backup_contact_agent(
                backup, family_config.family_name
            )
        
        # Support agents
        agents['traffic'] = self.create_traffic_intelligence_agent()
        agents['communication'] = self.create_communication_orchestrator(family_config)
        
        return agents
    
    def create_minimal_crew(self, family_config: FamilyConfiguration) -> Dict[str, Agent]:
        """Create minimal agent set for simple families"""
        
        agents = {}
        
        # Just coordinator and one parent agent for simple scenarios
        agents['coordinator'] = self.create_family_coordinator(family_config)
        
        if family_config.parents:
            agents['primary_parent'] = self.create_parent_agent(
                family_config.parents[0], family_config
            )
        
        # Add emergency handler even for simple families
        agents['emergency'] = self.create_emergency_coordinator(family_config)
        
        return agents