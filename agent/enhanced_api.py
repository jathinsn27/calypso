"""
Enhanced API layer that integrates Calypso backend with FamilyFlow agent system.
Provides intelligent endpoints with agentic workflows.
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

# Add backend to path
backend_path = Path(__file__).resolve().parent.parent / 'backend'
sys.path.append(str(backend_path))

# Import backend components
from google.auth.transport.requests import Request as GoogleRequest
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
import json

# Import agent integration
from calypso_integration import CalypsoAgentBridge

# Initialize FastAPI app
app = FastAPI(
    title="Calypso Enhanced API with AI Agents",
    description="AI-powered family calendar and coordination system with intelligent agents",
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

# Pydantic models for enhanced API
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

class IntelligentTaskRequest(BaseModel):
    prompt: str
    current_date: datetime
    family_calendars: List[Dict[str, Any]]
    priority: str = "normal"
    deadline: Optional[datetime] = None

class CalendarEventChangeRequest(BaseModel):
    event_id: str
    change_type: str  # cancellation, delay, location_change, modification
    original_time: Optional[datetime] = None
    new_time: Optional[datetime] = None
    original_location: Optional[str] = None
    new_location: Optional[str] = None
    reason: str
    affected_family_members: List[str] = []

# Global instances
agent_bridge = None
family_config = {
    "family_name": "Sample Family",
    "parents": ["Mom", "Dad"],
    "children": ["Child1", "Child2"],
    "backup_contacts": [],
    "preferences": {},
    "patterns": {}
}

# Google Calendar OAuth scopes
SCOPES = ['https://www.googleapis.com/auth/calendar']

async def get_credentials():
    """Get or refresh Google Calendar credentials."""
    creds = None
    token_path = Path(__file__).resolve().parent.parent / 'backend' / 'token.json'
    
    # Load existing token
    if token_path.exists():
        creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)
    
    # If there are no (valid) credentials available, let the user log in
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(GoogleRequest())
        else:
            # For production, you'd want proper OAuth flow
            # For now, assume credentials exist
            raise HTTPException(status_code=500, detail="Google Calendar credentials not available")
        
        # Save the credentials for the next run
        with open(token_path, 'w') as token:
            token.write(creds.to_json())
    
    return creds

async def get_agent_bridge():
    """Get or initialize the agent bridge."""
    global agent_bridge
    if agent_bridge is None:
        try:
            credentials = await get_credentials()
            agent_bridge = CalypsoAgentBridge(credentials, family_config)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to initialize agent bridge: {str(e)}")
    return agent_bridge

# Enhanced API endpoints

@app.get("/api/v2/health")
async def enhanced_health_check():
    """Enhanced health check with agent system status."""
    try:
        bridge = await get_agent_bridge()
        status = await bridge.get_system_status()
        return {
            "status": "healthy",
            "timestamp": datetime.now().isoformat(),
            "version": "2.0.0",
            "system_status": status
        }
    except Exception as e:
        return {
            "status": "degraded",
            "timestamp": datetime.now().isoformat(),
            "error": str(e)
        }

@app.post("/api/v2/natural-language")
async def process_natural_language(
    request: NaturalLanguageRequest,
    bridge: CalypsoAgentBridge = Depends(get_agent_bridge)
):
    """Process natural language requests from family members using AI agents."""
    try:
        sender_info = {
            "name": request.sender_name,
            "role": request.sender_role,
            **request.sender_context
        }
        
        result = await bridge.process_natural_language_request(
            request.message, 
            sender_info
        )
        
        return {
            "status": "success",
            "processing_result": result,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process natural language: {str(e)}")

@app.post("/api/v2/emergency")
async def handle_emergency(
    request: EmergencyRequest,
    bridge: CalypsoAgentBridge = Depends(get_agent_bridge)
):
    """Handle emergency situations with immediate agent coordination."""
    try:
        emergency_details = {
            "type": request.emergency_type,
            "child_name": request.child_name,
            "location": request.location,
            "urgency": request.urgency_level,
            "reason": request.reason,
            "time_critical_minutes": request.time_critical_minutes,
            "timestamp": datetime.now().isoformat()
        }
        
        result = await bridge.emergency_coordination(emergency_details)
        
        return {
            "status": "emergency_processed",
            "coordination_result": result,
            "timestamp": datetime.now().isoformat(),
            "priority": "urgent"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Emergency coordination failed: {str(e)}")

@app.post("/api/v2/calendar/intelligent-change")
async def handle_intelligent_calendar_change(
    request: CalendarEventChangeRequest,
    bridge: CalypsoAgentBridge = Depends(get_agent_bridge)
):
    """Handle calendar changes with intelligent agent coordination."""
    try:
        event_change = {
            "event_id": request.event_id,
            "type": request.change_type,
            "original_time": request.original_time.isoformat() if request.original_time else None,
            "new_time": request.new_time.isoformat() if request.new_time else None,
            "original_location": request.original_location,
            "new_location": request.new_location,
            "reason": request.reason,
            "affected_members": request.affected_family_members
        }
        
        result = await bridge.handle_calendar_event_change(event_change)
        
        return {
            "status": "change_coordinated",
            "coordination_result": result,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Calendar change coordination failed: {str(e)}")

@app.post("/api/v2/tasks/intelligent-assignment")
async def intelligent_task_assignment(
    request: IntelligentTaskRequest,
    bridge: CalypsoAgentBridge = Depends(get_agent_bridge)
):
    """Enhanced task assignment using agent intelligence."""
    try:
        result = await bridge.intelligent_task_assignment(
            request.prompt,
            request.current_date,
            request.family_calendars
        )
        
        return {
            "status": "task_assigned",
            "assignment_result": result,
            "timestamp": datetime.now().isoformat(),
            "priority": request.priority
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Intelligent task assignment failed: {str(e)}")

@app.post("/api/v2/schedule/optimize")
async def optimize_schedule(
    request: ScheduleOptimizationRequest,
    bridge: CalypsoAgentBridge = Depends(get_agent_bridge)
):
    """Optimize family schedule using agent intelligence."""
    try:
        result = await bridge.optimize_family_schedule(request.time_period)
        
        return {
            "status": "optimization_complete",
            "optimization_result": result,
            "goals": request.optimization_goals,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Schedule optimization failed: {str(e)}")

@app.get("/api/v2/agents/status")
async def get_agent_status(bridge: CalypsoAgentBridge = Depends(get_agent_bridge)):
    """Get status of all agents in the system."""
    try:
        status = await bridge.get_system_status()
        
        return {
            "status": "active",
            "agent_details": status,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get agent status: {str(e)}")

@app.post("/api/v2/family/configure")
async def configure_family(family_data: Dict[str, Any]):
    """Configure family settings for the agent system."""
    try:
        global family_config, agent_bridge
        
        # Update family configuration
        family_config.update(family_data)
        
        # Reinitialize agent bridge with new config
        if agent_bridge:
            credentials = await get_credentials()
            agent_bridge = CalypsoAgentBridge(credentials, family_config)
        
        return {
            "status": "family_configured",
            "configuration": family_config,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Family configuration failed: {str(e)}")

@app.get("/api/v2/coordination/active")
async def get_active_coordinations(bridge: CalypsoAgentBridge = Depends(get_agent_bridge)):
    """Get all active coordination requests."""
    try:
        coordinations = bridge.coordinator.get_active_coordinations()
        
        return {
            "status": "success",
            "active_coordinations": coordinations,
            "count": len(coordinations),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get coordinations: {str(e)}")

@app.post("/api/v2/communication/broadcast")
async def broadcast_family_message(
    message: str,
    priority: str = "normal",
    bridge: CalypsoAgentBridge = Depends(get_agent_bridge)
):
    """Broadcast a message to all family members through the agent system."""
    try:
        # Generate contextual messages for each family member
        communications = bridge.communication_gen._run(
            {"message": message, "sender": "system"},
            list(bridge.agents.keys()),
            priority
        )
        
        # Send through agent communication system
        await bridge._send_agent_notifications(communications)
        
        return {
            "status": "message_broadcast",
            "communications": communications,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Message broadcast failed: {str(e)}")

# Backwards compatibility endpoints (proxy to original backend)

@app.get("/api/calendar/events/today")
async def get_todays_events_compat(bridge: CalypsoAgentBridge = Depends(get_agent_bridge)):
    """Backwards compatible endpoint for today's events."""
    try:
        events = await bridge.calendar_api.get_todays_events()
        return {"status": "success", "events": events}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get today's events: {str(e)}")

@app.get("/api/calendar/events/week")
async def get_week_events_compat(bridge: CalypsoAgentBridge = Depends(get_agent_bridge)):
    """Backwards compatible endpoint for week's events."""
    try:
        events = await bridge.calendar_api.get_this_week_events()
        return {"status": "success", "events": events}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get week's events: {str(e)}")

@app.post("/api/checklist/generate")
async def generate_checklist_compat(
    title: str,
    description: str = "",
    min_items: int = 3,
    max_items: int = 7,
    bridge: CalypsoAgentBridge = Depends(get_agent_bridge)
):
    """Backwards compatible checklist generation."""
    try:
        result = await bridge.checklist_generator.generate_meeting_checklist(
            title, description, min_items, max_items
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate checklist: {str(e)}")

# Error handling
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler for the enhanced API."""
    return JSONResponse(
        status_code=500,
        content={
            "status": "error",
            "message": "An unexpected error occurred in the enhanced API",
            "detail": str(exc) if os.getenv("DEBUG") == "true" else "Internal server error",
            "timestamp": datetime.now().isoformat()
        }
    )

if __name__ == "__main__":
    import uvicorn
    
    print("🚀 Calypso Enhanced API with AI Agents")
    print("📖 Documentation: http://127.0.0.1:8001/docs")
    print("🤖 Agent-powered endpoints available at /api/v2/")
    
    uvicorn.run(
        "enhanced_api:app",
        host="127.0.0.1",
        port=8001,
        reload=True,
        log_level="info"
    )
