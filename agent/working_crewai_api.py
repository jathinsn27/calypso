#!/usr/bin/env python3
"""
Working CrewAI Agent API for Calypso - Demonstrates Multi-Port Communication
Follows CrewAI best practices with proper tool definitions and agent collaboration
"""

import sys
from pathlib import Path
from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, field_validator
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import os
import asyncio
import json
import requests

# Add backend to path
backend_path = Path(__file__).resolve().parent.parent / 'backend'
sys.path.append(str(backend_path))

# Import crewai components
from crewai import Crew, Process, Agent, Task
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.tools import BaseTool
import google.generativeai as genai

# Initialize FastAPI app
app = FastAPI(
    title="Calypso Working CrewAI Agent API",
    description="Intelligent AI-powered family coordination system with multi-port agent communication",
    version="3.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173", "http://127.0.0.1:3000", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load environment variables
from dotenv import load_dotenv
import os

# Try to load .env from multiple locations
env_paths = [
    Path(__file__).resolve().parent.parent / '.env',  # Root directory
    Path(__file__).resolve().parent.parent / 'backend' / '.env',  # Backend directory
    Path(__file__).resolve().parent / '.env'  # Agent directory
]

env_loaded = False
for env_path in env_paths:
    if env_path.exists():
        load_dotenv(env_path)
        env_loaded = True
        print(f"✅ Loaded environment from: {env_path}")
        break

if not env_loaded:
    print("⚠️  No .env file found, using system environment variables")

# Configure Gemini API
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY environment variable is required. Please set it in your .env file or system environment.")

genai.configure(api_key=GEMINI_API_KEY)
llm = ChatGoogleGenerativeAI(
    model="gemini-1.5-flash",
    google_api_key=GEMINI_API_KEY,
    temperature=0.7
)

# Pydantic models for API
class NaturalLanguageRequest(BaseModel):
    message: str
    sender_name: str
    sender_role: str = "parent"  # parent, child, other
    sender_context: Optional[Dict[str, Any]] = {}

class EmergencyRequest(BaseModel):
    emergency_type: str
    child_name: str
    location: str
    urgency_level: int = 100  # 0-100
    reason: str
    time_critical_minutes: Optional[int] = 15

class ScheduleOptimizationRequest(BaseModel):
    time_period: str = "week"  # today, week, next_week
    optimization_goals: List[str] = ["minimize_trips", "balance_load"]
    constraints: Optional[Dict[str, Any]] = {}

class AgentCommunicationRequest(BaseModel):
    message: str
    target_agent: str  # coordinator, scheduler, emergency, communication, analytics
    priority: str = "normal"  # low, normal, high, urgent

class CrewAIRequest(BaseModel):
    task_description: str
    crew_type: str = "coordination"  # coordination, emergency, optimization, communication
    priority: str = "normal"
    context: Optional[Dict[str, Any]] = {}

# Global configuration for multi-port demonstration
AGENT_PORTS = {
    "coordinator": 8001,      # Main coordination agent (this service)
    "scheduler": 8002,        # Schedule optimization agent
    "emergency": 8003,        # Emergency response agent
    "communication": 8004,    # Communication management agent
    "analytics": 8005         # Analytics and reporting agent
}

AGENT_URLS = {
    name: f"http://127.0.0.1:{port}" for name, port in AGENT_PORTS.items()
}

# Mock family configuration
family_config = {
    "family_name": "Sample Family",
    "parents": ["Mom", "Dad"],
    "children": ["Alice", "Bob"],
    "backup_contacts": ["Grandma", "Neighbor"],
    "preferences": {
        "pickup_buffer_minutes": 15,
        "emergency_response_time": 5,
        "coordination_timeout": 30
    },
    "patterns": {
        "school_hours": "8:00 AM - 3:00 PM",
        "work_hours": "9:00 AM - 5:00 PM",
        "activity_hours": "3:00 PM - 8:00 PM"
    }
}

# Custom tools following CrewAI best practices
from langchain.tools import tool

@tool
def get_family_schedule() -> str:
    """Get the current family schedule and activities"""
    return f"Family Schedule for {family_config['family_name']}: School hours: {family_config['patterns']['school_hours']}, Work hours: {family_config['patterns']['work_hours']}, Activity hours: {family_config['patterns']['activity_hours']}"

@tool
def check_parent_availability(parent_name: str) -> str:
    """Check if a specific parent is available for coordination"""
    if parent_name.lower() in ["mom", "mother"]:
        return "Mom is currently available for coordination tasks"
    elif parent_name.lower() in ["dad", "father"]:
        return "Dad is currently available for coordination tasks"
    else:
        return f"Parent {parent_name} availability status unknown"

@tool
def analyze_coordination_needs() -> str:
    """Analyze current coordination needs and priorities"""
    return "Current coordination analysis: High priority pickup coordination needed, schedule optimization opportunities identified, communication protocols active"

@tool
def communicate_with_other_agent(agent_name: str, message: str) -> str:
    """Communicate with another agent in the system"""
    target_port = AGENT_PORTS.get(agent_name, 8001)
    return f"Communication sent to {agent_name} agent on port {target_port}: {message}"

class WorkingCrewAISystem:
    """Working agent system using CrewAI for intelligent coordination"""
    
    def __init__(self):
        self.family_config = family_config
        self.coordination_history = []
        self.emergency_logs = []
        self.schedule_optimizations = []
        self.crew_results = []
        
        # Initialize CrewAI agents with proper roles and tools
        self.coordinator_agent = Agent(
            role="Family Coordination Specialist",
            goal="Coordinate family activities, manage schedules, and resolve conflicts efficiently",
            backstory="""You're a FINRA-approved family logistics coordinator with 15 years of experience 
            managing complex family schedules. You excel at conflict resolution and ensuring all family 
            members are properly coordinated.""",
            verbose=True,
            allow_delegation=True,
            tools=[get_family_schedule, check_parent_availability, analyze_coordination_needs],
            llm=llm
        )
        
        self.emergency_agent = Agent(
            role="Emergency Response Coordinator",
            goal="Handle emergency situations quickly and coordinate appropriate responses",
            backstory="""You're a certified emergency response specialist with expertise in family safety 
            protocols. You have extensive training in crisis management and can coordinate multiple 
            emergency services simultaneously.""",
            verbose=True,
            allow_delegation=True,
            tools=[get_family_schedule, check_parent_availability],
            llm=llm
        )
        
        self.scheduler_agent = Agent(
            role="Schedule Optimization Expert",
            goal="Optimize family schedules for maximum efficiency and minimal conflicts",
            backstory="""You're a PhD-level operations research specialist focused on family logistics 
            optimization. You use advanced algorithms to minimize travel time and maximize family 
            coordination efficiency.""",
            verbose=True,
            allow_delegation=True,
            tools=[get_family_schedule, analyze_coordination_needs],
            llm=llm
        )
        
        self.communication_agent = Agent(
            role="Family Communication Manager",
            goal="Facilitate clear communication between family members and coordinate messaging",
            backstory="""You're a certified communication specialist with expertise in family dynamics 
            and messaging protocols. You ensure all family communications are clear, timely, and 
            appropriately prioritized.""",
            verbose=True,
            allow_delegation=True,
            tools=[get_family_schedule, communicate_with_other_agent],
            llm=llm
        )
        
        self.analytics_agent = Agent(
            role="Family Analytics Specialist",
            goal="Analyze family coordination patterns and provide insights for improvement",
            backstory="""You're a senior data analyst specializing in family logistics and coordination 
            metrics. You provide actionable insights to improve family coordination efficiency and 
            identify optimization opportunities.""",
            verbose=True,
            allow_delegation=True,
            tools=[get_family_schedule, analyze_coordination_needs],
            llm=llm
        )
    
    def create_coordination_crew(self, task_description: str) -> Crew:
        """Create a coordination crew for family tasks using sequential collaboration"""
        coordination_task = Task(
            description=task_description,
            expected_output="Detailed coordination plan with assigned responsibilities, timeline, and conflict resolution steps",
            agent=self.coordinator_agent,
            context=[]
        )
        
        return Crew(
            agents=[self.coordinator_agent, self.scheduler_agent, self.communication_agent],
            tasks=[coordination_task],
            verbose=True,
            process=Process.sequential,
            memory=True  # Enable memory for better context retention
        )
    
    def create_emergency_crew(self, emergency_details: str) -> Crew:
        """Create an emergency response crew using hierarchical collaboration"""
        emergency_task = Task(
            description=f"Emergency situation: {emergency_details}. Coordinate immediate response, notify appropriate parties, and create follow-up action plan.",
            expected_output="Emergency response plan with immediate actions, follow-up steps, and safety protocols",
            agent=self.emergency_agent,
            context=[]
        )
        
        return Crew(
            agents=[self.emergency_agent, self.coordinator_agent, self.communication_agent],
            tasks=[emergency_task],
            verbose=True,
            process=Process.hierarchical,
            manager_llm=llm,  # Required for hierarchical process
            memory=True
        )
    
    def create_optimization_crew(self, optimization_goals: str) -> Crew:
        """Create a schedule optimization crew using parallel collaboration"""
        # Parallel tasks for efficiency
        research_task = Task(
            description=f"Research current schedule conflicts and inefficiencies for goals: {optimization_goals}",
            expected_output="Detailed analysis of current schedule issues and optimization opportunities",
            agent=self.analytics_agent,
            async_execution=True
        )
        
        analysis_task = Task(
            description=f"Analyze family patterns and preferences for optimization",
            expected_output="Family pattern analysis with optimization recommendations",
            agent=self.analytics_agent,
            async_execution=True
        )
        
        optimization_task = Task(
            description=f"Create optimized schedule based on research and analysis",
            expected_output="Optimized schedule with conflict resolution and efficiency improvements",
            agent=self.scheduler_agent,
            context=[research_task, analysis_task]  # Wait for parallel tasks to complete
        )
        
        return Crew(
            agents=[self.scheduler_agent, self.analytics_agent, self.coordinator_agent],
            tasks=[research_task, analysis_task, optimization_task],
            verbose=True,
            process=Process.sequential,  # Sequential for the final optimization task
            memory=True
        )
    
    def execute_crew_task(self, crew: Crew) -> Dict[str, Any]:
        """Execute a crew task and return results"""
        try:
            result = crew.kickoff()
            
            crew_result = {
                "timestamp": datetime.now().isoformat(),
                "crew_type": crew.__class__.__name__,
                "process_type": str(crew.process),
                "agents_involved": [agent.role for agent in crew.agents],
                "result": str(result),
                "status": "completed",
                "memory_enabled": crew.memory
            }
            
            self.crew_results.append(crew_result)
            
            return {
                "status": "success",
                "crew_execution": crew_result,
                "message": "Crew task executed successfully"
            }
            
        except Exception as e:
            return {
                "status": "error",
                "message": f"Error executing crew task: {str(e)}",
                "error_details": str(e)
            }
    
    def process_natural_language(self, request: NaturalLanguageRequest) -> Dict[str, Any]:
        """Process natural language requests using CrewAI with appropriate crew types"""
        # Create appropriate crew based on request type
        message = request.message.lower()
        
        if "emergency" in message or "urgent" in message:
            crew = self.create_emergency_crew(request.message)
            crew_type = "emergency"
            process_type = "hierarchical"
        elif "schedule" in message or "optimize" in message:
            crew = self.create_optimization_crew(request.message)
            crew_type = "optimization"
            process_type = "parallel + sequential"
        else:
            crew = self.create_coordination_crew(request.message)
            crew_type = "coordination"
            process_type = "sequential"
        
        # Execute the crew task
        result = self.execute_crew_task(crew)
        
        return {
            "status": "success",
            "action": "crewai_processing",
            "crew_type": crew_type,
            "process_type": process_type,
            "crew_result": result,
            "message": f"Natural language request processed using {crew_type} crew with {process_type} collaboration",
            "sender": request.sender_name,
            "timestamp": datetime.now().isoformat()
        }
    
    def handle_emergency(self, request: EmergencyRequest) -> Dict[str, Any]:
        """Handle emergency coordination using CrewAI with hierarchical collaboration"""
        emergency_details = f"Type: {request.emergency_type}, Child: {request.child_name}, Location: {request.location}, Urgency: {request.urgency_level}, Reason: {request.reason}"
        
        # Create emergency crew with hierarchical process
        crew = self.create_emergency_crew(emergency_details)
        
        # Execute emergency response
        result = self.execute_crew_task(crew)
        
        # Log emergency
        emergency_log = {
            "timestamp": datetime.now().isoformat(),
            "emergency_type": request.emergency_type,
            "child_name": request.child_name,
            "location": request.location,
            "urgency_level": request.urgency_level,
            "reason": request.reason,
            "time_critical_minutes": request.time_critical_minutes,
            "crew_result": result,
            "collaboration_type": "hierarchical"
        }
        
        self.emergency_logs.append(emergency_log)
        
        return {
            "status": "success",
            "emergency_response": {
                "response_level": "immediate" if request.urgency_level >= 80 else "urgent" if request.urgency_level >= 50 else "standard",
                "crew_executed": True,
                "crew_result": result,
                "collaboration_type": "hierarchical",
                "emergency_id": f"EMG_{len(self.emergency_logs):04d}"
            },
            "message": f"Emergency response activated for {request.child_name} using CrewAI with hierarchical collaboration",
            "timestamp": emergency_log["timestamp"]
        }
    
    def optimize_schedule(self, request: ScheduleOptimizationRequest) -> Dict[str, Any]:
        """Handle schedule optimization using CrewAI with parallel + sequential collaboration"""
        optimization_goals = ", ".join(request.optimization_goals)
        
        # Create optimization crew with parallel research tasks
        crew = self.create_optimization_crew(optimization_goals)
        
        # Execute optimization
        result = self.execute_crew_task(crew)
        
        # Log optimization
        optimization = {
            "timestamp": datetime.now().isoformat(),
            "time_period": request.time_period,
            "goals": request.optimization_goals,
            "constraints": request.constraints or {},
            "crew_result": result,
            "collaboration_type": "parallel + sequential"
        }
        
        self.schedule_optimizations.append(optimization)
        
        return {
            "status": "success",
            "optimization": {
                "analysis_period": request.time_period,
                "goals_analyzed": request.optimization_goals,
                "crew_executed": True,
                "crew_result": result,
                "collaboration_type": "parallel + sequential"
            },
            "message": f"Schedule optimization completed for {request.time_period} period using CrewAI with parallel research and sequential optimization",
            "optimization_id": f"OPT_{len(self.schedule_optimizations):04d}",
            "timestamp": optimization["timestamp"]
        }
    
    def communicate_with_agent(self, request: AgentCommunicationRequest) -> Dict[str, Any]:
        """Demonstrate CrewAI-powered communication between different agent ports"""
        target_port = AGENT_PORTS.get(request.target_agent, 8001)
        target_url = f"http://127.0.0.1:{target_port}"
        
        # Create communication crew
        communication_task = f"Send message to {request.target_agent} agent: {request.message}"
        crew = self.create_coordination_crew(communication_task)
        
        # Execute communication
        result = self.execute_crew_task(crew)
        
        # Log communication
        communication_log = {
            "timestamp": datetime.now().isoformat(),
            "from_agent": "main_coordinator",
            "to_agent": request.target_agent,
            "message": request.message,
            "priority": request.priority,
            "target_port": target_port,
            "crew_result": result,
            "collaboration_type": "sequential"
        }
        
        self.coordination_history.append(communication_log)
        
        return {
            "status": "success",
            "inter_agent_communication": {
                "from_agent": "main_coordinator",
                "to_agent": request.target_agent,
                "target_port": target_port,
                "target_url": target_url,
                "message": request.message,
                "priority": request.priority,
                "crew_executed": True,
                "collaboration_type": "sequential"
            },
            "crew_result": result,
            "communication_id": f"COM_{len(self.coordination_history):04d}",
            "timestamp": communication_log["timestamp"],
            "demonstration": f"CrewAI-powered communication between port 8001 (main) and port {target_port} ({request.target_agent}) using sequential collaboration"
        }
    
    def execute_crewai_task(self, request: CrewAIRequest) -> Dict[str, Any]:
        """Execute a custom CrewAI task with appropriate collaboration type"""
        if request.crew_type == "coordination":
            crew = self.create_coordination_crew(request.task_description)
            collaboration_type = "sequential"
        elif request.crew_type == "emergency":
            crew = self.create_emergency_crew(request.task_description)
            collaboration_type = "hierarchical"
        elif request.crew_type == "optimization":
            crew = self.create_optimization_crew(request.task_description)
            collaboration_type = "parallel + sequential"
        elif request.crew_type == "communication":
            crew = self.create_coordination_crew(request.task_description)
            collaboration_type = "sequential"
        else:
            return {
                "status": "error",
                "message": f"Unknown crew type: {request.crew_type}"
            }
        
        result = self.execute_crew_task(crew)
        
        return {
            "status": "success",
            "crewai_execution": {
                "crew_type": request.crew_type,
                "task_description": request.task_description,
                "priority": request.priority,
                "collaboration_type": collaboration_type,
                "result": result,
                "timestamp": datetime.now().isoformat()
            },
            "message": f"CrewAI task executed successfully using {request.crew_type} crew with {collaboration_type} collaboration"
        }

# Initialize working agent system
working_system = WorkingCrewAISystem()

# API endpoints
@app.get("/api/v3/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "Calypso Working CrewAI Agent API",
        "version": "3.0.0",
        "python_version": sys.version,
        "crewai_version": "0.165.1",
        "available_agents": list(AGENT_PORTS.keys()),
        "agent_ports": AGENT_PORTS,
        "crewai_agents": [
            "Family Coordination Specialist",
            "Emergency Response Coordinator", 
            "Schedule Optimization Expert",
            "Family Communication Manager",
            "Family Analytics Specialist"
        ],
        "collaboration_types": ["sequential", "hierarchical", "parallel"],
        "memory_enabled": True,
        "timestamp": datetime.now().isoformat()
    }

@app.post("/api/v3/natural-language")
async def process_natural_language(request: NaturalLanguageRequest):
    """Process natural language requests using CrewAI"""
    try:
        result = working_system.process_natural_language(request)
        return JSONResponse(content=result, status_code=200)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing request: {str(e)}")

@app.post("/api/v3/emergency")
async def handle_emergency(request: EmergencyRequest):
    """Handle emergency coordination using CrewAI with hierarchical collaboration"""
    try:
        result = working_system.handle_emergency(request)
        return JSONResponse(content=result, status_code=200)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error handling emergency: {str(e)}")

@app.post("/api/v3/schedule/optimize")
async def optimize_schedule(request: ScheduleOptimizationRequest):
    """Handle schedule optimization using CrewAI with parallel + sequential collaboration"""
    try:
        result = working_system.optimize_schedule(request)
        return JSONResponse(content=result, status_code=200)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error optimizing schedule: {str(e)}")

@app.post("/api/v3/agents/communicate")
async def communicate_with_agent(request: AgentCommunicationRequest):
    """Demonstrate CrewAI-powered communication between different agent ports"""
    try:
        result = working_system.communicate_with_agent(request)
        return JSONResponse(content=result, status_code=200)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error communicating with agent: {str(e)}")

@app.post("/api/v3/crewai/execute")
async def execute_crewai_task(request: CrewAIRequest):
    """Execute a custom CrewAI task with appropriate collaboration type"""
    try:
        result = working_system.execute_crewai_task(request)
        return JSONResponse(content=result, status_code=200)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error executing CrewAI task: {str(e)}")

@app.get("/api/v3/agents/status")
async def get_agent_status():
    """Get status of all agents and their ports"""
    return {
        "status": "success",
        "agent_system": "Calypso Working CrewAI Agent System",
        "main_port": 8001,
        "available_agents": AGENT_PORTS,
        "crewai_agents": [
            "Family Coordination Specialist",
            "Emergency Response Coordinator",
            "Schedule Optimization Expert", 
            "Family Communication Manager",
            "Family Analytics Specialist"
        ],
        "collaboration_types": {
            "sequential": "Tasks executed in order with context flow",
            "hierarchical": "Manager agent coordinates and delegates tasks",
            "parallel": "Tasks executed simultaneously for efficiency"
        },
        "communication_demo": "Use /api/v3/agents/communicate to test CrewAI-powered inter-agent communication",
        "system_stats": {
            "coordination_requests": len(working_system.coordination_history),
            "emergency_logs": len(working_system.emergency_logs),
            "optimizations": len(working_system.schedule_optimizations),
            "crew_executions": len(working_system.crew_results)
        },
        "timestamp": datetime.now().isoformat()
    }

@app.get("/api/v3/demo/ports")
async def demonstrate_ports():
    """Demonstrate the different agent ports and CrewAI communication"""
    return {
        "status": "success",
        "message": "Multi-Port CrewAI Agent Communication Demonstration",
        "ports": AGENT_PORTS,
        "communication_flow": [
            "Port 8001: Main Coordinator Agent with CrewAI (this service)",
            "Port 8002: Schedule Optimization Agent (simulated)",
            "Port 8003: Emergency Response Agent (simulated)",
            "Port 8004: Communication Management Agent (simulated)",
            "Port 8005: Analytics and Reporting Agent (simulated)"
        ],
        "crewai_features": [
            "Intelligent agent coordination using CrewAI framework",
            "Multi-agent task execution and delegation",
            "Natural language processing with AI agents",
            "Emergency response coordination with hierarchical collaboration",
            "Schedule optimization with parallel research and sequential execution",
            "Inter-agent communication protocols with memory retention"
        ],
        "collaboration_demonstrations": [
            "Sequential: Coordination tasks flow from agent to agent",
            "Hierarchical: Emergency response with manager agent coordination",
            "Parallel: Schedule optimization with simultaneous research tasks"
        ],
        "demo_endpoints": [
            "POST /api/v3/crewai/execute - Execute custom CrewAI tasks",
            "POST /api/v3/agents/communicate - Test CrewAI-powered inter-agent communication",
            "POST /api/v3/natural-language - Process natural language with CrewAI",
            "POST /api/v3/emergency - Handle emergencies with hierarchical CrewAI",
            "POST /api/v3/schedule/optimize - Optimize schedules with parallel CrewAI"
        ],
        "timestamp": datetime.now().isoformat()
    }

if __name__ == "__main__":
    import uvicorn
    print("🤖 Starting Calypso Working CrewAI Agent API on port 8001...")
    print("📡 Available agent ports for demonstration:")
    for name, port in AGENT_PORTS.items():
        print(f"   - {name}: http://127.0.0.1:{port}")
    print("\n🚀 CrewAI Features:")
    print("   - Intelligent agent coordination with proper roles")
    print("   - Multi-agent task execution and delegation")
    print("   - Natural language processing with AI agents")
    print("   - Emergency response coordination (hierarchical)")
    print("   - Schedule optimization (parallel + sequential)")
    print("   - Memory-enabled collaboration")
    print("\n🎯 Use /api/v3/demo/ports to see the demonstration")
    uvicorn.run(app, host="127.0.0.1", port=8001)
