#!/usr/bin/env python3
"""
Enhanced Family Coordination API - Complete Production System
Comprehensive multi-agent family coordination with CrewAI
"""

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import os
import asyncio
import json
import uuid
from enum import Enum

# Import enhanced modules
from enhanced_family_agents import EnhancedFamilyAgents, FamilyRole
from enhanced_scenario_handlers import EnhancedScenarioHandler, ScenarioType
from enhanced_communication_protocol import (
    EnhancedCommunicationProtocol, 
    MessageType, 
    Priority,
    AgentMessage
)
from convex_integration import ConvexClient, FamilyStateManager

# Import LLM
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

# Load environment
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="Calypso Family Coordination API",
    description="Complete AI-powered multi-agent family coordination system",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============= Pydantic Models =============

class FamilyMember(BaseModel):
    id: str
    name: str
    role: str
    age: Optional[int] = None
    status: str = "available"
    location: str = "home"

class ScenarioRequest(BaseModel):
    scenario_type: str
    data: Dict[str, Any] = {}
    priority: str = "normal"

class MessageRequest(BaseModel):
    sender: str
    recipients: List[str]
    subject: str
    content: Dict[str, Any]
    message_type: str = "notification"
    priority: str = "normal"
    requires_response: bool = False

class EmergencyRequest(BaseModel):
    child_name: str
    emergency_type: str
    location: str
    description: str
    severity: str = "moderate"

class ChoreAssignmentRequest(BaseModel):
    day: str = "Saturday"
    time: str = "9:00 AM"
    custom_chores: Optional[List[Dict[str, Any]]] = None

class EducationSupportRequest(BaseModel):
    child_name: str
    subject: str
    problem_description: str
    urgency: str = "normal"

class CalendarEventRequest(BaseModel):
    title: str
    description: str
    start_time: str
    end_time: str
    participants: List[str]
    location: Optional[str] = None
    event_type: str = "event"

class CoordinationRequest(BaseModel):
    subject: str
    participants: List[str]
    task_description: str
    priority: str = "normal"
    deadline: Optional[str] = None

# ============= Global State =============

class FamilyCoordinationSystem:
    """Central system managing all family coordination"""
    
    def __init__(self):
        self.llm = self._init_llm()
        self.family_agents = EnhancedFamilyAgents(llm=self.llm)
        self.agents = self.family_agents.create_all_agents()
        self.scenario_handler = EnhancedScenarioHandler(self.family_agents)
        self.communication = EnhancedCommunicationProtocol()
        self.state_manager = None
        self.convex_client = None
        self._init_convex()
        self.websocket_connections: Dict[str, WebSocket] = {}
        
    def _init_llm(self):
        """Initialize LLM"""
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            print("Warning: GEMINI_API_KEY not found")
            return None
        
        return ChatGoogleGenerativeAI(
            model="gemini-1.5-flash",
            google_api_key=api_key,
            temperature=0.7
        )
    
    def _init_convex(self):
        """Initialize Convex if available"""
        try:
            deployment_url = os.getenv("CONVEX_DEPLOYMENT_URL")
            if deployment_url:
                self.convex_client = ConvexClient(deployment_url)
                self.state_manager = FamilyStateManager(self.convex_client)
        except Exception as e:
            print(f"Convex init failed: {e}")

# Initialize system
system = FamilyCoordinationSystem()

# ============= WebSocket Manager =============

class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
    
    async def connect(self, websocket: WebSocket, client_id: str):
        await websocket.accept()
        self.active_connections[client_id] = websocket
    
    def disconnect(self, client_id: str):
        if client_id in self.active_connections:
            del self.active_connections[client_id]
    
    async def send_personal_message(self, message: str, client_id: str):
        if client_id in self.active_connections:
            await self.active_connections[client_id].send_text(message)
    
    async def broadcast(self, message: str):
        for connection in self.active_connections.values():
            await connection.send_text(message)

manager = ConnectionManager()

# ============= API Endpoints =============

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "Calypso Family Coordination API",
        "version": "2.0.0",
        "status": "operational",
        "endpoints": {
            "docs": "/docs",
            "health": "/health",
            "family": "/api/family",
            "scenarios": "/api/scenarios",
            "messages": "/api/messages",
            "websocket": "/ws/{client_id}"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "components": {
            "llm": "connected" if system.llm else "disconnected",
            "convex": "connected" if system.convex_client else "disconnected",
            "agents": len(system.agents),
            "websocket_connections": len(manager.active_connections)
        },
        "timestamp": datetime.now().isoformat()
    }

# ============= Family Management =============

@app.get("/api/family")
async def get_family_status():
    """Get current family status"""
    summary = system.family_agents.get_family_summary()
    return {
        "status": "success",
        "data": summary
    }

@app.get("/api/family/members")
async def get_family_members():
    """Get all family members"""
    members = []
    for role, profile in system.family_agents.profiles.items():
        members.append({
            "id": role,
            "name": profile.name,
            "role": profile.role.value,
            "age": profile.age,
            "status": profile.current_status,
            "location": profile.current_location,
            "activities": profile.activities,
            "priority_focus": profile.priority_focus
        })
    return {"status": "success", "members": members}

@app.post("/api/family/members/{member_id}/status")
async def update_member_status(member_id: str, status: Dict[str, Any]):
    """Update a family member's status"""
    system.family_agents.update_agent_status(
        member_id,
        status.get("status", "available"),
        status.get("location")
    )
    
    # Broadcast update
    await manager.broadcast(json.dumps({
        "type": "status_update",
        "member": member_id,
        "status": status
    }))
    
    return {"status": "success", "message": f"Status updated for {member_id}"}

# ============= Scenario Execution =============

@app.get("/api/scenarios")
async def list_scenarios():
    """List available scenarios"""
    scenarios = [
        {
            "id": scenario.value,
            "name": scenario.name.replace("_", " ").title(),
            "description": f"Handle {scenario.value} scenario"
        }
        for scenario in ScenarioType
    ]
    return {"status": "success", "scenarios": scenarios}

@app.post("/api/scenarios/execute")
async def execute_scenario(request: ScenarioRequest, background_tasks: BackgroundTasks):
    """Execute a specific scenario"""
    try:
        scenario_type = ScenarioType(request.scenario_type)
        
        # Run scenario in background for long operations
        background_tasks.add_task(
            run_scenario_async,
            scenario_type,
            request.data
        )
        
        return {
            "status": "accepted",
            "message": f"Scenario {request.scenario_type} started",
            "scenario_id": str(uuid.uuid4())
        }
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid scenario type")

async def run_scenario_async(scenario_type: ScenarioType, data: Dict[str, Any]):
    """Run scenario asynchronously"""
    result = system.scenario_handler.run_scenario(scenario_type, data)
    
    # Broadcast result
    await manager.broadcast(json.dumps({
        "type": "scenario_complete",
        "scenario": scenario_type.value,
        "result": result
    }))

@app.post("/api/scenarios/emergency")
async def handle_emergency(request: EmergencyRequest):
    """Handle emergency situation"""
    # Create emergency message
    emergency_msg = await system.communication.broadcast_emergency(
        subject=f"{request.child_name} - {request.emergency_type}",
        content={
            "child": request.child_name,
            "type": request.emergency_type,
            "location": request.location,
            "description": request.description,
            "severity": request.severity
        }
    )
    
    # Run emergency scenario
    scenario_data = {
        "child_name": request.child_name,
        "symptoms": request.description,
        "location": request.location,
        "severity": request.severity
    }
    
    result = system.scenario_handler.handle_sick_child(scenario_data)
    
    return {
        "status": "emergency_handled",
        "message_id": emergency_msg.id,
        "result": result
    }

@app.post("/api/scenarios/chores")
async def assign_chores(request: ChoreAssignmentRequest):
    """Assign chores to family members"""
    scenario_data = {
        "day": request.day,
        "time": request.time
    }
    
    if request.custom_chores:
        scenario_data["custom_chores"] = request.custom_chores
    
    result = system.scenario_handler.handle_chore_assignment(scenario_data)
    
    return {
        "status": "success",
        "assignments": result
    }

@app.post("/api/scenarios/education")
async def provide_education_support(request: EducationSupportRequest):
    """Provide educational support"""
    scenario_data = {
        "child_name": request.child_name,
        "subject": request.subject,
        "problem": request.problem_description,
        "time": datetime.now().strftime("%I:%M %p")
    }
    
    result = system.scenario_handler.handle_education_support(scenario_data)
    
    return {
        "status": "success",
        "support_provided": result
    }

# ============= Communication =============

@app.post("/api/messages/send")
async def send_message(request: MessageRequest):
    """Send a message between agents"""
    message = system.communication.create_message(
        sender=request.sender,
        recipients=request.recipients,
        subject=request.subject,
        content=request.content,
        message_type=MessageType(request.message_type),
        priority=Priority(request.priority),
        requires_response=request.requires_response
    )
    
    await system.communication.send_message(message)
    
    # Broadcast to WebSocket clients
    await manager.broadcast(json.dumps({
        "type": "new_message",
        "message": message.to_dict()
    }))
    
    return {
        "status": "success",
        "message_id": message.id,
        "recipients": message.recipients
    }

@app.get("/api/messages/history")
async def get_message_history(agent: Optional[str] = None, limit: int = 50):
    """Get message history"""
    history = system.communication.message_history
    
    if agent:
        history = [m for m in history if agent in m.recipients or m.sender == agent]
    
    # Limit results
    history = history[-limit:]
    
    return {
        "status": "success",
        "messages": [m.to_dict() for m in history],
        "total": len(history)
    }

@app.get("/api/messages/metrics")
async def get_communication_metrics():
    """Get communication system metrics"""
    metrics = system.communication.get_communication_metrics()
    return {
        "status": "success",
        "metrics": metrics
    }

# ============= Calendar Management =============

@app.post("/api/calendar/events")
async def create_calendar_event(request: CalendarEventRequest):
    """Create a calendar event"""
    if system.state_manager:
        event_id = await system.state_manager.add_calendar_event({
            "title": request.title,
            "description": request.description,
            "start_time": request.start_time,
            "end_time": request.end_time,
            "participants": request.participants,
            "location": request.location,
            "type": request.event_type
        })
        
        return {
            "status": "success",
            "event_id": event_id
        }
    
    return {
        "status": "success",
        "message": "Event created (local mode)",
        "event": request.dict()
    }

@app.get("/api/calendar/events")
async def get_calendar_events(start_date: Optional[str] = None, end_date: Optional[str] = None):
    """Get calendar events"""
    if system.state_manager:
        events = await system.state_manager.get_calendar_events({
            "start": start_date,
            "end": end_date
        })
        return {
            "status": "success",
            "events": events
        }
    
    # Mock data for local mode
    return {
        "status": "success",
        "events": [
            {
                "title": "Emma's Volleyball Game",
                "start_time": "2024-01-20T18:00:00",
                "participants": ["Emma", "Mom"]
            },
            {
                "title": "Max's Soccer Practice",
                "start_time": "2024-01-21T16:00:00",
                "participants": ["Max", "Dad"]
            }
        ]
    }

# ============= Coordination =============

@app.post("/api/coordination/request")
async def request_coordination(request: CoordinationRequest):
    """Request multi-agent coordination"""
    thread = await system.communication.coordinate_agents({
        "subject": request.subject,
        "participants": request.participants,
        "task_description": request.task_description,
        "priority": Priority(request.priority),
        "deadline": request.deadline
    })
    
    return {
        "status": "success",
        "thread_id": thread.thread_id,
        "participants": thread.participants
    }

@app.get("/api/coordination/threads")
async def get_coordination_threads():
    """Get active coordination threads"""
    threads = system.communication.get_active_threads()
    return {
        "status": "success",
        "threads": [
            {
                "thread_id": t.thread_id,
                "subject": t.subject,
                "participants": t.participants,
                "message_count": len(t.messages),
                "last_activity": t.last_activity.isoformat()
            }
            for t in threads
        ]
    }

# ============= WebSocket for Real-time Updates =============

@app.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    """WebSocket endpoint for real-time communication"""
    await manager.connect(websocket, client_id)
    
    try:
        # Send initial connection confirmation
        await websocket.send_text(json.dumps({
            "type": "connection",
            "status": "connected",
            "client_id": client_id
        }))
        
        while True:
            # Receive and process messages
            data = await websocket.receive_text()
            message = json.loads(data)
            
            # Handle different message types
            if message.get("type") == "ping":
                await websocket.send_text(json.dumps({"type": "pong"}))
            
            elif message.get("type") == "subscribe":
                # Subscribe to specific updates
                await websocket.send_text(json.dumps({
                    "type": "subscribed",
                    "channels": message.get("channels", [])
                }))
            
            elif message.get("type") == "message":
                # Relay message to other clients
                await manager.broadcast(data)
            
    except WebSocketDisconnect:
        manager.disconnect(client_id)
        await manager.broadcast(json.dumps({
            "type": "disconnection",
            "client_id": client_id
        }))

# ============= Startup and Shutdown =============

@app.on_event("startup")
async def startup_event():
    """Initialize system on startup"""
    print("🚀 Calypso Family Coordination System Starting...")
    
    # Initialize family if using Convex
    if system.state_manager:
        try:
            family_data = {
                "name": "The Johnsons",
                "members": [
                    {"name": "Sarah", "role": "mom"},
                    {"name": "John", "role": "dad"},
                    {"name": "Emma", "role": "child1"},
                    {"name": "Max", "role": "child2"}
                ]
            }
            await system.state_manager.initialize_family(family_data)
            print("✅ Family initialized in Convex")
        except Exception as e:
            print(f"⚠️ Convex initialization failed: {e}")
    
    print("✅ System ready!")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    print("🛑 Shutting down Calypso...")
    
    if system.convex_client:
        await system.convex_client.close()
    
    print("👋 Goodbye!")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)