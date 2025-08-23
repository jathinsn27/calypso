#!/usr/bin/env python3
"""
Integrated Calypso + FamilyFlow API Server

Unified FastAPI server combining calendar functionality with agent-based family coordination.
"""

import asyncio
import logging
import sys
import os
from contextlib import asynccontextmanager
from pathlib import Path

# Add current directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

# Import configuration and services
from config_integrated import config
from services.coordination_engine import CoordinationEngine
from services.scenario_engine import ScenarioEngine
from services.ai_service import AIService

# Import existing services
try:
    from checklist import ChecklistGenerator
    from google_calendar import GoogleCalendarAPI
except ImportError as e:
    logging.warning(f"Could not import existing services: {e}")
    ChecklistGenerator = None
    GoogleCalendarAPI = None

# Import routers
from routers import (
    health_router,
    family_router,
    coordination_router,
    calendar_router,
    ai_router,
    auth_router,
    scenarios_router
)

# Configure logging
logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Global service instances
coordination_engine = None
scenario_engine = None
ai_service = None
checklist_generator = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan management."""
    # Startup
    logger.info("🚀 Starting Calypso + FamilyFlow Integrated System")
    
    # Print configuration status
    config.print_config_status()
    
    # Initialize services
    global coordination_engine, scenario_engine, ai_service, checklist_generator
    
    try:
        # Initialize coordination engine
        coordination_engine = CoordinationEngine()
        logger.info("✅ Coordination Engine initialized")
        
        # Initialize scenario engine
        scenario_engine = ScenarioEngine(coordination_engine)
        logger.info("✅ Scenario Engine initialized")
        
        # Initialize AI service
        if config.GEMINI_API_KEY:
            ai_service = AIService()
            logger.info("✅ AI Service initialized with Gemini")
        else:
            logger.warning("⚠️  AI Service disabled - no Gemini API key")
        
        # Initialize checklist generator (from existing system)
        if ChecklistGenerator and config.GEMINI_API_KEY:
            checklist_generator = ChecklistGenerator()
            logger.info("✅ Checklist Generator initialized")
        
        # Store services in app state for dependency injection
        app.state.coordination_engine = coordination_engine
        app.state.scenario_engine = scenario_engine
        app.state.ai_service = ai_service
        app.state.checklist_generator = checklist_generator
        
        logger.info("🎉 All services initialized successfully!")
        
    except Exception as e:
        logger.error(f"❌ Service initialization failed: {str(e)}")
        raise
    
    yield
    
    # Shutdown
    logger.info("🛑 Shutting down Calypso + FamilyFlow System")


# Create FastAPI app with lifespan management
app = FastAPI(
    title="Calypso + FamilyFlow Integrated API",
    description="AI-powered family calendar and coordination system",
    version="1.0.0-integrated",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.get_cors_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Root redirect
@app.get("/")
async def root():
    """Redirect to API documentation."""
    return RedirectResponse(url="/docs")

# Include all routers
app.include_router(health_router)
app.include_router(auth_router)
app.include_router(family_router)
app.include_router(coordination_router)
app.include_router(calendar_router)
app.include_router(ai_router)
app.include_router(scenarios_router)

# Legacy endpoints for backwards compatibility
@app.get("/api/health")
async def legacy_health():
    """Legacy health endpoint for backwards compatibility."""
    return {
        "status": "healthy",
        "message": "Calypso + FamilyFlow Integrated System",
        "timestamp": "2024-12-23T12:00:00Z",
        "version": "1.0.0-integrated"
    }

@app.post("/api/checklist/generate")
async def legacy_checklist_generate(request: dict):
    """Legacy checklist generation endpoint."""
    if not app.state.checklist_generator:
        raise HTTPException(status_code=503, detail="Checklist service not available")
    
    try:
        result = await app.state.checklist_generator.generate_meeting_checklist(
            title=request.get("title", "Meeting"),
            description=request.get("description", ""),
            min_items=request.get("min_items", 3),
            max_items=request.get("max_items", 7)
        )
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Checklist generation failed: {str(e)}")

@app.post("/api/ai/task-assignment")
async def legacy_task_assignment(request: dict):
    """Legacy task assignment endpoint with enhanced AI."""
    if not app.state.ai_service:
        raise HTTPException(status_code=503, detail="AI service not available")
    
    try:
        # Create a mock family for legacy support
        from models.family import Family, Parent, Child
        from datetime import datetime
        
        # Extract family data from request (if available)
        family_calendars = request.get("family_calendars", [])
        current_date = datetime.fromisoformat(request.get("current_date", datetime.now().isoformat()))
        prompt = request.get("prompt", "")
        
        # Create mock family (in real implementation, this would be loaded from database)
        parents = [
            Parent(name="Sarah", work_schedule="9-5_weekdays", pickup_preference="after_work", work_location="Downtown Office"),
            Parent(name="John", work_schedule="flexible", pickup_preference="anytime", work_location="Home Office")
        ]
        
        children = [
            Child(name="Max", age=8),
            Child(name="Emma", age=10)
        ]
        
        mock_family = Family(
            family_name="Demo Family",
            parents=parents,
            children=children
        )
        
        # Use enhanced AI service
        result = await app.state.ai_service.assign_task_with_agents(
            family=mock_family,
            prompt=prompt,
            current_date=current_date,
            family_calendars=family_calendars,
            context=request.get("context", {})
        )
        
        return result
        
    except Exception as e:
        logger.error(f"Enhanced task assignment failed: {str(e)}")
        # Fallback to simple response
        return {
            "assignedPerson": "Sarah",
            "taskTitle": "Handle the requested task",
            "startTime": (current_date).isoformat(),
            "endTime": (current_date).isoformat(),
            "reasoning": f"System error: {str(e)}",
            "confidence_score": 0.5
        }

# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler with integrated system context."""
    logger.error(f"Global exception: {str(exc)}", exc_info=True)
    
    return JSONResponse(
        status_code=500,
        content={
            "status": "error",
            "message": "An unexpected error occurred in the integrated system",
            "detail": str(exc) if config.DEBUG else "Internal server error",
            "system": "calypso-familyflow-integrated",
            "timestamp": "2024-12-23T12:00:00Z"
        }
    )

# Startup message
@app.on_event("startup")
async def startup_message():
    """Display startup message."""
    print("\n" + "="*70)
    print("🌟 CALYPSO + FAMILYFLOW INTEGRATED SYSTEM")
    print("="*70)
    print("🎨 Frontend: Calypso Beautiful Calendar Interface")
    print("🤖 Backend: FamilyFlow Agent-Based Coordination")
    print("🧠 AI: Enhanced Gemini + Multi-Agent Intelligence")
    print("📅 Features: Calendar + Coordination + Scenarios")
    print("="*70)
    print(f"🌐 Server: http://{config.API_HOST}:{config.API_PORT}")
    print(f"📖 Docs: http://{config.API_HOST}:{config.API_PORT}/docs")
    print(f"🎯 Frontend: {config.FRONTEND_URL}")
    print("="*70 + "\n")

if __name__ == "__main__":
    import uvicorn
    
    print("🚀 Starting Calypso + FamilyFlow Integrated API Server")
    print(f"📖 Documentation available at: http://{config.API_HOST}:{config.API_PORT}/docs")
    
    uvicorn.run(
        "api_integrated:app",
        host=config.API_HOST,
        port=config.API_PORT,
        reload=config.DEBUG,
        log_level="info" if config.DEBUG else "warning",
        access_log=config.DEBUG
    )