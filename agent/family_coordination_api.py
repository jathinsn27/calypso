"""FastAPI endpoints for Family Coordination Agent System"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from enum import Enum
import asyncio
import json

# Import our agent modules
from family_agents import FamilyAgents, FamilyRole
from scenario_handlers import ScenarioHandler, ScenarioType
from communication_protocol import CommunicationProtocol, MessageType, Priority
from family_state_manager import FamilyStateManager, ActivityStatus

# Initialize FastAPI app
app = FastAPI(
    title="Calypso Family Coordination API",
    description="AI-powered multi-agent family coordination system",
    version="2.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize system components
family_agents = FamilyAgents()
state_manager = FamilyStateManager()
communication = CommunicationProtocol()
scenario_handler = ScenarioHandler(family_agents)

# Pydantic models for API
class ScenarioRequest(BaseModel):
    scenario_type: str
    data: Dict[str, Any]
    priority: str = "normal"

class ActivityRequest(BaseModel):
    title: str
    participant: str
    location: str
    start_time: datetime
    end_time: datetime
    priority: str = "medium"
    recurring: bool = False

class MessageRequest(BaseModel):
    sender: str
    recipient: str
    subject: str
    content: Dict[str, Any]
    priority: str = "normal"
    requires_response: bool = False

class StateUpdateRequest(BaseModel):
    member_id: str
    location: Optional[str] = None
    status: Optional[str] = None
    current_activity: Optional[str] = None

class ConflictResolutionRequest(BaseModel):
    conflict_id: str
    resolution: Dict[str, Any]

# Health check endpoint
@app.get("/api/agents/health")
async def health_check():
    """Health check for agent system"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "components": {
            "agents": "operational",
            "state_manager": "operational",
            "communication": "operational"
        }
    }

# Agent management endpoints
@app.get("/api/agents/list")
async def list_agents():
    """List all family agents and their current status"""
    agents_info = []
    
    for role in FamilyRole:
        if role != FamilyRole.ORCHESTRATOR:
            member_state = state_manager.family_members.get(role.value)
            if member_state:
                agents_info.append({
                    "id": role.value,
                    "name": member_state.name,
                    "role": member_state.role,
                    "status": member_state.status,
                    "location": member_state.current_location,
                    "current_activity": member_state.current_activity
                })
    
    return {
        "agents": agents_info,
        "orchestrator_status": "active"
    }

@app.get("/api/agents/{agent_id}/status")
async def get_agent_status(agent_id: str):
    """Get detailed status of a specific agent"""
    member_state = state_manager.family_members.get(agent_id)
    
    if not member_state:
        raise HTTPException(status_code=404, detail=f"Agent {agent_id} not found")
    
    return {
        "agent_id": agent_id,
        "state": member_state.to_dict(),
        "pending_messages": len(communication.get_pending_responses(agent_id)),
        "next_activity": member_state.next_activity,
        "next_activity_time": member_state.next_activity_time.isoformat() if member_state.next_activity_time else None
    }

# Scenario execution endpoints
@app.post("/api/scenarios/execute")
async def execute_scenario(request: ScenarioRequest, background_tasks: BackgroundTasks):
    """Execute a family coordination scenario"""
    try:
        scenario_type = ScenarioType(request.scenario_type)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid scenario type: {request.scenario_type}")
    
    # Create emergency broadcast if high priority
    if request.priority == "emergency":
        communication.create_emergency_broadcast(
            subject=f"Emergency Scenario: {scenario_type.value}",
            content=request.data
        )
    
    # Execute scenario
    result = scenario_handler.run_scenario(scenario_type, request.data)
    
    # Update state based on scenario outcome
    background_tasks.add_task(update_state_after_scenario, result)
    
    return {
        "scenario": request.scenario_type,
        "status": "executed",
        "result": result,
        "timestamp": datetime.now().isoformat()
    }

@app.get("/api/scenarios/types")
async def get_scenario_types():
    """Get all available scenario types"""
    return {
        "scenarios": [
            {
                "type": scenario.value,
                "name": scenario.value.replace("_", " ").title(),
                "description": get_scenario_description(scenario)
            }
            for scenario in ScenarioType
        ]
    }

# Activity management endpoints
@app.post("/api/activities/create")
async def create_activity(request: ActivityRequest):
    """Create a new family activity"""
    activity = state_manager.add_activity(
        title=request.title,
        participant=request.participant,
        location=request.location,
        start_time=request.start_time,
        end_time=request.end_time,
        priority=request.priority,
        recurring=request.recurring
    )
    
    # Check for conflicts
    conflicts = [c for c in state_manager.conflicts if activity.id in c.get("activities", [])]
    
    return {
        "activity": activity.to_dict(),
        "conflicts": conflicts,
        "status": "created"
    }

@app.get("/api/activities/schedule/{date}")
async def get_family_schedule(date: str):
    """Get family schedule for a specific date"""
    try:
        schedule_date = datetime.fromisoformat(date)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format")
    
    schedule = state_manager.get_family_schedule(schedule_date)
    
    return {
        "date": date,
        "schedule": schedule,
        "conflicts": [c for c in state_manager.conflicts if c["status"] == "unresolved"]
    }

@app.get("/api/activities/conflicts")
async def get_conflicts():
    """Get all unresolved scheduling conflicts"""
    unresolved = [c for c in state_manager.conflicts if c["status"] == "unresolved"]
    
    return {
        "conflicts": unresolved,
        "count": len(unresolved)
    }

@app.post("/api/activities/resolve-conflict")
async def resolve_conflict(request: ConflictResolutionRequest):
    """Resolve a scheduling conflict"""
    state_manager.resolve_conflict(request.conflict_id, request.resolution)
    
    return {
        "conflict_id": request.conflict_id,
        "status": "resolved",
        "resolution": request.resolution
    }

# Communication endpoints
@app.post("/api/messages/send")
async def send_message(request: MessageRequest):
    """Send a message between agents"""
    message = communication.create_message(
        sender=request.sender,
        recipient=request.recipient,
        subject=request.subject,
        content=request.content,
        priority=Priority(request.priority),
        requires_response=request.requires_response
    )
    
    success = communication.send_message(message)
    
    return {
        "message_id": message.id,
        "status": "sent" if success else "failed",
        "timestamp": message.timestamp.isoformat()
    }

@app.get("/api/messages/history")
async def get_message_history(
    agent: Optional[str] = None,
    message_type: Optional[str] = None,
    hours: int = 24
):
    """Get message history with filters"""
    since = datetime.now() - timedelta(hours=hours)
    
    msg_type = MessageType(message_type) if message_type else None
    history = communication.get_message_history(agent, msg_type, since)
    
    return {
        "messages": [msg.to_dict() for msg in history],
        "count": len(history),
        "filters": {
            "agent": agent,
            "type": message_type,
            "since": since.isoformat()
        }
    }

@app.get("/api/messages/pending")
async def get_pending_messages(agent: Optional[str] = None):
    """Get messages awaiting response"""
    pending = communication.get_pending_responses(agent)
    
    return {
        "pending": [msg.to_dict() for msg in pending],
        "count": len(pending)
    }

@app.get("/api/messages/summary")
async def get_communication_summary():
    """Get communication activity summary"""
    return communication.get_communication_summary()

# State management endpoints
@app.post("/api/state/update")
async def update_member_state(request: StateUpdateRequest):
    """Update a family member's state"""
    state_manager.update_member_state(
        member_id=request.member_id,
        location=request.location,
        status=request.status,
        current_activity=request.current_activity
    )
    
    return {
        "member_id": request.member_id,
        "status": "updated",
        "new_state": state_manager.family_members[request.member_id].to_dict()
    }

@app.get("/api/state/summary")
async def get_state_summary():
    """Get current family state summary"""
    return state_manager.get_state_summary()

@app.get("/api/state/availability/{member_id}")
async def get_member_availability(member_id: str, date: str, duration: int = 60):
    """Get available time slots for a family member"""
    try:
        check_date = datetime.fromisoformat(date)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format")
    
    slots = state_manager.get_member_availability(member_id, check_date, duration)
    
    return {
        "member_id": member_id,
        "date": date,
        "available_slots": [
            {
                "start": slot[0].isoformat(),
                "end": slot[1].isoformat(),
                "duration_minutes": (slot[1] - slot[0]).total_seconds() / 60
            }
            for slot in slots
        ]
    }

# Demo scenarios endpoint
@app.post("/api/demo/run-scenario/{scenario_name}")
async def run_demo_scenario(scenario_name: str):
    """Run a predefined demo scenario"""
    demo_scenarios = {
        "soccer_cancelled": {
            "type": ScenarioType.ACTIVITY_CANCELLED,
            "data": {
                "child_name": "Max",
                "activity": "soccer practice",
                "reason": "field flooding from rain",
                "time": "4:00 PM"
            }
        },
        "double_pickup": {
            "type": ScenarioType.DOUBLE_BOOKING,
            "data": {
                "event1": {
                    "name": "Emma's volleyball game",
                    "time": "3:30 PM",
                    "location": "High School Gym"
                },
                "event2": {
                    "name": "Max's piano recital",
                    "time": "3:45 PM",
                    "location": "Music Academy"
                }
            }
        },
        "sick_child": {
            "type": ScenarioType.EMERGENCY_PICKUP,
            "data": {
                "child_name": "Max",
                "location": "school nurse office",
                "urgency": "immediate",
                "symptoms": "fever of 101°F and headache"
            }
        },
        "car_breakdown": {
            "type": ScenarioType.TRANSPORTATION_ISSUE,
            "data": {
                "issue": "car won't start - dead battery",
                "parent": "Dad",
                "pickups": [
                    {"child": "Emma", "time": "3:00 PM", "location": "school"},
                    {"child": "Max", "time": "4:30 PM", "location": "soccer field"}
                ]
            }
        },
        "forgotten_uniform": {
            "type": ScenarioType.FORGOTTEN_ITEM,
            "data": {
                "child_name": "Emma",
                "item": "volleyball uniform",
                "needed_by": "2:00 PM",
                "location": "school",
                "importance": "high - championship game"
            }
        }
    }
    
    if scenario_name not in demo_scenarios:
        raise HTTPException(status_code=404, detail=f"Demo scenario '{scenario_name}' not found")
    
    scenario = demo_scenarios[scenario_name]
    result = scenario_handler.run_scenario(scenario["type"], scenario["data"])
    
    return {
        "demo": scenario_name,
        "executed": True,
        "result": result,
        "timestamp": datetime.now().isoformat()
    }

@app.get("/api/demo/scenarios")
async def get_demo_scenarios():
    """Get list of available demo scenarios"""
    return {
        "scenarios": [
            {
                "id": "soccer_cancelled",
                "name": "Soccer Practice Cancelled",
                "description": "Handle last-minute activity cancellation"
            },
            {
                "id": "double_pickup",
                "name": "Double Booking Conflict",
                "description": "Both kids need pickup at same time"
            },
            {
                "id": "sick_child",
                "name": "Sick Child at School",
                "description": "Emergency pickup required"
            },
            {
                "id": "car_breakdown",
                "name": "Car Breakdown",
                "description": "Transportation emergency"
            },
            {
                "id": "forgotten_uniform",
                "name": "Forgotten Sports Uniform",
                "description": "Urgent item delivery needed"
            }
        ]
    }

# Helper functions
async def update_state_after_scenario(result: Dict[str, Any]):
    """Update system state after scenario execution"""
    # Save state for persistence
    state_manager.save_state()
    
def get_scenario_description(scenario_type: ScenarioType) -> str:
    """Get description for scenario type"""
    descriptions = {
        ScenarioType.ACTIVITY_CANCELLED: "Handle cancelled activities and reschedule",
        ScenarioType.SCHEDULE_CONFLICT: "Resolve overlapping commitments",
        ScenarioType.EMERGENCY_PICKUP: "Coordinate urgent pickup requests",
        ScenarioType.TRANSPORTATION_ISSUE: "Handle vehicle problems and alternatives",
        ScenarioType.DOUBLE_BOOKING: "Manage simultaneous events",
        ScenarioType.FORGOTTEN_ITEM: "Deliver forgotten items urgently",
        ScenarioType.SICK_CHILD: "Handle sick child pickup and care",
        ScenarioType.WORK_CONFLICT: "Balance work and family obligations",
        ScenarioType.WEATHER_DISRUPTION: "Adapt to weather-related changes",
        ScenarioType.LAST_MINUTE_CHANGE: "Handle sudden plan changes",
        ScenarioType.PERMISSION_NEEDED: "Get parent approval for activities",
        ScenarioType.CARPOOL_ARRANGEMENT: "Coordinate shared transportation"
    }
    return descriptions.get(scenario_type, "Handle family coordination scenario")

# WebSocket endpoint for real-time updates (optional)
from fastapi import WebSocket, WebSocketDisconnect
from typing import Set

class ConnectionManager:
    def __init__(self):
        self.active_connections: Set[WebSocket] = set()
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.add(websocket)
    
    def disconnect(self, websocket: WebSocket):
        self.active_connections.discard(websocket)
    
    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except:
                pass

manager = ConnectionManager()

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket for real-time agent updates"""
    await manager.connect(websocket)
    try:
        while True:
            # Send periodic updates
            await asyncio.sleep(5)
            summary = state_manager.get_state_summary()
            await websocket.send_json({
                "type": "state_update",
                "data": summary,
                "timestamp": datetime.now().isoformat()
            })
    except WebSocketDisconnect:
        manager.disconnect(websocket)

if __name__ == "__main__":
    import uvicorn
    
    print("🚀 Calypso Family Coordination API")
    print("📖 Documentation: http://127.0.0.1:8001/docs")
    
    uvicorn.run(
        "family_coordination_api:app",
        host="127.0.0.1",
        port=8001,
        reload=True,
        log_level="info"
    )