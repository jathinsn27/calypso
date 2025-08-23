"""
Authentication & Security Router

Endpoints for user authentication, session management, and Google OAuth integration.
"""

from fastapi import APIRouter, HTTPException, Depends, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional, Dict, Any, List
from pydantic import BaseModel
from datetime import datetime, timedelta
import jwt
from config_integrated import config

router = APIRouter(prefix="/api/auth", tags=["authentication"])
security = HTTPBearer(auto_error=False)

# ===== Request/Response Models =====

class LoginRequest(BaseModel):
    email: str
    password: str
    family_id: Optional[str] = None

class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user_info: Dict[str, Any]
    family_info: Optional[Dict[str, Any]] = None

class RefreshTokenRequest(BaseModel):
    refresh_token: str

class UserInfo(BaseModel):
    user_id: str
    email: str
    name: str
    family_id: Optional[str]
    family_role: str  # "parent", "child", "admin"
    permissions: List[str]
    last_login: datetime

# ===== Helper Functions =====

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """Create a JWT access token."""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(hours=config.SESSION_TIMEOUT_HOURS)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, config.JWT_SECRET, algorithm="HS256")
    return encoded_jwt

def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Verify JWT token and return user info."""
    if not credentials:
        return None
    
    try:
        payload = jwt.decode(credentials.credentials, config.JWT_SECRET, algorithms=["HS256"])
        user_id = payload.get("sub")
        if user_id is None:
            return None
        return payload
    except jwt.PyJWTError:
        return None

async def get_current_user(token_data = Depends(verify_token)):
    """Get current authenticated user."""
    if not token_data:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return token_data

# ===== Authentication Endpoints =====

@router.post("/login", response_model=LoginResponse)
async def login(request: LoginRequest):
    """
    User login with email and password.
    Returns JWT token for session management.
    """
    try:
        # TODO: Validate credentials against database
        # TODO: Implement proper password hashing verification
        
        # Mock user authentication
        if request.email == "demo@calypso.com" and request.password == "demo123":
            # Create user data
            user_data = {
                "user_id": "user_123",
                "email": request.email,
                "name": "Demo User",
                "family_id": request.family_id,
                "family_role": "parent",
                "permissions": ["read", "write", "coordinate"]
            }
            
            # Create JWT token
            access_token = create_access_token(
                data={
                    "sub": user_data["user_id"],
                    "email": user_data["email"],
                    "family_id": user_data["family_id"],
                    "role": user_data["family_role"]
                }
            )
            
            return LoginResponse(
                access_token=access_token,
                expires_in=config.SESSION_TIMEOUT_HOURS * 3600,
                user_info=user_data,
                family_info={
                    "family_id": request.family_id,
                    "family_name": "Demo Family",
                    "member_count": 4
                } if request.family_id else None
            )
        
        else:
            raise HTTPException(status_code=401, detail="Invalid credentials")
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Login failed: {str(e)}")

@router.post("/logout")
async def logout(current_user = Depends(get_current_user)):
    """User logout - invalidate token."""
    try:
        # TODO: Add token to blacklist in database
        # For JWT, we rely on expiration, but could maintain blacklist
        
        return {
            "status": "success",
            "message": "Logged out successfully"
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Logout failed: {str(e)}")

@router.post("/refresh", response_model=LoginResponse)
async def refresh_token(request: RefreshTokenRequest):
    """Refresh JWT access token."""
    try:
        # TODO: Validate refresh token
        # TODO: Generate new access token
        
        # For now, return the same token structure
        return LoginResponse(
            access_token="new_refreshed_token",
            expires_in=config.SESSION_TIMEOUT_HOURS * 3600,
            user_info={
                "user_id": "user_123",
                "email": "demo@calypso.com", 
                "name": "Demo User",
                "family_id": "family_123",
                "family_role": "parent",
                "permissions": ["read", "write", "coordinate"]
            }
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Token refresh failed: {str(e)}")

@router.get("/user", response_model=UserInfo)
async def get_user_info(current_user = Depends(get_current_user)):
    """Get current user information."""
    try:
        user_info = UserInfo(
            user_id=current_user["sub"],
            email=current_user["email"],
            name="Demo User",  # TODO: Fetch from database
            family_id=current_user.get("family_id"),
            family_role=current_user.get("role", "parent"),
            permissions=["read", "write", "coordinate"],  # TODO: Fetch from database
            last_login=datetime.now()
        )
        
        return user_info
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get user info: {str(e)}")

# ===== Google OAuth Integration =====

@router.get("/google/login")
async def google_oauth_login():
    """Initiate Google OAuth login flow."""
    try:
        # TODO: Generate Google OAuth URL
        oauth_url = "https://accounts.google.com/oauth/authorize?client_id=..."
        
        return {
            "oauth_url": oauth_url,
            "state": "random_state_string",  # TODO: Generate secure state
            "redirect_uri": f"{config.API_BASE_URL}/api/auth/google/callback"
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Google OAuth initiation failed: {str(e)}")

@router.get("/google/callback")
async def google_oauth_callback(code: str, state: str):
    """Handle Google OAuth callback."""
    try:
        # TODO: Exchange code for tokens
        # TODO: Get user info from Google
        # TODO: Create or update user in database
        # TODO: Generate JWT token
        
        return {
            "access_token": "jwt_token_here",
            "user_info": {},
            "redirect_url": config.FRONTEND_URL
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Google OAuth callback failed: {str(e)}")

@router.post("/google/link")
async def link_google_account(current_user = Depends(get_current_user)):
    """Link Google account to existing user."""
    try:
        # TODO: Link Google account for calendar access
        
        return {
            "status": "success",
            "message": "Google account linked successfully",
            "calendar_access": True
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Google account linking failed: {str(e)}")

# ===== Family Authorization =====

@router.get("/family/permissions/{family_id}")
async def get_family_permissions(family_id: str, current_user = Depends(get_current_user)):
    """Get user permissions for a specific family."""
    try:
        # TODO: Check user's permissions for the family
        # TODO: Implement role-based access control
        
        if current_user.get("family_id") != family_id:
            raise HTTPException(status_code=403, detail="Access denied to this family")
        
        return {
            "family_id": family_id,
            "user_role": current_user.get("role"),
            "permissions": {
                "read_family_data": True,
                "write_family_data": True,
                "coordinate_activities": True,
                "manage_children": current_user.get("role") == "parent",
                "run_scenarios": current_user.get("role") == "parent",
                "view_analytics": True
            }
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get family permissions: {str(e)}")

@router.post("/family/join")
async def join_family(
    family_id: str,
    invite_code: str,
    current_user = Depends(get_current_user)
):
    """Join a family using an invite code."""
    try:
        # TODO: Validate invite code
        # TODO: Add user to family
        # TODO: Update user's family association
        
        return {
            "status": "success",
            "message": "Successfully joined family",
            "family_id": family_id,
            "role": "parent"  # or determined by invite
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to join family: {str(e)}")

@router.post("/family/leave")
async def leave_family(current_user = Depends(get_current_user)):
    """Leave current family."""
    try:
        # TODO: Remove user from family
        # TODO: Handle data cleanup
        
        return {
            "status": "success",
            "message": "Successfully left family"
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to leave family: {str(e)}")

# ===== Security & Session Management =====

@router.get("/sessions")
async def get_active_sessions(current_user = Depends(get_current_user)):
    """Get list of active user sessions."""
    try:
        # TODO: Fetch active sessions from database
        
        return {
            "user_id": current_user["sub"],
            "sessions": [
                {
                    "session_id": "session_123",
                    "device": "Chrome on macOS",
                    "ip_address": "192.168.1.100",
                    "created_at": datetime.now(),
                    "last_active": datetime.now(),
                    "is_current": True
                }
            ]
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get sessions: {str(e)}")

@router.delete("/sessions/{session_id}")
async def revoke_session(session_id: str, current_user = Depends(get_current_user)):
    """Revoke a specific session."""
    try:
        # TODO: Revoke session in database
        
        return {
            "status": "success",
            "message": f"Session {session_id} revoked successfully"
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to revoke session: {str(e)}")

@router.post("/change-password")
async def change_password(
    current_password: str,
    new_password: str,
    current_user = Depends(get_current_user)
):
    """Change user password."""
    try:
        # TODO: Validate current password
        # TODO: Update password in database
        # TODO: Invalidate other sessions
        
        return {
            "status": "success",
            "message": "Password changed successfully"
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to change password: {str(e)}")

# ===== Security Monitoring =====

@router.get("/security/events")
async def get_security_events(current_user = Depends(get_current_user)):
    """Get security events for the user."""
    try:
        # TODO: Fetch security events from database
        
        return {
            "user_id": current_user["sub"],
            "events": [
                {
                    "event_type": "login",
                    "timestamp": datetime.now(),
                    "ip_address": "192.168.1.100",
                    "device": "Chrome on macOS",
                    "status": "success"
                }
            ]
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get security events: {str(e)}")