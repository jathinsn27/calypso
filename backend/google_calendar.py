from datetime import datetime, timedelta
from typing import List, Optional
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import pytz

class GoogleCalendarAPI:
    def __init__(self, credentials: Credentials):
        """Initialize the Google Calendar API client.
        
        Args:
            credentials: Google OAuth2 credentials
        """
        self.service = build('calendar', 'v3', credentials=credentials)
        self.timezone = pytz.timezone('UTC')  # Default to UTC, can be configured as needed

    async def get_todays_events(self) -> List[dict]:
        """Get all calendar events for today.
        
        Returns:
            List of calendar events for today
        """
        try:
            # Get today's start and end time
            today = datetime.now(self.timezone)
            start_time = today.replace(hour=0, minute=0, second=0, microsecond=0)
            end_time = today.replace(hour=23, minute=59, second=59, microsecond=999999)

            events_result = self.service.events().list(
                calendarId='primary',
                timeMin=start_time.isoformat(),
                timeMax=end_time.isoformat(),
                singleEvents=True,
                orderBy='startTime'
            ).execute()

            return events_result.get('items', [])

        except HttpError as error:
            print(f'Error getting today\'s events: {error}')
            return []

    async def get_this_week_events(self) -> List[dict]:
        """Get all calendar events for the current week.
        
        Returns:
            List of calendar events for the current week
        """
        try:
            # Get this week's start (Monday) and end time (Sunday)
            today = datetime.now(self.timezone)
            start_time = today - timedelta(days=today.weekday())
            start_time = start_time.replace(hour=0, minute=0, second=0, microsecond=0)
            end_time = start_time + timedelta(days=6, hours=23, minutes=59, seconds=59, microseconds=999999)

            events_result = self.service.events().list(
                calendarId='primary',
                timeMin=start_time.isoformat(),
                timeMax=end_time.isoformat(),
                singleEvents=True,
                orderBy='startTime'
            ).execute()

            return events_result.get('items', [])

        except HttpError as error:
            print(f'Error getting this week\'s events: {error}')
            return []

    async def get_next_week_events(self) -> List[dict]:
        """Get all calendar events for next week.
        
        Returns:
            List of calendar events for next week
        """
        try:
            # Get next week's start (next Monday) and end time (next Sunday)
            today = datetime.now(self.timezone)
            days_until_next_monday = 7 - today.weekday()
            start_time = today + timedelta(days=days_until_next_monday)
            start_time = start_time.replace(hour=0, minute=0, second=0, microsecond=0)
            end_time = start_time + timedelta(days=6, hours=23, minutes=59, seconds=59, microseconds=999999)

            events_result = self.service.events().list(
                calendarId='primary',
                timeMin=start_time.isoformat(),
                timeMax=end_time.isoformat(),
                singleEvents=True,
                orderBy='startTime'
            ).execute()

            return events_result.get('items', [])

        except HttpError as error:
            print(f'Error getting next week\'s events: {error}')
            return []

    async def schedule_meeting(
        self,
        title: str,
        description: str,
        start_time: datetime,
        end_time: datetime,
        attendees: List[str],
        location: Optional[str] = None,
        conference_solution: bool = True
    ) -> dict:
        """Schedule a new meeting in the calendar.
        
        Args:
            title: Meeting title
            description: Meeting description
            start_time: Meeting start time (datetime object)
            end_time: Meeting end time (datetime object)
            attendees: List of attendee email addresses
            location: Optional physical location for the meeting
            conference_solution: Whether to add Google Meet link (default: True)
        
        Returns:
            Created calendar event
        """
        try:
            event = {
                'summary': title,
                'description': description,
                'start': {
                    'dateTime': start_time.isoformat(),
                    'timeZone': str(self.timezone),
                },
                'end': {
                    'dateTime': end_time.isoformat(),
                    'timeZone': str(self.timezone),
                },
                'attendees': [{'email': email} for email in attendees],
                'reminders': {
                    'useDefault': True
                }
            }

            if location:
                event['location'] = location

            if conference_solution:
                event['conferenceData'] = {
                    'createRequest': {
                        'requestId': f"{datetime.now().timestamp()}-{title}",
                        'conferenceSolutionKey': {'type': 'hangoutsMeet'}
                    }
                }

            event = self.service.events().insert(
                calendarId='primary',
                body=event,
                conferenceDataVersion=1 if conference_solution else 0,
                sendUpdates='all'
            ).execute()

            return event

        except HttpError as error:
            print(f'Error scheduling meeting: {error}')
            raise