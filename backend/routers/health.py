"""
Health and System Status Router

Endpoints for system health checks and configuration status.
"""

from fastapi import APIRouter, HTTPException
from datetime import datetime
from config_integrated import config

router = APIRouter(prefix="/api", tags=["system"])

@router.get("/health")
async def health_check():
    """System health check endpoint."""
    try:
        # Basic system checks
        system_status = {
            "status": "healthy",
            "timestamp": datetime.now().isoformat(),
            "version": "1.0.0-integrated",
            "components": {
                "api_server": "online",
                "configuration": "loaded"
            }
        }
        
        # Check AI services
        if config.GEMINI_API_KEY:
            system_status["components"]["ai_gemini"] = "available"
        else:
            system_status["components"]["ai_gemini"] = "unavailable"
        
        # Check Google services
        google_config_complete = all([
            config.GOOGLE_CLIENT_ID,
            config.GOOGLE_CLIENT_SECRET,
            config.GEMINI_API_KEY
        ])
        system_status["components"]["google_services"] = "available" if google_config_complete else "unavailable"
        
        # Check database services
        if config.CONVEX_URL:
            system_status["components"]["database"] = "available"
        else:
            system_status["components"]["database"] = "unavailable"
        
        return system_status
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Health check failed: {str(e)}")

@router.get("/version")
async def get_version():
    """Get API version information."""
    return {
        "version": "1.0.0-integrated",
        "api_version": "v1",
        "build_date": "2024-12-23",
        "features": {
            "calendar_integration": True,
            "family_coordination": True,
            "ai_task_assignment": True,
            "scenario_testing": True,
            "checklist_generation": True
        }
    }

@router.get("/config/status")
async def get_config_status():
    """Get configuration status and validation results."""
    try:
        validation_results = config.validate_required_config()
        missing_config = config.get_missing_config()
        
        return {
            "status": "valid" if all(validation_results.values()) else "invalid",
            "validation_results": validation_results,
            "missing_config": missing_config,
            "feature_flags": {
                "family_setup": config.ENABLE_FAMILY_SETUP,
                "coordination": config.ENABLE_COORDINATION,
                "scenario_testing": config.ENABLE_SCENARIO_TESTING,
                "ai_task_assignment": config.ENABLE_AI_TASK_ASSIGNMENT,
                "checklist_generation": config.ENABLE_CHECKLIST_GENERATION
            },
            "server_config": {
                "host": config.API_HOST,
                "port": config.API_PORT,
                "debug_mode": config.DEBUG,
                "frontend_url": config.FRONTEND_URL
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Config status check failed: {str(e)}")

@router.get("/cors/origins")
async def get_cors_origins():
    """Get CORS origins (for debugging purposes)."""
    return {
        "origins": config.get_cors_origins(),
        "debug_mode": config.DEBUG
    }