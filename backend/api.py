#!/usr/bin/env python3
"""FastAPI backend for Calypso - AI-powered family calendar and checklist system."""

from fastapi import FastAPI, HTTPException, Depends, Request, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse, JSONResponse
from pydantic import BaseModel, field_validator
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import os
import asyncio
import json
import base64
from pathlib import Path

# Import our existing modules
from checklist import ChecklistGenerator
from google_calendar import GoogleCalendarAPI
from services.audio_service import CalypsoAudioService
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
import google.generativeai as genai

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
audio_service = None

# WebSocket connection manager for audio streaming
class AudioConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        
    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
            
    async def send_audio_data(self, data: bytes):
        """Send audio data to all connected WebSocket clients"""
        disconnected = []
        for connection in self.active_connections:
            try:
                await connection.send_bytes(data)
            except:
                disconnected.append(connection)
        
        # Remove disconnected clients
        for conn in disconnected:
            self.disconnect(conn)

audio_manager = AudioConnectionManager()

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

async def get_audio_service():
    """Get or initialize the Calypso Audio Service."""
    global audio_service
    if audio_service is None:
        try:
            # Use mock family context (independent of Google Calendar API)
            family_context = {
                "current_events": [
                    {"title": "Sample Event", "owner": "Sarah", "start": "2025-08-23T15:00:00", "end": "2025-08-23T16:00:00"}
                ],
                "family_availability": {
                    "Sarah": "Available most of the day",
                    "John": "Available after 2 PM",
                    "Max": "Has school until 3 PM",
                    "Emma": "Free after school"
                },
                "last_updated": datetime.now().isoformat(),
                "family_members": ["Sarah", "John", "Max", "Emma"]
            }
            
            audio_service = CalypsoAudioService(family_context=family_context)
            print("✅ Calypso Audio Service initialized (without Google Calendar)")
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to initialize Audio Service: {str(e)}")
    return audio_service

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

# Optimized dual-step approach: fast text processing + efficient TTS
async def process_voice_transcript_with_audio(transcript: str, family_context: dict) -> dict:
    """Process voice transcript with text first, then generate audio efficiently"""
    try:
        # Step 1: Fast text processing with standard Gemini
        import google.generativeai as genai
        
        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            return {"text": "Audio service not configured", "audio": None, "error": "No API key"}
            
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-2.5-flash')
        
        # Create context-aware prompt
        prompt = f"""You are Calypso, a proactive family AI assistant. 

User said: "{transcript}"

Family Context:
- Members: Sarah, John, Max, Emma  
- Current time: {datetime.now().strftime("%A, %B %d at %I:%M %p")}
- Sample schedule: {json.dumps(family_context.get('family_availability', {}), indent=2)}

ONLY respond if the user mentioned:
- Scheduling, appointments, calendar events
- Family coordination, picking up someone
- School events, activities, meetings
- Time-related family tasks

If NOT family scheduling related, respond with: "SILENCE"

If IS family scheduling related, provide a helpful 1-2 sentence response with suggestions."""

        # Generate text response
        response = model.generate_content(prompt)
        text_response = response.text.strip()
        
        # Step 2: Generate audio only if it's a valid response
        audio_data = None
        if text_response != "SILENCE":
            print(f"🔊 Generating TTS for: {text_response[:50]}...")
            tts_result = await generate_voice_response_optimized(text_response)
            audio_data = tts_result.get("audio")
        
        return {
            "text": text_response,
            "audio": audio_data,
            "error": None
        }
        
    except Exception as e:
        print(f"❌ Error in optimized voice processing: {e}")
        return {"text": f"Error: {str(e)}", "audio": None, "error": str(e)}

# Optimized TTS function with better error handling
async def generate_voice_response_optimized(text: str) -> dict:
    """Generate voice response using Gemini Live API with optimized settings"""
    try:
        from google import genai
        from google.genai import types
        import warnings
        import sys
        from io import StringIO
        
        # Suppress warnings
        warnings.filterwarnings("ignore", message=".*non-data parts.*")
        
        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            return {"audio": None, "error": "No API key"}
            
        # Initialize client
        client = genai.Client(
            http_options={"api_version": "v1alpha"},
            api_key=api_key
        )
        
        # Configure for AUDIO-only to avoid websocket issues
        config = types.LiveConnectConfig(
            response_modalities=["AUDIO"],  # Audio only
            speech_config=types.SpeechConfig(
                voice_config=types.VoiceConfig(
                    prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name="Zephyr")
                )
            )
        )
        
        MODEL = "models/gemini-2.5-flash-exp-native-audio-thinking-dialog"
        
        try:
            # Suppress stderr during connection
            old_stderr = sys.stderr
            sys.stderr = StringIO()
            
            async with client.aio.live.connect(model=MODEL, config=config) as session:
                # Send text for TTS
                await session.send(input=text, end_of_turn=True)
                
                # Collect audio chunks
                audio_chunks = []
                turn = session.receive()
                async for response in turn:
                    if hasattr(response, 'data') and response.data:
                        audio_chunks.append(response.data)
                
                if audio_chunks:
                    full_audio = b''.join(audio_chunks)
                    return {"audio": full_audio, "error": None}
                else:
                    return {"audio": None, "error": "No audio generated"}
            
        except Exception as tts_error:
            print(f"❌ TTS error: {tts_error}")
            return {"audio": None, "error": str(tts_error)}
        finally:
            sys.stderr = old_stderr
        
    except Exception as e:
        print(f"❌ TTS setup error: {e}")
        return {"audio": None, "error": str(e)}

# Generate audio response using Gemini text-to-speech
async def generate_voice_response(text: str) -> dict:
    """Generate voice response using Gemini text-to-speech"""
    try:
        # Import here to avoid dependency issues
        from google import genai
        from google.genai import types
        import warnings
        
        # Suppress Gemini client warnings about non-data parts
        warnings.filterwarnings("ignore", message=".*non-data parts.*")
        
        # Also redirect stderr temporarily to suppress client-level warnings
        import sys
        from io import StringIO
        old_stderr = sys.stderr
        
        # Configure Gemini for text-to-speech
        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            print("⚠️  GEMINI_API_KEY not available for TTS")
            return {"error": "No API key", "audio": None}
            
        # Initialize Gemini client for Live API with TTS
        client = genai.Client(
            http_options={"api_version": "v1alpha"},
            api_key=api_key
        )
        
        # Configure for audio-only response
        config = types.LiveConnectConfig(
            response_modalities=["AUDIO"],
            speech_config=types.SpeechConfig(
                voice_config=types.VoiceConfig(
                    prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name="Zephyr")
                )
            )
        )
        
        # Use Gemini Live API for text-to-speech
        MODEL = "models/gemini-2.5-flash-exp-native-audio-thinking-dialog"
        
        try:
            # Temporarily redirect stderr to suppress warnings
            sys.stderr = StringIO()
            
            # Connect to Gemini Live API for TTS
            async with client.aio.live.connect(model=MODEL, config=config) as session:
                # Send text to be spoken
                await session.send(input=text, end_of_turn=True)
                
                # Collect audio response - properly handle all response parts
                audio_chunks = []
                turn = session.receive()
                async for response in turn:
                    # Handle all response types without warnings
                    if hasattr(response, 'data') and response.data:
                        audio_chunks.append(response.data)
                    # Silently ignore thought and text parts for TTS-only mode
                    elif hasattr(response, 'text') or hasattr(response, 'thought'):
                        continue  # Expected for audio-only responses
                
                if audio_chunks:
                    # Combine audio chunks
                    full_audio = b''.join(audio_chunks)
                    return {"audio": full_audio, "error": None}
                else:
                    return {"audio": None, "error": "No audio generated"}
            
        except Exception as live_error:
            print(f"❌ Gemini Live API TTS error: {live_error}")
            return {"audio": None, "error": str(live_error)}
        finally:
            # Restore stderr
            sys.stderr = old_stderr
        
    except Exception as e:
        print(f"❌ Error generating Gemini voice response: {e}")
        return {"audio": None, "error": str(e)}

# Simple transcript processing instead of complex Gemini Live API
async def process_voice_transcript(transcript: str, family_context: dict) -> str:
    """Process voice transcript and generate family calendar response"""
    try:
        # Import here to avoid dependency issues
        import google.generativeai as genai
        
        # Configure Gemini for text processing
        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            return "Audio service not configured - missing GEMINI_API_KEY"
            
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-2.5-flash')
        
        # Create context-aware prompt
        prompt = f"""You are Calypso, a proactive family AI assistant. 

User said: "{transcript}"

Family Context:
- Members: Sarah, John, Max, Emma  
- Current time: {datetime.now().strftime("%A, %B %d at %I:%M %p")}
- Sample schedule: {json.dumps(family_context.get('family_availability', {}), indent=2)}

ONLY respond if the user mentioned:
- Scheduling, appointments, calendar events
- Family coordination, picking up someone
- School events, activities, meetings
- Time-related family tasks

If NOT family scheduling related, respond with: "SILENCE"

If IS family scheduling related, provide a helpful 1-2 sentence response with suggestions."""

        response = model.generate_content(prompt)
        return response.text.strip()
        
    except Exception as e:
        print(f"❌ Error processing transcript: {e}")
        return "Sorry, I couldn't process that request."

# Simplified Audio WebSocket for voice transcript processing
@app.websocket("/ws/audio")
async def websocket_audio_endpoint(websocket: WebSocket):
    """WebSocket endpoint for voice transcript processing"""
    await audio_manager.connect(websocket)
    print("🔌 Audio WebSocket connected")
    
    try:
        service = await get_audio_service()
        
        while True:
            try:
                message = await websocket.receive()
                
                if message["type"] == "websocket.receive":
                    if "text" in message:
                        try:
                            data = json.loads(message["text"])
                            
                            if data.get("action") == "process_transcript":
                                # Process voice transcript
                                transcript = data.get("transcript", "").strip()
                                if transcript:
                                    print(f"🎤 Processing transcript: {transcript}")
                                    
                                    # Get family context
                                    family_context = service.family_context if service else {}
                                    
                                    # Process with Gemini
                                    result = await process_voice_transcript_with_audio(transcript, family_context)
                                    if result["error"]:
                                        print(f"❌ Processing error: {result['error']}")
                                        continue
                                    response = result["text"]
                                    print(f"🤖 Generated response: {response}")
                                    
                                    # Only send response if it's not SILENCE (irrelevant topics)
                                    if response.strip() != "SILENCE":
                                        # Audio already generated in unified call
                                        print("🔊 Using audio from unified Gemini Live API call")
                                        tts_result = {"audio": result["audio"], "error": None}
                                        
                                        if tts_result["audio"]:
                                            print("✅ Unified Gemini text + audio generated successfully")
                                            # Send both text and audio response
                                            await websocket.send_text(json.dumps({
                                                "type": "voice_response",
                                                "text": response,
                                                "voice_originated": True,
                                                "has_audio": True,
                                                "timestamp": datetime.now().isoformat()
                                            }))
                                            
                                            # Send audio data separately as binary
                                            import base64
                                            await websocket.send_text(json.dumps({
                                                "type": "audio_data",
                                                "audio": base64.b64encode(tts_result["audio"]).decode('utf-8'),
                                                "format": "pcm",
                                                "sample_rate": 24000
                                            }))
                                        else:
                                            print(f"⚠️ Gemini TTS failed: {tts_result['error']}")
                                            # Fallback to text-only response
                                            await websocket.send_text(json.dumps({
                                                "type": "voice_response",
                                                "text": response,
                                                "voice_originated": True,
                                                "has_audio": False,
                                                "tts_error": tts_result["error"],
                                                "timestamp": datetime.now().isoformat()
                                            }))
                                    else:
                                        print("🤫 Staying silent - non-relevant topic detected")
                                    
                            elif data.get("action") == "start_listening":
                                print("🎤 Started voice listening")
                                await websocket.send_text(json.dumps({
                                    "type": "status",
                                    "message": "Voice listening started"
                                }))
                                
                            elif data.get("action") == "stop_listening":  
                                print("🛑 Stopped voice listening")
                                await websocket.send_text(json.dumps({
                                    "type": "status", 
                                    "message": "Voice listening stopped"
                                }))
                                
                        except json.JSONDecodeError as e:
                            print(f"❌ Invalid JSON message: {e}")
                            
            except Exception as e:
                print(f"❌ WebSocket message error: {e}")
                break
                
    except WebSocketDisconnect:
        print("🔌 Audio WebSocket disconnected")
        audio_manager.disconnect(websocket)
    except Exception as e:
        print(f"❌ WebSocket error: {e}")
        audio_manager.disconnect(websocket)

@app.post("/api/audio/start")
async def start_proactive_audio():
    """Start the proactive audio service"""
    try:
        service = await get_audio_service()
        
        # This would start the audio service in the background
        # For now, return success - actual implementation would use background tasks
        return {
            "status": "success",
            "message": "Proactive audio service started",
            "listening": True
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to start audio service: {str(e)}")

@app.post("/api/audio/stop")
async def stop_proactive_audio():
    """Stop the proactive audio service"""
    try:
        global audio_service
        if audio_service:
            await audio_service.stop_service()
            audio_service = None
            
        return {
            "status": "success", 
            "message": "Proactive audio service stopped",
            "listening": False
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to stop audio service: {str(e)}")

@app.get("/api/audio/status")
async def get_audio_status():
    """Get current status of the proactive audio service"""
    global audio_service
    
    is_running = audio_service is not None and getattr(audio_service, 'is_running', False)
    active_connections = len(audio_manager.active_connections)
    
    return {
        "status": "running" if is_running else "stopped",
        "listening": is_running,
        "connected_clients": active_connections,
        "service_initialized": audio_service is not None
    }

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