"""
Family Calendar Service

Enhanced calendar integration that supports multiple family members,
shared calendars, and family coordination features.
"""

from datetime import datetime, timedelta
from typing import List, Dict, Optional, Any
import asyncio
import logging
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import pytz

from models.family import Family, Parent, Child
from config_integrated import config

logger = logging.getLogger(__name__)


class FamilyCalendarService:
    """Enhanced calendar service with family member support."""
    
    def __init__(self, credentials: Credentials = None):
        """Initialize the Family Calendar Service.
        
        Args:
            credentials: Google OAuth2 credentials (optional for mock mode)
        """
        self.credentials = credentials
        self.service = None
        if credentials:
            self.service = build('calendar', 'v3', credentials=credentials)
        self.timezone = pytz.timezone('UTC')
        
        # Mock family calendars for demo purposes
        self.mock_calendars = {
            'primary': {'name': 'Primary Calendar', 'owner': 'primary'},
            'family-shared': {'name': 'Family Shared', 'owner': 'family'},
            'kids-activities': {'name': 'Kids Activities', 'owner': 'family'}
        }
    
    async def get_family_calendars(self, family: Family) -> Dict[str, Any]:
        """Get all calendars accessible to the family.
        
        Args:
            family: Family object with member information
            
        Returns:
            Dictionary of calendar information organized by family member
        """
        try:
            family_calendars = {
                'shared': [],
                'members': {}
            }
            
            # Add shared family calendars
            family_calendars['shared'] = [
                {
                    'id': 'family-shared',
                    'name': 'Family Shared Calendar',
                    'description': 'Shared events for the entire family',
                    'access_role': 'owner'
                },
                {
                    'id': 'kids-activities',
                    'name': 'Kids Activities',
                    'description': 'All children\'s activities and schedules',
                    'access_role': 'owner'
                }
            ]
            
            # Add individual member calendars
            for parent in family.parents:
                family_calendars['members'][parent.name] = {
                    'calendars': [
                        {
                            'id': f'{parent.name.lower()}-work',
                            'name': f'{parent.name} Work Calendar',
                            'description': f'Work schedule and commitments for {parent.name}',
                            'access_role': 'owner'
                        },
                        {
                            'id': f'{parent.name.lower()}-personal',
                            'name': f'{parent.name} Personal',
                            'description': f'Personal events for {parent.name}',
                            'access_role': 'owner'
                        }
                    ]
                }
            
            for child in family.children:
                family_calendars['members'][child.name] = {
                    'calendars': [
                        {
                            'id': f'{child.name.lower()}-school',
                            'name': f'{child.name} School',
                            'description': f'School schedule for {child.name}',
                            'access_role': 'reader'
                        },
                        {
                            'id': f'{child.name.lower()}-activities',
                            'name': f'{child.name} Activities',
                            'description': f'Extracurricular activities for {child.name}',
                            'access_role': 'reader'
                        }
                    ]
                }
            
            return family_calendars
            
        except Exception as e:
            logger.error(f"Error getting family calendars: {str(e)}")
            return {'shared': [], 'members': {}}
    
    async def get_family_events(self, 
                              family: Family,
                              start_date: datetime,
                              end_date: datetime) -> List[Dict[str, Any]]:
        """Get all events for family members within a date range.
        
        Args:
            family: Family object
            start_date: Start of date range
            end_date: End of date range
            
        Returns:
            List of family events with member attribution
        """
        try:
            # Mock events for demonstration
            mock_events = []
            
            # Generate sample events for each family member
            current_date = start_date
            while current_date <= end_date:
                # Parent work events
                for i, parent in enumerate(family.parents):
                    if current_date.weekday() < 5:  # Weekdays only
                        mock_events.append({
                            'id': f'work-{parent.name}-{current_date.strftime("%Y%m%d")}',
                            'summary': f'{parent.name} - Work',
                            'start': {
                                'dateTime': current_date.replace(hour=9).isoformat(),
                                'timeZone': 'UTC'
                            },
                            'end': {
                                'dateTime': current_date.replace(hour=17).isoformat(),
                                'timeZone': 'UTC'
                            },
                            'calendar_id': f'{parent.name.lower()}-work',
                            'assigned_to': parent.name,
                            'member_type': 'parent',
                            'event_type': 'work'
                        })
                
                # Children school events
                for child in family.children:
                    if current_date.weekday() < 5:  # School days
                        mock_events.append({
                            'id': f'school-{child.name}-{current_date.strftime("%Y%m%d")}',
                            'summary': f'{child.name} - School',
                            'start': {
                                'dateTime': current_date.replace(hour=8).isoformat(),
                                'timeZone': 'UTC'
                            },
                            'end': {
                                'dateTime': current_date.replace(hour=15).isoformat(),
                                'timeZone': 'UTC'
                            },
                            'calendar_id': f'{child.name.lower()}-school',
                            'assigned_to': child.name,
                            'member_type': 'child',
                            'event_type': 'school'
                        })
                
                # Sample activities for children
                if current_date.weekday() in [1, 3]:  # Tuesday and Thursday
                    for child in family.children:
                        activity_name = "Soccer Practice" if child.age >= 8 else "Music Class"
                        mock_events.append({
                            'id': f'activity-{child.name}-{current_date.strftime("%Y%m%d")}',
                            'summary': f'{child.name} - {activity_name}',
                            'start': {
                                'dateTime': current_date.replace(hour=16).isoformat(),
                                'timeZone': 'UTC'
                            },
                            'end': {
                                'dateTime': current_date.replace(hour=17, minute=30).isoformat(),
                                'timeZone': 'UTC'
                            },
                            'calendar_id': 'kids-activities',
                            'assigned_to': child.name,
                            'member_type': 'child',
                            'event_type': 'activity',
                            'pickup_required': True,
                            'location': 'Community Center'
                        })
                
                current_date += timedelta(days=1)
            
            return mock_events
            
        except Exception as e:
            logger.error(f"Error getting family events: {str(e)}")
            return []
    
    async def get_pickup_opportunities(self,
                                     family: Family,
                                     child_name: str,
                                     date: datetime) -> List[Dict[str, Any]]:
        """Get pickup opportunities for a specific child on a given date.
        
        Args:
            family: Family object
            child_name: Name of the child
            date: Target date
            
        Returns:
            List of pickup opportunities with parent availability
        """
        try:
            # Get family events for the day
            events = await self.get_family_events(
                family, 
                date.replace(hour=0, minute=0, second=0),
                date.replace(hour=23, minute=59, second=59)
            )
            
            # Find child's activities requiring pickup
            child_activities = [
                event for event in events 
                if (event.get('assigned_to') == child_name and 
                    event.get('pickup_required', False))
            ]
            
            pickup_opportunities = []
            
            for activity in child_activities:
                activity_end = datetime.fromisoformat(
                    activity['end']['dateTime'].replace('Z', '+00:00')
                )
                
                # Check parent availability for pickup
                for parent in family.parents:
                    parent_events = [
                        event for event in events 
                        if event.get('assigned_to') == parent.name
                    ]
                    
                    # Simple availability check (can be enhanced)
                    available = True
                    for parent_event in parent_events:
                        event_end = datetime.fromisoformat(
                            parent_event['end']['dateTime'].replace('Z', '+00:00')
                        )
                        if abs((activity_end - event_end).total_seconds()) < 3600:  # Within 1 hour
                            if activity_end < event_end:
                                available = False
                                break
                    
                    if available:
                        pickup_opportunities.append({
                            'activity': activity,
                            'parent': parent.name,
                            'pickup_time': activity_end.isoformat(),
                            'availability_score': 0.9,  # Mock score
                            'work_schedule_impact': 'low' if parent.work_schedule == 'flexible' else 'medium',
                            'location_proximity': 'high'  # Mock proximity
                        })
            
            return pickup_opportunities
            
        except Exception as e:
            logger.error(f"Error getting pickup opportunities: {str(e)}")
            return []
    
    async def create_family_event(self,
                                calendar_id: str,
                                event_data: Dict[str, Any],
                                notify_family: bool = True) -> Optional[Dict[str, Any]]:
        """Create a new event in a family calendar.
        
        Args:
            calendar_id: Target calendar ID
            event_data: Event details
            notify_family: Whether to notify family members
            
        Returns:
            Created event data or None if failed
        """
        try:
            # Mock event creation for now
            created_event = {
                'id': f"event-{datetime.now().strftime('%Y%m%d-%H%M%S')}",
                'summary': event_data.get('summary', 'Family Event'),
                'start': event_data.get('start'),
                'end': event_data.get('end'),
                'calendar_id': calendar_id,
                'created': datetime.now().isoformat(),
                'status': 'confirmed'
            }
            
            if notify_family:
                logger.info(f"Family event created: {created_event['summary']}")
                # Here you could implement actual family notifications
            
            return created_event
            
        except Exception as e:
            logger.error(f"Error creating family event: {str(e)}")
            return None
    
    async def sync_family_schedules(self, family: Family) -> Dict[str, Any]:
        """Sync and analyze family schedules for conflicts and optimization opportunities.
        
        Args:
            family: Family object
            
        Returns:
            Sync results with conflicts and suggestions
        """
        try:
            # Get next week's events for analysis
            start_date = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
            end_date = start_date + timedelta(days=7)
            
            events = await self.get_family_events(family, start_date, end_date)
            
            # Analyze for conflicts and coordination opportunities
            conflicts = []
            coordination_opportunities = []
            
            # Group events by day for analysis
            events_by_day = {}
            for event in events:
                event_date = datetime.fromisoformat(
                    event['start']['dateTime'].replace('Z', '+00:00')
                ).date()
                
                if event_date not in events_by_day:
                    events_by_day[event_date] = []
                events_by_day[event_date].append(event)
            
            # Find coordination opportunities
            for date, day_events in events_by_day.items():
                pickup_events = [e for e in day_events if e.get('pickup_required')]
                
                for pickup_event in pickup_events:
                    opportunities = await self.get_pickup_opportunities(
                        family, 
                        pickup_event['assigned_to'], 
                        datetime.combine(date, datetime.min.time())
                    )
                    
                    if opportunities:
                        coordination_opportunities.extend(opportunities)
            
            return {
                'sync_timestamp': datetime.now().isoformat(),
                'events_analyzed': len(events),
                'conflicts_found': len(conflicts),
                'coordination_opportunities': len(coordination_opportunities),
                'conflicts': conflicts,
                'opportunities': coordination_opportunities,
                'family_schedule_health': 'good'  # Mock health status
            }
            
        except Exception as e:
            logger.error(f"Error syncing family schedules: {str(e)}")
            return {'error': str(e)}