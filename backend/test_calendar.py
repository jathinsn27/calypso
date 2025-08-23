import asyncio
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path
from dotenv import load_dotenv
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from google.oauth2 import credentials
from google_calendar import GoogleCalendarAPI

# Load environment variables from backend/.env
backend_dir = Path(__file__).resolve().parent
env_path = backend_dir / '.env'
if not env_path.exists():
    print(f"Warning: .env file not found at {env_path}")
    print("Please create a .env file in the backend directory with the following variables:")
    print("GOOGLE_CLIENT_ID=your_client_id_here")
    print("GOOGLE_CLIENT_SECRET=your_client_secret_here")
    print("GOOGLE_PROJECT_ID=your_project_id_here")
    sys.exit(1)

load_dotenv(env_path)

# If modifying these scopes, delete the file token.json.
SCOPES = ['https://www.googleapis.com/auth/calendar']

# Get credentials from environment variables
GOOGLE_CLIENT_ID = os.getenv('GOOGLE_CLIENT_ID')
GOOGLE_CLIENT_SECRET = os.getenv('GOOGLE_CLIENT_SECRET')
GOOGLE_PROJECT_ID = os.getenv('GOOGLE_PROJECT_ID')

async def get_credentials():
    """Gets valid user credentials from storage or creates new ones using env variables.

    Returns:
        Credentials, the obtained credential.
    """
    # Store token.json in the backend directory
    token_path = backend_dir / 'token.json'
    creds = None
    
    # The file token.json stores the user's access and refresh tokens, and is
    # created automatically when the authorization flow completes for the first time.
    if token_path.exists():
        creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)
    
    # If there are no (valid) credentials available, let the user log in.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            # Create flow using environment variables
            client_config = {
                "installed": {
                    "client_id": GOOGLE_CLIENT_ID,
                    "project_id": GOOGLE_PROJECT_ID,
                    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                    "token_uri": "https://oauth2.googleapis.com/token",
                    "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
                    "client_secret": GOOGLE_CLIENT_SECRET,
                    "redirect_uris": ["http://localhost"]
                }
            }
            
            flow = InstalledAppFlow.from_client_config(
                client_config, SCOPES)
            creds = flow.run_local_server(port=0)
            
        # Save the credentials for the next run
        with open(token_path, 'w') as token:
            token.write(creds.to_json())

    return creds

async def test_calendar_functions():
    """Test all Google Calendar API functions."""
    # Check if environment variables are set
    missing_vars = []
    for var in ['GOOGLE_CLIENT_ID', 'GOOGLE_CLIENT_SECRET', 'GOOGLE_PROJECT_ID']:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print(f"Error: Missing required environment variables in {env_path}:")
        for var in missing_vars:
            print(f"- {var}")
        sys.exit(1)

    try:
        # Get credentials and initialize the API
        creds = await get_credentials()
        calendar_api = GoogleCalendarAPI(creds)
        
        # 1. Test getting today's events
        print("\n=== Testing get_todays_events ===")
        today_events = await calendar_api.get_todays_events()
        print(f"Found {len(today_events)} events today:")
        for event in today_events:
            print(f"- {event.get('summary')} at {event.get('start', {}).get('dateTime', 'All day')}")

        # 2. Test getting this week's events
        print("\n=== Testing get_this_week_events ===")
        week_events = await calendar_api.get_this_week_events()
        print(f"Found {len(week_events)} events this week:")
        for event in week_events:
            print(f"- {event.get('summary')} at {event.get('start', {}).get('dateTime', 'All day')}")

        # 3. Test getting next week's events
        print("\n=== Testing get_next_week_events ===")
        next_week_events = await calendar_api.get_next_week_events()
        print(f"Found {len(next_week_events)} events next week:")
        for event in next_week_events:
            print(f"- {event.get('summary')} at {event.get('start', {}).get('dateTime', 'All day')}")

        # 4. Test scheduling a meeting
        print("\n=== Testing schedule_meeting ===")
        # Schedule a meeting for tomorrow
        tomorrow = datetime.now() + timedelta(days=1)
        start_time = tomorrow.replace(hour=10, minute=0, second=0, microsecond=0)
        end_time = start_time + timedelta(hours=1)
        
        meeting = await calendar_api.schedule_meeting(
            title="Test Meeting",
            description="This is a test meeting created by the calendar API test script",
            start_time=start_time,
            end_time=end_time,
            attendees=["your.email@example.com"],  # Replace with actual email
            location="Virtual",
            conference_solution=True
        )
        
        print("\nSuccessfully scheduled test meeting:")
        print(f"Title: {meeting.get('summary')}")
        print(f"Start: {meeting.get('start', {}).get('dateTime')}")
        print(f"Meet Link: {meeting.get('hangoutLink', 'No meet link available')}")
        print(f"Event ID: {meeting.get('id')}")

    except Exception as e:
        print(f"An error occurred: {str(e)}")

if __name__ == "__main__":
    # Create requirements.txt if it doesn't exist
    requirements_path = backend_dir / 'requirements.txt'
    if not requirements_path.exists():
        with open(requirements_path, 'w') as f:
            f.write("""google-api-python-client>=2.0.0
google-auth-httplib2>=0.1.0
google-auth-oauthlib>=0.4.0
pytz>=2021.1
python-dotenv>=0.19.0
""")
        print("Created requirements.txt with necessary dependencies")

    # Run the async test function
    asyncio.run(test_calendar_functions())