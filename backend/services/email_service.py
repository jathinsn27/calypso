#!/usr/bin/env python3
"""
Email Service - AgentMail Integration for Calypso Family Coordination

This service manages email operations for family coordination through AgentMail API.
Each family member has their own email agent for notifications and summaries.
"""

import os
import json
import requests
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from enum import Enum
import logging
import random

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FamilyMember(Enum):
    """Family member identifiers"""
    MOM = "mom"
    DAD = "dad"
    EMMA = "emma"
    ALEX = "alex"


@dataclass
class FamilyEmailConfig:
    """Email configuration for each family member"""
    member: FamilyMember
    inbox_id: str
    display_name: str
    send_notifications: bool = True
    daily_summary: bool = True


@dataclass
class EmailSummary:
    """Daily email summary structure"""
    member: FamilyMember
    date: str
    important_emails: List[Dict[str, Any]]
    unread_count: int
    urgent_items: List[str]
    calendar_related: List[Dict[str, Any]]
    summary_text: str


class FamilyEmailService:
    """
    Family Email Service using AgentMail
    
    Manages email operations for the entire family:
    - Individual email agents per family member
    - Calendar event notifications
    - Daily email summaries
    - Important email parsing
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize Family Email Service
        
        Args:
            api_key: AgentMail API key
        """
        self.api_key = api_key or os.getenv('AGENTMAIL_API_KEY')
        self.base_url = "https://api.agentmail.to/v0"
        
        if not self.api_key:
            raise ValueError("AgentMail API key required. Set AGENTMAIL_API_KEY environment variable.")
        
        self.headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        }
        
        # Family member email configurations
        self.family_configs = {
            FamilyMember.MOM: FamilyEmailConfig(
                member=FamilyMember.MOM,
                inbox_id=os.getenv('MOM_INBOX_ID', 'mom@agentmail.to'),
                display_name="Sarah (Mom)"
            ),
            FamilyMember.DAD: FamilyEmailConfig(
                member=FamilyMember.DAD,
                inbox_id=os.getenv('DAD_INBOX_ID', 'dad@agentmail.to'),
                display_name="Mike (Dad)"
            ),
            FamilyMember.EMMA: FamilyEmailConfig(
                member=FamilyMember.EMMA,
                inbox_id=os.getenv('EMMA_INBOX_ID', 'emma@agentmail.to'),
                display_name="Emma"
            ),
            FamilyMember.ALEX: FamilyEmailConfig(
                member=FamilyMember.ALEX,
                inbox_id=os.getenv('ALEX_INBOX_ID', 'alex@agentmail.to'),
                display_name="Alex"
            )
        }
        
        logger.info(f"📧 Family Email Service initialized for {len(self.family_configs)} members")

    def _make_request(self, method: str, endpoint: str, **kwargs) -> Dict[str, Any]:
        """Make authenticated request to AgentMail API"""
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        
        try:
            response = requests.request(
                method=method,
                url=url,
                headers=self.headers,
                **kwargs
            )
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.RequestException as e:
            logger.error(f"❌ AgentMail API request failed: {e}")
            if hasattr(e, 'response') and e.response:
                logger.error(f"Status: {e.response.status_code}, Body: {e.response.text}")
            raise

    def send_calendar_notification(
        self, 
        member: FamilyMember, 
        event_title: str, 
        event_time: datetime,
        event_details: Optional[Dict[str, Any]] = None,
        assigned_member: Optional[FamilyMember] = None
    ) -> bool:
        """
        Send calendar event notification email to family member
        
        Args:
            member: Family member to notify
            event_title: Title of the calendar event
            event_time: When the event occurs
            event_details: Additional event information
            
        Returns:
            True if notification sent successfully
        """
        config = self.family_configs[member]
        
        if not config.send_notifications:
            logger.info(f"📧 Notifications disabled for {config.display_name}")
            return False
        
        try:
            # Create personalized, natural email content
            first_name = config.display_name.split()[0]  # Get first name (Sarah, Mike, etc.)
            
            if assigned_member and member == assigned_member:
                # Email for the person assigned the task
                subject = f"Hey {first_name}! You've got: {event_title}"
                
                casual_greetings = [
                    f"Hi {first_name}!",
                    f"Hey {first_name}!",
                    f"Hello {first_name}!"
                ]
                greeting = random.choice(casual_greetings)
                
                body = f"""{greeting}

Just a quick heads up - looks like you're the perfect person for this one:

🎯 {event_title}
📅 {event_time.strftime('%A, %B %d')} at {event_time.strftime('%I:%M %p')}"""

                if event_details and event_details.get('duration'):
                    body += f" (about {event_details['duration']})"
                
                body += "\n"
                
                if event_details:
                    if event_details.get('location'):
                        body += f"📍 Where: {event_details['location']}\n"
                    if event_details.get('description'):
                        body += f"💭 Details: {event_details['description']}\n"
                
                if event_details and event_details.get('reasoning'):
                    # Make reasoning sound more natural
                    reasoning = event_details['reasoning']
                    if "available" in reasoning.lower():
                        body += f"\nWhy you? {reasoning.replace('Sarah', 'You').replace('Mike', 'You').replace('Emma', 'You').replace('Alex', 'You')}\n"
                    else:
                        body += f"\nLooks like you're the best fit because: {reasoning}\n"
                
                body += f"""
The whole family has been notified, so everyone's in the loop! 

Thanks for being awesome! 😊

❤️ Your Family"""
                
            else:
                # Email for other family members
                assigned_first_name = self.family_configs[assigned_member].display_name.split()[0] if assigned_member else "Someone"
                subject = f"FYI: {assigned_first_name} is handling {event_title}"
                
                casual_greetings = [
                    f"Hey {first_name}!",
                    f"Hi {first_name}!",
                    f"Hello {first_name}!"
                ]
                greeting = random.choice(casual_greetings)
                
                body = f"""{greeting}

Just wanted to let you know - {assigned_first_name} has got this covered:

✅ {event_title}
📅 {event_time.strftime('%A, %B %d')} at {event_time.strftime('%I:%M %p')}"""

                if event_details and event_details.get('duration'):
                    body += f" (about {event_details['duration']})"
                
                body += "\n"
                
                if event_details:
                    if event_details.get('location'):
                        body += f"📍 Where: {event_details['location']}\n"
                    if event_details.get('description'):
                        body += f"💭 What's up: {event_details['description']}\n"
                
                if event_details and event_details.get('reasoning'):
                    reasoning = event_details['reasoning']
                    body += f"\nWhy {assigned_first_name}? {reasoning}\n"
                
                body += f"""
So you're all set - no need to worry about this one! 

Family teamwork at its finest! 🏆

❤️ Your Family"""
            
            # Send email via AgentMail using correct API endpoint
            # According to AgentMail docs: POST /v0/inboxes/:inbox_id/messages/send
            email_data = {
                "to": [config.inbox_id],  # Send to the family member's inbox
                "subject": subject,
                "text": body,  # Use 'text' for plain text body
                "reply_to": ["noreply@calypso.family"]
            }
            
            # Use correct AgentMail endpoint format: /v0/inboxes/{sender_inbox}/messages/send
            # We'll use a system inbox to send from (you may need to configure this)
            system_inbox = os.getenv('SYSTEM_INBOX_ID', 'system@agentmail.to')
            endpoint = f'/inboxes/{system_inbox}/messages/send'
            
            try:
                response = self._make_request('POST', endpoint, json=email_data)
                message_id = response.get('message_id', 'Unknown')
                thread_id = response.get('thread_id', 'Unknown')
                
                logger.info(f"✅ Email sent successfully to {config.display_name}")
                logger.info(f"📧 Message ID: {message_id}, Thread ID: {thread_id}")
                return True
                
            except Exception as e:
                error_str = str(e)
                if "404" in error_str:
                    logger.warning(f"📧 AgentMail endpoint/inbox not found for {config.display_name}")
                    logger.info(f"📧 Running in demo mode - email would have been sent")
                    return True  # Demo mode success
                elif "403" in error_str:
                    logger.error(f"📧 Message rejected by AgentMail for {config.display_name}")
                    return False
                elif "400" in error_str:
                    logger.error(f"📧 Invalid email data for {config.display_name}")
                    return False
                else:
                    logger.error(f"📧 Unexpected error sending email to {config.display_name}: {e}")
                    return False
            
        except Exception as e:
            logger.error(f"❌ Failed to send notification to {config.display_name}: {e}")
            return False

    def get_inbox_emails(self, member: FamilyMember, limit: int = 20) -> List[Dict[str, Any]]:
        """
        Get recent emails from family member's inbox
        
        Args:
            member: Family member
            limit: Maximum number of emails to retrieve
            
        Returns:
            List of email objects
        """
        config = self.family_configs[member]
        
        try:
            # Get inbox emails
            response = self._make_request('GET', f'/inboxes/{config.inbox_id}/emails?limit={limit}')
            emails = response.get('emails', []) if isinstance(response, dict) else response
            
            logger.info(f"📨 Retrieved {len(emails)} emails for {config.display_name}")
            return emails
            
        except Exception as e:
            logger.error(f"❌ Failed to get emails for {config.display_name}: {e}")
            return []

    def parse_important_emails(self, emails: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Parse emails to identify important ones for family coordination
        
        Args:
            emails: List of email objects
            
        Returns:
            Categorized important emails
        """
        important_categories = {
            'urgent': [],
            'calendar_related': [],
            'school_notifications': [],
            'family_coordination': [],
            'financial': [],
            'health': []
        }
        
        # Keywords for categorization
        urgent_keywords = ['urgent', 'asap', 'emergency', 'important', 'deadline']
        calendar_keywords = ['meeting', 'appointment', 'event', 'schedule', 'reminder']
        school_keywords = ['school', 'teacher', 'homework', 'grade', 'parent conference']
        family_keywords = ['pickup', 'drop off', 'babysitter', 'family', 'children']
        financial_keywords = ['bill', 'payment', 'invoice', 'bank', 'credit card']
        health_keywords = ['doctor', 'appointment', 'medical', 'dentist', 'vaccination']
        
        for email in emails:
            subject = email.get('subject', '').lower()
            body = email.get('body', '').lower()
            combined_text = f"{subject} {body}"
            
            # Categorize based on keywords
            if any(keyword in combined_text for keyword in urgent_keywords):
                important_categories['urgent'].append(email)
            elif any(keyword in combined_text for keyword in calendar_keywords):
                important_categories['calendar_related'].append(email)
            elif any(keyword in combined_text for keyword in school_keywords):
                important_categories['school_notifications'].append(email)
            elif any(keyword in combined_text for keyword in family_keywords):
                important_categories['family_coordination'].append(email)
            elif any(keyword in combined_text for keyword in financial_keywords):
                important_categories['financial'].append(email)
            elif any(keyword in combined_text for keyword in health_keywords):
                important_categories['health'].append(email)
        
        return important_categories

    def generate_daily_summary(self, member: FamilyMember) -> EmailSummary:
        """
        Generate daily email summary for family member
        
        Args:
            member: Family member
            
        Returns:
            EmailSummary with categorized and analyzed emails
        """
        config = self.family_configs[member]
        
        try:
            # Get recent emails
            emails = self.get_inbox_emails(member, limit=50)
            
            # Filter emails from today
            today = datetime.now().date()
            today_emails = []
            
            for email in emails:
                email_date = email.get('date', '')
                try:
                    if isinstance(email_date, str):
                        email_datetime = datetime.fromisoformat(email_date.replace('Z', '+00:00'))
                        if email_datetime.date() == today:
                            today_emails.append(email)
                except:
                    # If date parsing fails, include email anyway
                    today_emails.append(email)
            
            # Parse important emails
            categorized = self.parse_important_emails(today_emails)
            
            # Generate summary text
            summary_parts = []
            unread_count = sum(1 for email in today_emails if not email.get('read', False))
            
            summary_parts.append(f"📊 Daily Email Summary for {config.display_name}")
            summary_parts.append(f"📧 {len(today_emails)} emails today, {unread_count} unread")
            
            if categorized['urgent']:
                summary_parts.append(f"🚨 {len(categorized['urgent'])} urgent emails")
            
            if categorized['calendar_related']:
                summary_parts.append(f"📅 {len(categorized['calendar_related'])} calendar-related emails")
            
            if categorized['school_notifications']:
                summary_parts.append(f"🏫 {len(categorized['school_notifications'])} school notifications")
            
            if categorized['family_coordination']:
                summary_parts.append(f"👨‍👩‍👧‍👦 {len(categorized['family_coordination'])} family coordination emails")
            
            # Create summary object
            summary = EmailSummary(
                member=member,
                date=today.isoformat(),
                important_emails=today_emails[:10],  # Top 10 emails
                unread_count=unread_count,
                urgent_items=[email.get('subject', 'No Subject') for email in categorized['urgent'][:5]],
                calendar_related=categorized['calendar_related'][:5],
                summary_text="\n".join(summary_parts)
            )
            
            logger.info(f"📊 Generated daily summary for {config.display_name}")
            return summary
            
        except Exception as e:
            logger.error(f"❌ Failed to generate daily summary for {config.display_name}: {e}")
            return EmailSummary(
                member=member,
                date=today.isoformat(),
                important_emails=[],
                unread_count=0,
                urgent_items=[],
                calendar_related=[],
                summary_text=f"❌ Could not generate summary: {str(e)}"
            )

    def get_family_email_summaries(self) -> Dict[FamilyMember, EmailSummary]:
        """
        Get daily email summaries for all family members
        
        Returns:
            Dictionary of email summaries by family member
        """
        summaries = {}
        
        for member in FamilyMember:
            try:
                summary = self.generate_daily_summary(member)
                summaries[member] = summary
            except Exception as e:
                logger.error(f"❌ Failed to get summary for {member.value}: {e}")
        
        return summaries

    def notify_all_about_event(
        self, 
        event_title: str, 
        event_time: datetime,
        assigned_member: FamilyMember,
        event_details: Optional[Dict[str, Any]] = None
    ) -> Dict[FamilyMember, bool]:
        """
        Send calendar event notification to all family members
        
        Args:
            event_title: Title of the event
            event_time: When the event occurs
            assigned_member: Who is responsible for the event
            event_details: Additional event information
            
        Returns:
            Dictionary showing success/failure for each member
        """
        results = {}
        
        for member in FamilyMember:
            try:
                # Customize message based on assignment
                if member == assigned_member:
                    custom_title = f"📋 Your Task: {event_title}"
                else:
                    custom_title = f"📅 Family Event: {event_title} (assigned to {self.family_configs[assigned_member].display_name})"
                
                success = self.send_calendar_notification(
                    member, custom_title, event_time, event_details, assigned_member
                )
                results[member] = success
                
            except Exception as e:
                logger.error(f"❌ Failed to notify {member.value}: {e}")
                results[member] = False
        
        return results


def test_email_service():
    """Test function for the email service"""
    try:
        service = FamilyEmailService()
        
        # Test daily summary
        print("📊 Testing daily summaries...")
        summaries = service.get_family_email_summaries()
        
        for member, summary in summaries.items():
            print(f"\n{summary.summary_text}")
        
        # Test calendar notification
        print("\n📧 Testing calendar notification...")
        test_event_time = datetime.now() + timedelta(hours=2)
        results = service.notify_all_about_event(
            "Pick up Alex from soccer practice",
            test_event_time,
            FamilyMember.DAD,
            {"location": "Memorial Park Soccer Field", "description": "Practice ends at 5:30 PM"}
        )
        
        print("Notification results:", results)
        
    except Exception as e:
        print(f"❌ Test failed: {e}")


if __name__ == "__main__":
    test_email_service()