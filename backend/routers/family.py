"""
Family Management Router

Endpoints for family setup, configuration, and member management.
"""

from fastapi import APIRouter, HTTPException, Depends
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from datetime import datetime
import uuid

router = APIRouter(prefix="/api/family", tags=["family"])

# ===== Request/Response Models =====

class ActivityRequest(BaseModel):
    name: str
    day: str
    time: str
    location: str
    duration: str = "1 hour"
    cancellation_probability: float = Field(default=0.1, ge=0.0, le=1.0)
    emergency_contact: str = "Coach/Instructor"

class ChildRequest(BaseModel):
    name: str
    age: int = Field(ge=3, le=18)
    activities: List[ActivityRequest] = []
    preferred_pickup_parent: Optional[str] = None
    special_needs: Optional[str] = None
    emergency_contact: str = "911"

class ParentRequest(BaseModel):
    name: str
    work_schedule: str
    pickup_preference: str
    work_location: str

class FamilySetupRequest(BaseModel):
    family_name: str
    parents: List[ParentRequest] = Field(min_items=2, max_items=2)
    children: List[ChildRequest] = Field(min_items=1)
    preferences: Dict[str, Any] = {}

class FamilyResponse(BaseModel):
    family_id: str
    family_name: str
    setup_date: datetime
    parents: List[Dict[str, Any]]
    children: List[Dict[str, Any]]
    preferences: Dict[str, Any]
    status: str

class FamilyStatusResponse(BaseModel):
    family_id: str
    family_name: str
    total_children: int
    total_activities: int
    parent_availability: Dict[str, Dict[str, Any]]
    active_requests: int
    completed_sessions: int

# ===== Family Setup Endpoints =====

@router.post("/setup", response_model=FamilyResponse)
async def setup_family(request: FamilySetupRequest):
    """
    Initial family setup wizard endpoint.
    Creates a new family configuration with parents and children.
    """
    try:
        # Generate unique family ID
        family_id = str(uuid.uuid4())
        
        # Process parents data
        parents_data = []
        for parent in request.parents:
            # Calculate availability score based on pickup preference
            availability_map = {
                "anytime": 8,
                "after_work": 4,
                "limited": 5,
                "emergency_only": 2
            }
            
            parent_data = {
                "name": parent.name,
                "work_schedule": parent.work_schedule,
                "pickup_preference": parent.pickup_preference,
                "work_location": parent.work_location,
                "availability_score": availability_map.get(parent.pickup_preference, 5)
            }
            parents_data.append(parent_data)
        
        # Process children data
        children_data = []
        for child in request.children:
            activities_data = []
            for activity in child.activities:
                activity_data = {
                    "name": activity.name,
                    "day": activity.day,
                    "time": activity.time,
                    "location": activity.location,
                    "duration": activity.duration,
                    "cancellation_probability": activity.cancellation_probability,
                    "emergency_contact": activity.emergency_contact
                }
                activities_data.append(activity_data)
            
            child_data = {
                "name": child.name,
                "age": child.age,
                "activities": activities_data,
                "preferred_pickup_parent": child.preferred_pickup_parent,
                "special_needs": child.special_needs,
                "emergency_contact": child.emergency_contact
            }
            children_data.append(child_data)
        
        # Create family configuration
        family_config = {
            "family_id": family_id,
            "family_name": request.family_name,
            "setup_date": datetime.now(),
            "parents": parents_data,
            "children": children_data,
            "preferences": {
                **{
                    "coordination_time_limit": 3,
                    "prefer_child_preferences": True,
                    "optimize_travel_time": True,
                    "emergency_response_time": 2
                },
                **request.preferences
            }
        }
        
        # TODO: Save to database (Convex or local storage)
        # For now, store in memory or file system
        
        return FamilyResponse(
            **family_config,
            status="active"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Family setup failed: {str(e)}")

@router.get("/{family_id}", response_model=FamilyResponse)
async def get_family(family_id: str):
    """Get family details by ID."""
    try:
        # TODO: Fetch from database
        # For now, return mock data
        raise HTTPException(status_code=501, detail="Not implemented - database integration required")
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get family: {str(e)}")

@router.put("/{family_id}", response_model=FamilyResponse)
async def update_family(family_id: str, request: FamilySetupRequest):
    """Update family configuration."""
    try:
        # TODO: Update in database
        raise HTTPException(status_code=501, detail="Not implemented - database integration required")
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update family: {str(e)}")

@router.delete("/{family_id}")
async def delete_family(family_id: str):
    """Delete family configuration."""
    try:
        # TODO: Delete from database
        return {"status": "success", "message": f"Family {family_id} deleted successfully"}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete family: {str(e)}")

@router.get("/{family_id}/status", response_model=FamilyStatusResponse)
async def get_family_status(family_id: str):
    """Get family status overview."""
    try:
        # TODO: Calculate real status from database
        # For now, return mock data
        return FamilyStatusResponse(
            family_id=family_id,
            family_name="Sample Family",
            total_children=2,
            total_activities=4,
            parent_availability={
                "Parent1": {"availability_score": 8, "status": "available"},
                "Parent2": {"availability_score": 5, "status": "limited"}
            },
            active_requests=1,
            completed_sessions=5
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get family status: {str(e)}")

# ===== Family Members Endpoints =====

@router.get("/{family_id}/members")
async def get_family_members(family_id: str):
    """List all family members."""
    try:
        # TODO: Fetch from database
        return {
            "family_id": family_id,
            "parents": [],
            "children": []
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get family members: {str(e)}")

@router.post("/{family_id}/parents")
async def add_parent(family_id: str, parent: ParentRequest):
    """Add a parent to the family."""
    try:
        # TODO: Add to database
        return {"status": "success", "message": "Parent added successfully"}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to add parent: {str(e)}")

@router.put("/{family_id}/parents/{parent_id}")
async def update_parent(family_id: str, parent_id: str, parent: ParentRequest):
    """Update parent information."""
    try:
        # TODO: Update in database
        return {"status": "success", "message": "Parent updated successfully"}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update parent: {str(e)}")

@router.delete("/{family_id}/parents/{parent_id}")
async def remove_parent(family_id: str, parent_id: str):
    """Remove a parent from the family."""
    try:
        # TODO: Remove from database
        return {"status": "success", "message": "Parent removed successfully"}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to remove parent: {str(e)}")

@router.post("/{family_id}/children")
async def add_child(family_id: str, child: ChildRequest):
    """Add a child to the family."""
    try:
        # TODO: Add to database
        return {"status": "success", "message": "Child added successfully"}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to add child: {str(e)}")

@router.put("/{family_id}/children/{child_id}")
async def update_child(family_id: str, child_id: str, child: ChildRequest):
    """Update child information."""
    try:
        # TODO: Update in database
        return {"status": "success", "message": "Child updated successfully"}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update child: {str(e)}")

@router.delete("/{family_id}/children/{child_id}")
async def remove_child(family_id: str, child_id: str):
    """Remove a child from the family."""
    try:
        # TODO: Remove from database
        return {"status": "success", "message": "Child removed successfully"}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to remove child: {str(e)}")

# ===== Activities Endpoints =====

@router.get("/{family_id}/activities")
async def get_all_activities(family_id: str):
    """List all activities for the family."""
    try:
        # TODO: Fetch from database
        return {"family_id": family_id, "activities": []}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get activities: {str(e)}")

@router.post("/{family_id}/children/{child_id}/activities")
async def add_activity(family_id: str, child_id: str, activity: ActivityRequest):
    """Add an activity to a child."""
    try:
        # TODO: Add to database
        return {"status": "success", "message": "Activity added successfully"}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to add activity: {str(e)}")

@router.put("/{family_id}/activities/{activity_id}")
async def update_activity(family_id: str, activity_id: str, activity: ActivityRequest):
    """Update an activity."""
    try:
        # TODO: Update in database
        return {"status": "success", "message": "Activity updated successfully"}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update activity: {str(e)}")

@router.delete("/{family_id}/activities/{activity_id}")
async def remove_activity(family_id: str, activity_id: str):
    """Remove an activity."""
    try:
        # TODO: Remove from database
        return {"status": "success", "message": "Activity removed successfully"}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to remove activity: {str(e)}")