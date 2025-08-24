"""
Email Router - FastAPI endpoints for family email coordination
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import Dict, List, Optional, Any
from datetime import datetime
from pydantic import BaseModel
import logging

from services.email_service import FamilyEmailService, FamilyMember, EmailSummary

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/email", tags=["email"])

# Global email service instance
email_service = None

def get_email_service():
    """Get or create email service instance"""
    global email_service
    if email_service is None:
        try:
            email_service = FamilyEmailService()
        except Exception as e:
            logger.error(f"Failed to initialize email service: {e}")
            raise HTTPException(status_code=500, detail="Email service not available")
    return email_service


# Pydantic models for API
class CalendarNotificationRequest(BaseModel):
    """Request model for calendar notifications"""
    member: str  # 'mom', 'dad', 'emma', 'alex'
    event_title: str
    event_time: datetime
    event_details: Optional[Dict[str, Any]] = None


class BulkNotificationRequest(BaseModel):
    """Request model for notifying all family members"""
    event_title: str
    event_time: datetime
    assigned_member: str  # 'mom', 'dad', 'emma', 'alex'
    event_details: Optional[Dict[str, Any]] = None


class EmailSummaryResponse(BaseModel):
    """Response model for email summaries"""
    member: str
    date: str
    unread_count: int
    urgent_items: List[str]
    calendar_related: List[Dict[str, Any]]
    summary_text: str


@router.get("/")
async def email_status():
    """Get email service status"""
    try:
        service = get_email_service()
        return {
            "status": "active",
            "message": "Family Email Service is running",
            "family_members": [member.value for member in FamilyMember]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/notify/calendar")
async def send_calendar_notification(
    request: CalendarNotificationRequest,
    background_tasks: BackgroundTasks
):
    """
    Send calendar notification to a specific family member
    """
    try:
        service = get_email_service()
        
        # Convert string to FamilyMember enum
        try:
            member = FamilyMember(request.member.lower())
        except ValueError:
            raise HTTPException(
                status_code=400, 
                detail=f"Invalid family member: {request.member}. Must be one of: mom, dad, emma, alex"
            )
        
        # Send notification in background
        def send_notification():
            try:
                success = service.send_calendar_notification(
                    member=member,
                    event_title=request.event_title,
                    event_time=request.event_time,
                    event_details=request.event_details
                )
                logger.info(f"Calendar notification sent to {member.value}: {success}")
            except Exception as e:
                logger.error(f"Background notification failed: {e}")
        
        background_tasks.add_task(send_notification)
        
        return {
            "status": "queued",
            "message": f"Calendar notification queued for {request.member}",
            "event_title": request.event_title,
            "event_time": request.event_time.isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Calendar notification error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/notify/all")
async def notify_all_family_members(
    request: BulkNotificationRequest,
    background_tasks: BackgroundTasks
):
    """
    Send calendar event notification to all family members
    """
    try:
        service = get_email_service()
        
        # Convert string to FamilyMember enum
        try:
            assigned_member = FamilyMember(request.assigned_member.lower())
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid assigned member: {request.assigned_member}. Must be one of: mom, dad, emma, alex"
            )
        
        # Send notifications in background
        def send_bulk_notifications():
            try:
                results = service.notify_all_about_event(
                    event_title=request.event_title,
                    event_time=request.event_time,
                    assigned_member=assigned_member,
                    event_details=request.event_details
                )
                logger.info(f"Bulk notifications sent: {results}")
            except Exception as e:
                logger.error(f"Background bulk notification failed: {e}")
        
        background_tasks.add_task(send_bulk_notifications)
        
        return {
            "status": "queued",
            "message": "Family notifications queued for all members",
            "event_title": request.event_title,
            "assigned_to": request.assigned_member,
            "event_time": request.event_time.isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Bulk notification error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/summary/{member}")
async def get_member_email_summary(member: str) -> EmailSummaryResponse:
    """
    Get daily email summary for a specific family member
    """
    try:
        service = get_email_service()
        
        # Convert string to FamilyMember enum
        try:
            family_member = FamilyMember(member.lower())
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid family member: {member}. Must be one of: mom, dad, emma, alex"
            )
        
        # Generate summary
        summary = service.generate_daily_summary(family_member)
        
        return EmailSummaryResponse(
            member=summary.member.value,
            date=summary.date,
            unread_count=summary.unread_count,
            urgent_items=summary.urgent_items,
            calendar_related=summary.calendar_related,
            summary_text=summary.summary_text
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Email summary error for {member}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/summary/all")
async def get_all_family_summaries():
    """
    Get daily email summaries for all family members
    """
    try:
        service = get_email_service()
        
        summaries = service.get_family_email_summaries()
        
        response = {}
        for member, summary in summaries.items():
            response[member.value] = {
                "member": summary.member.value,
                "date": summary.date,
                "unread_count": summary.unread_count,
                "urgent_items": summary.urgent_items,
                "calendar_related": summary.calendar_related,
                "summary_text": summary.summary_text
            }
        
        return {
            "status": "success",
            "summaries": response,
            "generated_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"All family summaries error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/emails/{member}")
async def get_member_emails(member: str, limit: int = 20):
    """
    Get recent emails for a specific family member
    """
    try:
        service = get_email_service()
        
        # Convert string to FamilyMember enum
        try:
            family_member = FamilyMember(member.lower())
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid family member: {member}. Must be one of: mom, dad, emma, alex"
            )
        
        emails = service.get_inbox_emails(family_member, limit=limit)
        
        return {
            "status": "success",
            "member": member,
            "email_count": len(emails),
            "emails": emails
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get emails error for {member}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/test/notification")
async def test_email_notification(background_tasks: BackgroundTasks):
    """
    Test endpoint for email notifications
    """
    try:
        service = get_email_service()
        
        # Send test notification to mom
        test_event_time = datetime.now()
        
        def send_test():
            try:
                success = service.send_calendar_notification(
                    member=FamilyMember.MOM,
                    event_title="Test Calendar Event",
                    event_time=test_event_time,
                    event_details={
                        "description": "This is a test notification from Calypso Family System",
                        "location": "Test Location"
                    }
                )
                logger.info(f"Test notification sent: {success}")
            except Exception as e:
                logger.error(f"Test notification failed: {e}")
        
        background_tasks.add_task(send_test)
        
        return {
            "status": "test_queued",
            "message": "Test notification sent to mom@agentmail.to",
            "timestamp": test_event_time.isoformat()
        }
        
    except Exception as e:
        logger.error(f"Test notification error: {e}")
        raise HTTPException(status_code=500, detail=str(e))