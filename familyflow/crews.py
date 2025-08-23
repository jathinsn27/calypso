"""CrewAI Crew orchestration for FamilyFlow system"""

from crewai import Crew, Process
from typing import List, Dict, Any, Optional
from datetime import datetime
from agents import FamilyFlowAgents
from tasks import FamilyFlowTasks
from tools import (
    ActivityMonitorTool, ScheduleAnalyzerTool, ParentAvailabilityTool,
    TravelTimeTool, CoordinationDecisionTool, CommunicationTool,
    NotificationTool, CalendarIntegrationTool, BackupOptionsTool
)

class FamilyFlowCrew:
    """Main crew orchestrator for FamilyFlow coordination"""
    
    def __init__(self, family_config: Dict[str, Any]):
        """
        Initialize FamilyFlow crew with family configuration
        
        Args:
            family_config: Dictionary containing family member information
        """
        self.family_config = family_config
        self.agents = {}
        self.tools = {}
        self._initialize_tools()
        self._initialize_agents()
    
    def _initialize_tools(self):
        """Initialize all tools for the crew"""
        self.tools = {
            'activity_monitor': ActivityMonitorTool(),
            'schedule_analyzer': ScheduleAnalyzerTool(),
            'parent_availability': ParentAvailabilityTool(),
            'travel_time': TravelTimeTool(),
            'coordination_decision': CoordinationDecisionTool(),
            'communication': CommunicationTool(),
            'notification': NotificationTool(),
            'calendar': CalendarIntegrationTool(),
            'backup_options': BackupOptionsTool()
        }
    
    def _initialize_agents(self):
        """Initialize all agents with appropriate tools"""
        agent_factory = FamilyFlowAgents()
        
        # Create coordinator agent with most tools
        self.agents['coordinator'] = agent_factory.create_coordinator_agent()
        self.agents['coordinator'].tools = [
            self.tools['schedule_analyzer'],
            self.tools['coordination_decision'],
            self.tools['communication'],
            self.tools['calendar']
        ]
        
        # Create child agents
        for child_name in self.family_config.get('children', []):
            agent_key = f"child_{child_name.lower()}"
            self.agents[agent_key] = agent_factory.create_child_agent(child_name)
            self.agents[agent_key].tools = [
                self.tools['activity_monitor'],
                self.tools['communication']
            ]
        
        # Create parent agents
        for parent_name in self.family_config.get('parents', []):
            agent_key = f"parent_{parent_name.lower()}"
            self.agents[agent_key] = agent_factory.create_parent_agent(parent_name)
            self.agents[agent_key].tools = [
                self.tools['parent_availability'],
                self.tools['calendar'],
                self.tools['communication']
            ]
        
        # Create support agents
        self.agents['traffic_monitor'] = agent_factory.create_traffic_monitor_agent()
        self.agents['traffic_monitor'].tools = [self.tools['travel_time']]
        
        self.agents['notifier'] = agent_factory.create_notification_agent()
        self.agents['notifier'].tools = [
            self.tools['notification'],
            self.tools['communication']
        ]
        
        self.agents['backup_coordinator'] = agent_factory.create_backup_coordinator_agent()
        self.agents['backup_coordinator'].tools = [
            self.tools['backup_options'],
            self.tools['communication']
        ]
    
    def create_emergency_pickup_crew(self, child_name: str, 
                                   schedule_change: Dict[str, Any]) -> Crew:
        """
        Create a crew for handling emergency pickup coordination
        
        Args:
            child_name: Name of the child needing pickup
            schedule_change: Details of the schedule change
        
        Returns:
            Configured Crew ready for execution
        """
        task_factory = FamilyFlowTasks()
        
        # Get relevant agents
        child_agent = self.agents.get(f"child_{child_name.lower()}")
        coordinator = self.agents['coordinator']
        parent_agents = [
            agent for key, agent in self.agents.items() 
            if key.startswith('parent_')
        ]
        traffic_monitor = self.agents['traffic_monitor']
        notifier = self.agents['notifier']
        backup_coordinator = self.agents['backup_coordinator']
        
        # Create task sequence
        tasks = []
        
        # 1. Detect and confirm schedule change
        if child_agent:
            tasks.append(
                task_factory.create_schedule_change_detection_task(
                    child_agent, child_name
                )
            )
        
        # 2. Assess parent availability
        tasks.append(
            task_factory.create_availability_assessment_task(
                coordinator, parent_agents
            )
        )
        
        # 3. Check traffic conditions
        tasks.append(
            task_factory.create_traffic_monitoring_task(traffic_monitor)
        )
        
        # 4. Make coordination decision
        tasks.append(
            task_factory.create_coordination_decision_task(coordinator)
        )
        
        # 5. Get parent confirmation
        for parent_agent in parent_agents:
            parent_name = parent_agent.role.split("'")[0]
            tasks.append(
                task_factory.create_parent_confirmation_task(
                    parent_agent, parent_name
                )
            )
        
        # 6. Arrange backup if needed
        tasks.append(
            task_factory.create_backup_coordination_task(backup_coordinator)
        )
        
        # 7. Send notifications
        tasks.append(
            task_factory.create_communication_task(notifier)
        )
        
        # 8. Update schedules
        tasks.append(
            task_factory.create_schedule_update_task(coordinator)
        )
        
        # Create and return crew
        return Crew(
            agents=list(self.agents.values()),
            tasks=tasks,
            process=Process.sequential,
            verbose=True,
            memory=True,
            cache=True,
            max_rpm=100,
            share_crew=True
        )
    
    def create_routine_coordination_crew(self) -> Crew:
        """
        Create a crew for routine schedule coordination and monitoring
        
        Returns:
            Configured Crew for routine operations
        """
        task_factory = FamilyFlowTasks()
        coordinator = self.agents['coordinator']
        
        # Create monitoring tasks for each child
        tasks = []
        for child_name in self.family_config.get('children', []):
            child_agent = self.agents.get(f"child_{child_name.lower()}")
            if child_agent:
                tasks.append(
                    task_factory.create_schedule_change_detection_task(
                        child_agent, child_name
                    )
                )
        
        # Add learning task
        tasks.append(
            task_factory.create_learning_task(coordinator)
        )
        
        return Crew(
            agents=[
                agent for key, agent in self.agents.items()
                if key.startswith('child_') or key == 'coordinator'
            ],
            tasks=tasks,
            process=Process.sequential,
            verbose=False,
            memory=True,
            cache=True
        )
    
    def create_custom_crew(self, agents: List[str], 
                          tasks: List[Task],
                          process_type: Process = Process.sequential) -> Crew:
        """
        Create a custom crew with specific agents and tasks
        
        Args:
            agents: List of agent keys to include
            tasks: List of tasks to execute
            process_type: Process type (sequential or hierarchical)
        
        Returns:
            Custom configured Crew
        """
        selected_agents = [
            self.agents[key] for key in agents 
            if key in self.agents
        ]
        
        return Crew(
            agents=selected_agents,
            tasks=tasks,
            process=process_type,
            verbose=True,
            memory=True,
            cache=True
        )
    
    def handle_emergency_pickup(self, child_name: str,
                               activity_name: str,
                               cancellation_reason: str) -> Dict[str, Any]:
        """
        Handle an emergency pickup situation
        
        Args:
            child_name: Name of child needing pickup
            activity_name: Name of cancelled activity  
            cancellation_reason: Reason for cancellation
        
        Returns:
            Coordination result with arrangements
        """
        schedule_change = {
            'child_name': child_name,
            'activity_name': activity_name,
            'change_type': 'cancellation',
            'reason': cancellation_reason,
            'timestamp': datetime.now().isoformat(),
            'urgency': 'high'
        }
        
        # Create and execute emergency crew
        crew = self.create_emergency_pickup_crew(child_name, schedule_change)
        
        # Execute crew with input
        result = crew.kickoff(inputs={
            'schedule_change': schedule_change,
            'max_response_time': 3
        })
        
        return {
            'success': True,
            'arrangement': result,
            'timestamp': datetime.now().isoformat()
        }