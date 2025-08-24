#!/usr/bin/env python3
"""Main FastAPI application for Calypso Family Coordination System."""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import json
import logging
import asyncio
import os
from datetime import datetime, timedelta
import uuid

# Import our modules
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from voice.gemini_voice import GeminiVoiceManager
from agents.orchestrator import FamilyFlowOrchestrator, FamilyState, Scenario

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Calypso Family Coordination API",
    description="AI-powered family coordination system with Gemini voice integration",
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

# Global instances
voice_manager: Optional[GeminiVoiceManager] = None
orchestrator: Optional[FamilyFlowOrchestrator] = None
active_connections: Dict[str, WebSocket] = {}

# Pydantic models
class UserLogin(BaseModel):
    username: str
    password: str

class FamilyMember(BaseModel):
    id: str
    name: str
    role: str
    age: Optional[int]
    location: Optional[str]
    workload_score: float

class TaskRequest(BaseModel):
    title: str
    description: Optional[str]
    assigned_to: str
    priority: str
    category: str
    due_date: Optional[str]

class EmergencyRequest(BaseModel):
    description: str
    location: str
    urgency: str
    affected_members: List[str]
    requires_driving: bool

class ChoreDistributionRequest(BaseModel):
    chore_list: List[Dict[str, Any]]
    family_id: str

class EducationalSupportRequest(BaseModel):
    subject: str
    complexity: str
    urgency: str
    affected_members: List[str]
    parent_expertise: Optional[str]

# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize services on startup."""
    global voice_manager, orchestrator
    
    api_key = os.getenv("GOOGLE_GEMINI_API_KEY")
    if not api_key:
        logger.warning("GOOGLE_GEMINI_API_KEY not found in environment variables")
        return
    
    try:
        voice_manager = GeminiVoiceManager(api_key)
        orchestrator = FamilyFlowOrchestrator(api_key)
        logger.info("Successfully initialized Gemini Voice Manager and Orchestrator")
    except Exception as e:
        logger.error(f"Failed to initialize services: {e}")

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "services": {
            "voice_manager": voice_manager is not None,
            "orchestrator": orchestrator is not None
        }
    }

# WebSocket endpoint for real-time voice communication
@app.websocket("/ws/{agent_id}")
async def websocket_endpoint(websocket: WebSocket, agent_id: str):
    """WebSocket endpoint for real-time voice communication."""
    await websocket.accept()
    active_connections[agent_id] = websocket
    
    try:
        # Create Gemini voice session
        if voice_manager:
            await voice_manager.create_session(agent_id, agent_id, "default_family")
        
        # Handle WebSocket messages
        if voice_manager:
            await voice_manager.handle_websocket_connection(websocket, agent_id)
        else:
            # Fallback message handling
            async for message in websocket:
                try:
                    data = json.loads(message)
                    await websocket.send(json.dumps({
                        "type": "error",
                        "message": "Voice manager not available"
                    }))
                except json.JSONDecodeError:
                    continue
                    
    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected for agent {agent_id}")
    except Exception as e:
        logger.error(f"WebSocket error for agent {agent_id}: {e}")
    finally:
        if agent_id in active_connections:
            del active_connections[agent_id]
        if voice_manager:
            await voice_manager.close_session(agent_id)

# REST API endpoints

@app.post("/api/auth/login")
async def login(user_data: UserLogin):
    """User login endpoint."""
    # In a real implementation, validate against Convex database
    # For now, return a mock response
    return {
        "status": "success",
        "token": f"mock_token_{uuid.uuid4()}",
        "user": {
            "id": "user_123",
            "username": user_data.username,
            "role": "parent",
            "family_id": "family_456"
        }
    }

@app.get("/api/family/members")
async def get_family_members(family_id: str):
    """Get family members."""
    # Mock data - in real implementation, query Convex
    return [
        {
            "id": "parent_1",
            "name": "Mom",
            "role": "parent",
            "age": 35,
            "location": "Home",
            "workload_score": 0.6
        },
        {
            "id": "parent_2", 
            "name": "Dad",
            "role": "parent",
            "age": 37,
            "location": "Office",
            "workload_score": 0.8
        },
        {
            "id": "child_1",
            "name": "Emma",
            "role": "child", 
            "age": 12,
            "location": "School",
            "workload_score": 0.3
        }
    ]

@app.post("/api/orchestrator/emergency")
async def handle_emergency(request: EmergencyRequest):
    """Handle emergency coordination."""
    if not orchestrator:
        raise HTTPException(status_code=503, detail="Orchestrator not available")
    
    try:
        # Create mock family state
        family_state = FamilyState(
            family_id="family_456",
            current_datetime=datetime.utcnow().isoformat(),
            members=[
                {
                    "id": "parent_1",
                    "name": "Mom",
                    "role": "parent",
                    "location": "Home",
                    "workloadScore": 0.6
                },
                {
                    "id": "parent_2",
                    "name": "Dad", 
                    "role": "parent",
                    "location": "Office",
                    "workloadScore": 0.8
                }
            ],
            schedules=[],
            tasks=[],
            recent_history=[]
        )
        
        # Get orchestrator decision
        decision = await orchestrator.handle_emergency_pickup(family_state, request.dict())
        
        return {
            "status": "success",
            "decision": decision.dict()
        }
        
    except Exception as e:
        logger.error(f"Error handling emergency: {e}")
        raise HTTPException(status_code=500, detail="Failed to handle emergency")

@app.post("/api/orchestrator/chores")
async def distribute_chores(request: ChoreDistributionRequest):
    """Distribute weekly chores."""
    if not orchestrator:
        raise HTTPException(status_code=503, detail="Orchestrator not available")
    
    try:
        # Create mock family state
        family_state = FamilyState(
            family_id=request.family_id,
            current_datetime=datetime.utcnow().isoformat(),
            members=[
                {
                    "id": "parent_1",
                    "name": "Mom",
                    "role": "parent",
                    "workloadScore": 0.6
                },
                {
                    "id": "parent_2",
                    "name": "Dad",
                    "role": "parent", 
                    "workloadScore": 0.8
                },
                {
                    "id": "child_1",
                    "name": "Emma",
                    "role": "child",
                    "workloadScore": 0.3
                }
            ],
            schedules=[],
            tasks=[],
            recent_history=[]
        )
        
        # Get orchestrator decision
        decision = await orchestrator.distribute_weekly_chores(family_state, request.chore_list)
        
        return {
            "status": "success",
            "decision": decision.dict()
        }
        
    except Exception as e:
        logger.error(f"Error distributing chores: {e}")
        raise HTTPException(status_code=500, detail="Failed to distribute chores")

@app.post("/api/orchestrator/education")
async def handle_educational_support(request: EducationalSupportRequest):
    """Handle educational support requests."""
    if not orchestrator:
        raise HTTPException(status_code=503, detail="Orchestrator not available")
    
    try:
        # Create mock family state
        family_state = FamilyState(
            family_id="family_456",
            current_datetime=datetime.utcnow().isoformat(),
            members=[
                {
                    "id": "parent_1",
                    "name": "Mom",
                    "role": "parent",
                    "workloadScore": 0.6
                },
                {
                    "id": "parent_2",
                    "name": "Dad",
                    "role": "parent",
                    "workloadScore": 0.8
                },
                {
                    "id": "child_1",
                    "name": "Emma",
                    "role": "child",
                    "workloadScore": 0.3
                }
            ],
            schedules=[],
            tasks=[],
            recent_history=[]
        )
        
        # Get orchestrator decision
        decision = await orchestrator.handle_homework_help(family_state, request.dict())
        
        return {
            "status": "success",
            "decision": decision.dict()
        }
        
    except Exception as e:
        logger.error(f"Error handling educational support: {e}")
        raise HTTPException(status_code=500, detail="Failed to handle educational support")

@app.get("/api/voice/sessions")
async def get_voice_sessions():
    """Get active voice sessions."""
    if not voice_manager:
        return {"sessions": []}
    
    return {
        "sessions": voice_manager.list_active_sessions()
    }

@app.delete("/api/voice/sessions/{session_id}")
async def close_voice_session(session_id: str):
    """Close a voice session."""
    if not voice_manager:
        raise HTTPException(status_code=503, detail="Voice manager not available")
    
    success = await voice_manager.close_session(session_id)
    if success:
        return {"status": "success", "message": f"Session {session_id} closed"}
    else:
        raise HTTPException(status_code=404, detail="Session not found")

# Error handlers
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler."""
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
