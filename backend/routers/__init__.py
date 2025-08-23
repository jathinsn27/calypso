"""
API Routers Package

Modular router organization for the integrated Calypso + FamilyFlow API.
"""

from .health import router as health_router
from .family import router as family_router
from .coordination import router as coordination_router
from .calendar import router as calendar_router
from .ai import router as ai_router
from .auth import router as auth_router
from .scenarios import router as scenarios_router

__all__ = [
    'health_router',
    'family_router', 
    'coordination_router',
    'calendar_router',
    'ai_router',
    'auth_router',
    'scenarios_router'
]