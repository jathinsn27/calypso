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
import google.generativeai as genai
import json

# Import email router
from routers.email import router as email_router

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

# Include email router
app.include_router(email_router, prefix="/api")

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
async def assign_task(request: TaskAssignmentRequest, generator: ChecklistGenerator = Depends(get_checklist_generator)):
    """Assign tasks to family members using AI."""
    try:
        # Create a detailed prompt for Gemini to analyze family schedules and assign tasks
        calendar_info = ""
        for calendar in request.family_calendars:
            calendar_info += f"\n{calendar['owner']} has {len(calendar['events'])} events:\n"
            for event in calendar['events']:
                calendar_info += f"  - {event['title']} ({event['start']} to {event['end']})\n"
        
        prompt = f"""You are a family AI assistant. Analyze the following request and family calendars to assign the most appropriate family member to handle the task.

User Request: "{request.prompt}"
Current Date/Time: {request.current_date.isoformat()}

Family Calendars:{calendar_info}

Based on availability and context, determine:
1. Which family member should handle this task
2. A clear task title (be specific about what needs to be done)
3. Appropriate start and end times
4. Brief reasoning for your choice

Return ONLY a JSON object with this exact format:
{{
    "assignedPerson": "Name",
    "taskTitle": "Specific task description",
    "startTime": "YYYY-MM-DDTHH:MM:SS",
    "endTime": "YYYY-MM-DDTHH:MM:SS", 
    "reasoning": "Brief explanation of why this person and timing"
}}

Family members available: Sarah, John, Max, Emma"""

        # Use Gemini to generate the response
        response = await generator.model.generate_content_async(
            prompt,
            generation_config=genai.types.GenerationConfig(
                temperature=0.7,
                candidate_count=1,
                max_output_tokens=800,
                top_p=0.8,
                top_k=40,
            )
        )
        
        # Parse the JSON response
        try:
            response_text = response.text.strip()
            # Remove any markdown code block markers if present
            response_text = response_text.replace('```json', '').replace('```', '').strip()
            result = json.loads(response_text)
            
            # Validate the response has required fields
            required_fields = ['assignedPerson', 'taskTitle', 'startTime', 'endTime', 'reasoning']
            if not all(field in result for field in required_fields):
                raise ValueError("Missing required fields in AI response")
            
            # Always send email confirmation when event is scheduled
            try:
                from services.email_service import FamilyEmailService, FamilyMember
                
                email_service = FamilyEmailService()
                
                # Map assigned person to family member
                person_mapping = {
                    'Sarah': FamilyMember.MOM,
                    'Sarah (Mom)': FamilyMember.MOM,
                    'Mom': FamilyMember.MOM,
                    'Mike': FamilyMember.DAD,
                    'Mike (Dad)': FamilyMember.DAD,
                    'Dad': FamilyMember.DAD,
                    'Emma': FamilyMember.EMMA,
                    'Alex': FamilyMember.ALEX,
                }
                
                assigned_member = person_mapping.get(result['assignedPerson'])
                if assigned_member:
                    event_time = datetime.fromisoformat(result['startTime'])
                    end_time = datetime.fromisoformat(result['endTime'])
                    
                    # Create detailed event information for email
                    event_details = {
                        'reasoning': result['reasoning'],
                        'start_time': event_time.strftime('%A, %B %d, %Y at %I:%M %p'),
                        'end_time': end_time.strftime('%I:%M %p'),
                        'duration': f"{int((end_time - event_time).total_seconds() / 60)} minutes",
                        'scheduled_by': 'Calypso AI Assistant'
                    }
                    
                    # Send comprehensive email notification to all family members
                    notification_results = email_service.notify_all_about_event(
                        event_title=result['taskTitle'],
                        event_time=event_time,
                        assigned_member=assigned_member,
                        event_details=event_details
                    )
                    
                    # Log results
                    successful_notifications = sum(1 for success in notification_results.values() if success)
                    total_members = len(notification_results)
                    
                    print(f"📧 Email confirmations sent: {successful_notifications}/{total_members} family members notified")
                    print(f"🎯 Event scheduled: {result['taskTitle']} → {result['assignedPerson']}")
                    
                    # Add email confirmation status to the response
                    result['email_notifications_sent'] = successful_notifications
                    result['email_status'] = 'sent' if successful_notifications > 0 else 'failed'
                    
            except Exception as email_error:
                print(f"⚠️ Email confirmation failed (event still scheduled): {email_error}")
                result['email_notifications_sent'] = 0
                result['email_status'] = 'error'
            
            return result
            
        except (json.JSONDecodeError, ValueError) as parse_error:
            # Fallback to mock response if AI parsing fails
            print(f"AI response parsing error: {parse_error}")
            return {
                "assignedPerson": "Sarah",
                "taskTitle": "Handle user request",
                "startTime": (request.current_date + timedelta(hours=1)).isoformat(),
                "endTime": (request.current_date + timedelta(hours=2)).isoformat(),
                "reasoning": "AI parsing failed, assigned to Sarah as fallback."
            }
            
    except Exception as e:
        print(f"Task assignment error: {str(e)}")
        # Fallback response
        return {
            "assignedPerson": "John", 
            "taskTitle": "Handle user request",
            "startTime": (request.current_date + timedelta(hours=1)).isoformat(),
            "endTime": (request.current_date + timedelta(hours=2)).isoformat(),
            "reasoning": "System error occurred, assigned to John as backup."
        }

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