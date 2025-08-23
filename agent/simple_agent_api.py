#!/usr/bin/env python3
"""
Simplified Agent API for Calypso - Compatible with Python 3.9
Demonstrates communication between different agent ports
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

# Initialize FastAPI app
app = FastAPI(
    title="Calypso Simple Agent API",
    description="Simplified AI-powered family coordination system with multi-port communication",
    version="2.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173", "http://127.0.0.1:3000", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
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
    target_agent: str  # coordinator, scheduler, emergency, communication
    priority: str = "normal"  # low, normal, high, urgent

# Global configuration
AGENT_PORTS = {
    "coordinator": 8001,      # Main coordination agent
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

class SimpleAgentSystem:
    """Simplified agent system that simulates intelligent coordination"""
    
    def __init__(self):
        self.family_config = family_config
        self.coordination_history = []
        self.emergency_logs = []
        self.schedule_optimizations = []
        
    def process_natural_language(self, request: NaturalLanguageRequest) -> Dict[str, Any]:
        """Process natural language requests with simple AI logic"""
        message = request.message.lower()
        sender = request.sender_name
        role = request.sender_role
        
        # Simple keyword-based processing
        if "cancel" in message or "cancelled" in message:
            return self._handle_cancellation(request)
        elif "pickup" in message or "pick up" in message:
            return self._handle_pickup_request(request)
        elif "emergency" in message or "urgent" in message:
            return self._handle_emergency(request)
        elif "schedule" in message or "time" in message:
            return self._handle_schedule_query(request)
        else:
            return self._handle_general_request(request)
    
    def _handle_cancellation(self, request: NaturalLanguageRequest) -> Dict[str, Any]:
        """Handle activity cancellations"""
        return {
            "status": "success",
            "action": "cancellation_handled",
            "coordination": {
                "assigned_parent": "Mom" if "mom" in request.message.lower() else "Dad",
                "action_required": "Update calendar and notify affected parties",
                "estimated_time": "5-10 minutes",
                "priority": "high"
            },
            "message": f"Activity cancellation processed for {request.sender_name}. Coordination initiated.",
            "next_steps": [
                "Calendar updated",
                "Parents notified",
                "Backup plans activated if needed"
            ]
        }
    
    def _handle_pickup_request(self, request: NaturalLanguageRequest) -> Dict[str, Any]:
        """Handle pickup coordination requests"""
        return {
            "status": "success",
            "action": "pickup_coordinated",
            "coordination": {
                "assigned_parent": "Dad" if "dad" in request.message.lower() else "Mom",
                "pickup_time": "ASAP",
                "location": "School/Activity location",
                "estimated_duration": "15-20 minutes"
            },
            "message": f"Pickup request from {request.sender_name} processed successfully.",
            "next_steps": [
                "Parent assigned and notified",
                "Route optimized",
                "ETA calculated"
            ]
        }
    
    def _handle_emergency(self, request: NaturalLanguageRequest) -> Dict[str, Any]:
        """Handle emergency situations"""
        return {
            "status": "success",
            "action": "emergency_response_activated",
            "emergency": {
                "response_level": "immediate",
                "assigned_parent": "Mom",
                "backup_contact": "Dad",
                "estimated_response_time": "2-5 minutes"
            },
            "message": f"Emergency response activated for {request.sender_name}.",
            "next_steps": [
                "Emergency protocols activated",
                "All family members notified",
                "Backup contacts alerted",
                "Professional help contacted if needed"
            ]
        }
    
    def _handle_schedule_query(self, request: NaturalLanguageRequest) -> Dict[str, Any]:
        """Handle schedule-related queries"""
        return {
            "status": "success",
            "action": "schedule_analyzed",
            "schedule": {
                "current_status": "analyzing",
                "conflicts_detected": 0,
                "optimization_opportunities": 2,
                "estimated_analysis_time": "1-2 minutes"
            },
            "message": f"Schedule analysis initiated for {request.sender_name}.",
            "next_steps": [
                "Schedule conflicts checked",
                "Optimization suggestions generated",
                "Family coordination optimized"
            ]
        }
    
    def _handle_general_request(self, request: NaturalLanguageRequest) -> Dict[str, Any]:
        """Handle general requests"""
        return {
            "status": "success",
            "action": "request_processed",
            "general": {
                "processing_type": "standard",
                "estimated_completion": "10-15 minutes",
                "priority": "normal"
            },
            "message": f"General request from {request.sender_name} processed.",
            "next_steps": [
                "Request categorized",
                "Appropriate agent assigned",
                "Processing initiated"
            ]
        }
    
    def handle_emergency(self, request: EmergencyRequest) -> Dict[str, Any]:
        """Handle emergency coordination requests"""
        emergency_log = {
            "timestamp": datetime.now().isoformat(),
            "emergency_type": request.emergency_type,
            "child_name": request.child_name,
            "location": request.location,
            "urgency_level": request.urgency_level,
            "reason": request.reason,
            "time_critical_minutes": request.time_critical_minutes
        }
        
        self.emergency_logs.append(emergency_log)
        
        # Determine response based on urgency
        if request.urgency_level >= 80:
            response_level = "immediate"
            assigned_parent = "Mom"
            backup_contact = "Dad"
        elif request.urgency_level >= 50:
            response_level = "urgent"
            assigned_parent = "Dad"
            backup_contact = "Mom"
        else:
            response_level = "standard"
            assigned_parent = "Available parent"
            backup_contact = "Other parent"
        
        return {
            "status": "success",
            "emergency_response": {
                "response_level": response_level,
                "assigned_parent": assigned_parent,
                "backup_contact": backup_contact,
                "estimated_response_time": f"{request.time_critical_minutes} minutes",
                "protocols_activated": [
                    "Emergency notification system",
                    "Family member alerts",
                    "Backup contact activation",
                    "Professional help coordination"
                ]
            },
            "message": f"Emergency response activated for {request.child_name}",
            "emergency_id": f"EMG_{len(self.emergency_logs):04d}",
            "timestamp": emergency_log["timestamp"]
        }
    
    def optimize_schedule(self, request: ScheduleOptimizationRequest) -> Dict[str, Any]:
        """Handle schedule optimization requests"""
        optimization = {
            "timestamp": datetime.now().isoformat(),
            "time_period": request.time_period,
            "goals": request.optimization_goals,
            "constraints": request.constraints or {}
        }
        
        self.schedule_optimizations.append(optimization)
        
        # Generate mock optimization suggestions
        suggestions = []
        if "minimize_trips" in request.optimization_goals:
            suggestions.append({
                "type": "route_optimization",
                "description": "Combine pickup routes for multiple children",
                "potential_savings": "15-30 minutes travel time",
                "difficulty": "easy",
                "priority": "high"
            })
        
        if "balance_load" in request.optimization_goals:
            suggestions.append({
                "type": "parent_coordination",
                "description": "Balance pickup responsibilities between parents",
                "potential_savings": "Fairer workload distribution",
                "difficulty": "medium",
                "priority": "medium"
            })
        
        return {
            "status": "success",
            "optimization": {
                "analysis_period": request.time_period,
                "goals_analyzed": request.optimization_goals,
                "suggestions_generated": len(suggestions),
                "estimated_implementation_time": "1-2 hours"
            },
            "suggestions": suggestions,
            "message": f"Schedule optimization completed for {request.time_period} period",
            "optimization_id": f"OPT_{len(self.schedule_optimizations):04d}",
            "timestamp": optimization["timestamp"]
        }
    
    def communicate_with_agent(self, request: AgentCommunicationRequest) -> Dict[str, Any]:
        """Demonstrate communication between different agent ports"""
        target_port = AGENT_PORTS.get(request.target_agent, 8001)
        target_url = f"http://127.0.0.1:{target_port}"
        
        # Simulate inter-agent communication
        communication_log = {
            "timestamp": datetime.now().isoformat(),
            "from_agent": "main_coordinator",
            "to_agent": request.target_agent,
            "message": request.message,
            "priority": request.priority,
            "target_port": target_port
        }
        
        self.coordination_history.append(communication_log)
        
        # Simulate response from target agent
        agent_responses = {
            "coordinator": "Main coordination agent responding to request",
            "scheduler": "Schedule optimization agent processing request",
            "emergency": "Emergency response agent activated",
            "communication": "Communication management agent handling request",
            "analytics": "Analytics agent processing data request"
        }
        
        response = agent_responses.get(request.target_agent, "Unknown agent")
        
        return {
            "status": "success",
            "inter_agent_communication": {
                "from_agent": "main_coordinator",
                "to_agent": request.target_agent,
                "target_port": target_port,
                "target_url": target_url,
                "message": request.message,
                "priority": request.priority
            },
            "response": response,
            "communication_id": f"COM_{len(self.coordination_history):04d}",
            "timestamp": communication_log["timestamp"],
            "demonstration": f"Showing communication between port 8001 (main) and port {target_port} ({request.target_agent})"
        }

# Initialize agent system
agent_system = SimpleAgentSystem()

# API endpoints
@app.get("/api/v2/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "Calypso Simple Agent API",
        "version": "2.0.0",
        "python_version": sys.version,
        "available_agents": list(AGENT_PORTS.keys()),
        "agent_ports": AGENT_PORTS,
        "timestamp": datetime.now().isoformat()
    }

@app.post("/api/v2/natural-language")
async def process_natural_language(request: NaturalLanguageRequest):
    """Process natural language requests"""
    try:
        result = agent_system.process_natural_language(request)
        return JSONResponse(content=result, status_code=200)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing request: {str(e)}")

@app.post("/api/v2/emergency")
async def handle_emergency(request: EmergencyRequest):
    """Handle emergency coordination requests"""
    try:
        result = agent_system.handle_emergency(request)
        return JSONResponse(content=result, status_code=200)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error handling emergency: {str(e)}")

@app.post("/api/v2/schedule/optimize")
async def optimize_schedule(request: ScheduleOptimizationRequest):
    """Handle schedule optimization requests"""
    try:
        result = agent_system.optimize_schedule(request)
        return JSONResponse(content=result, status_code=200)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error optimizing schedule: {str(e)}")

@app.post("/api/v2/agents/communicate")
async def communicate_with_agent(request: AgentCommunicationRequest):
    """Demonstrate communication between different agent ports"""
    try:
        result = agent_system.communicate_with_agent(request)
        return JSONResponse(content=result, status_code=200)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error communicating with agent: {str(e)}")

@app.get("/api/v2/agents/status")
async def get_agent_status():
    """Get status of all agents and their ports"""
    return {
        "status": "success",
        "agent_system": "Calypso Simple Agent System",
        "main_port": 8001,
        "available_agents": AGENT_PORTS,
        "communication_demo": "Use /api/v2/agents/communicate to test inter-agent communication",
        "system_stats": {
            "coordination_requests": len(agent_system.coordination_history),
            "emergency_logs": len(agent_system.emergency_logs),
            "optimizations": len(agent_system.schedule_optimizations)
        },
        "timestamp": datetime.now().isoformat()
    }

@app.get("/api/v2/demo/ports")
async def demonstrate_ports():
    """Demonstrate the different agent ports and communication"""
    return {
        "status": "success",
        "message": "Multi-port Agent Communication Demonstration",
        "ports": AGENT_PORTS,
        "communication_flow": [
            "Port 8001: Main Coordinator Agent (this service)",
            "Port 8002: Schedule Optimization Agent",
            "Port 8003: Emergency Response Agent", 
            "Port 8004: Communication Management Agent",
            "Port 8005: Analytics and Reporting Agent"
        ],
        "demo_endpoints": [
            "POST /api/v2/agents/communicate - Test inter-agent communication",
            "GET /api/v2/agents/status - Check agent status",
            "POST /api/v2/natural-language - Process natural language",
            "POST /api/v2/emergency - Handle emergencies",
            "POST /api/v2/schedule/optimize - Optimize schedules"
        ],
        "timestamp": datetime.now().isoformat()
    }

if __name__ == "__main__":
    import uvicorn
    print("🤖 Starting Calypso Simple Agent API on port 8001...")
    print("📡 Available agent ports for demonstration:")
    for name, port in AGENT_PORTS.items():
        print(f"   - {name}: http://127.0.0.1:{port}")
    print("\n🚀 Use /api/v2/demo/ports to see the demonstration")
    uvicorn.run(app, host="127.0.0.1", port=8001)
