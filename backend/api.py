#!/usr/bin/env python3
"""FastAPI backend for Calypso - AI-powered family calendar and checklist system."""

from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse, JSONResponse
from pydantic import BaseModel, field_validator
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import os
import asyncio
from pathlib import Path

# Import our existing modules
from checklist import ChecklistGenerator
from google_calendar import GoogleCalendarAPI
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
import json

# Initialize FastAPI app
app = FastAPI(
    title="Calypso API",
    description="AI-powered family calendar and checklist system",
    version="1.0.0"
)

# Add CORS middleware for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173", "http://127.0.0.1:3000", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models for API requests/responses
class ChecklistRequest(BaseModel):
    title: str
    description: Optional[str] = ""
    min_items: int = 3
    max_items: int = 7
    
    @field_validator('min_items', 'max_items')
    @classmethod
    def validate_items(cls, v):
        if v < 1 or v > 15:
            raise ValueError('Item count must be between 1 and 15')
        return v

class ChecklistResponse(BaseModel):
    status: str
    message: str
    checklist: Optional[List[Dict[str, str]]] = None
    count: Optional[int] = None

class CalendarEventRequest(BaseModel):
    title: str
    description: Optional[str] = ""
    start_time: datetime
    end_time: datetime
    attendees: List[str] = []
    location: Optional[str] = None
    conference_solution: bool = True

class CalendarEvent(BaseModel):
    id: str
    title: str
    description: Optional[str]
    start: datetime
    end: datetime
    attendees: List[str]
    location: Optional[str]
    html_link: Optional[str]
    meet_link: Optional[str]

# Global instances
checklist_generator = None
calendar_api = None

# Google Calendar OAuth scopes
SCOPES = ['https://www.googleapis.com/auth/calendar']

async def get_credentials():
    """Get or refresh Google Calendar credentials."""
    creds = None
    token_path = Path(__file__).resolve().parent / 'token.json'
    credentials_path = Path(__file__).resolve().parent / 'credentials.json'
    
    # Load existing token
    if token_path.exists():
        creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)
    
    # If there are no (valid) credentials available, let the user log in
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not credentials_path.exists():
                raise FileNotFoundError(
                    f"credentials.json not found at {credentials_path}. "
                    "Please download it from Google Cloud Console."
                )
            flow = InstalledAppFlow.from_client_secrets_file(
                str(credentials_path), SCOPES)
            creds = flow.run_local_server(port=0)
        
        # Save the credentials for the next run
        with open(token_path, 'w') as token:
            token.write(creds.to_json())
    
    return creds

async def get_checklist_generator():
    """Get or initialize the checklist generator."""
    global checklist_generator
    if checklist_generator is None:
        try:
            checklist_generator = ChecklistGenerator()
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to initialize checklist generator: {str(e)}")
    return checklist_generator

async def get_calendar_api():
    """Get or initialize the Google Calendar API."""
    global calendar_api
    if calendar_api is None:
        try:
            credentials = await get_credentials()
            calendar_api = GoogleCalendarAPI(credentials)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to initialize Google Calendar API: {str(e)}")
    return calendar_api

# Health check endpoint
@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    }

# Checklist endpoints
@app.post("/api/checklist/generate", response_model=ChecklistResponse)
async def generate_checklist(
    request: ChecklistRequest,
    generator: ChecklistGenerator = Depends(get_checklist_generator)
):
    """Generate a meeting checklist using AI."""
    try:
        result = await generator.generate_meeting_checklist(
            title=request.title,
            description=request.description,
            min_items=request.min_items,
            max_items=request.max_items
        )
        return ChecklistResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate checklist: {str(e)}")

# Google Calendar endpoints
@app.get("/api/calendar/events/today")
async def get_todays_events(calendar: GoogleCalendarAPI = Depends(get_calendar_api)):
    """Get today's calendar events."""
    try:
        events = await calendar.get_todays_events()
        return {"status": "success", "events": events}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get today's events: {str(e)}")

@app.get("/api/calendar/events/week")
async def get_this_week_events(calendar: GoogleCalendarAPI = Depends(get_calendar_api)):
    """Get this week's calendar events."""
    try:
        events = await calendar.get_this_week_events()
        return {"status": "success", "events": events}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get week's events: {str(e)}")

@app.get("/api/calendar/events/next-week")
async def get_next_week_events(calendar: GoogleCalendarAPI = Depends(get_calendar_api)):
    """Get next week's calendar events."""
    try:
        events = await calendar.get_next_week_events()
        return {"status": "success", "events": events}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get next week's events: {str(e)}")

@app.post("/api/calendar/events")
async def create_calendar_event(
    request: CalendarEventRequest,
    calendar: GoogleCalendarAPI = Depends(get_calendar_api)
):
    """Create a new calendar event."""
    try:
        event = await calendar.schedule_meeting(
            title=request.title,
            description=request.description,
            start_time=request.start_time,
            end_time=request.end_time,
            attendees=request.attendees,
            location=request.location,
            conference_solution=request.conference_solution
        )
        return {
            "status": "success", 
            "message": "Event created successfully",
            "event": {
                "id": event.get('id'),
                "title": event.get('summary'),
                "start": event.get('start', {}).get('dateTime'),
                "end": event.get('end', {}).get('dateTime'),
                "html_link": event.get('htmlLink'),
                "meet_link": event.get('hangoutLink')
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create calendar event: {str(e)}")

# Combined AI endpoint for task assignment (matching new_ui functionality)
class TaskAssignmentRequest(BaseModel):
    prompt: str
    current_date: datetime
    family_calendars: List[Dict[str, Any]]

@app.post("/api/ai/task-assignment")
async def assign_task(request: TaskAssignmentRequest):
    """Assign tasks to family members using AI (matches new_ui functionality)."""
    try:
        # This would use the same logic as the new_ui geminiService
        # For now, return a mock response that matches the expected format
        return {
            "assignedPerson": "John",
            "taskTitle": "Handle user request",
            "startTime": (request.current_date + timedelta(hours=1)).isoformat(),
            "endTime": (request.current_date + timedelta(hours=2)).isoformat(),
            "reasoning": "John has the most availability during the requested time slot."
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to assign task: {str(e)}")

# OAuth endpoints for Google Calendar authentication
@app.get("/api/calendar/auth/status")
async def get_auth_status():
    """Check if the user is authenticated with Google Calendar."""
    token_path = Path(__file__).resolve().parent / 'token.json'
    return {
        "authenticated": token_path.exists(),
        "token_path": str(token_path)
    }

@app.post("/api/calendar/auth/refresh")
async def refresh_auth():
    """Refresh the Google Calendar authentication."""
    try:
        global calendar_api
        calendar_api = None  # Reset the global instance
        await get_calendar_api()  # This will re-initialize with fresh credentials
        return {"status": "success", "message": "Authentication refreshed"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to refresh authentication: {str(e)}")

# Error handling
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler."""
    return JSONResponse(
        status_code=500,
        content={
            "status": "error",
            "message": "An unexpected error occurred",
            "detail": str(exc) if os.getenv("DEBUG") == "true" else "Internal server error"
        }
    )

if __name__ == "__main__":
    import uvicorn
    
    print("🚀 Calypso API Server")
    print("📖 Documentation: http://127.0.0.1:8000/docs")
    
    uvicorn.run(
        "api:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
        log_level="warning"
    )