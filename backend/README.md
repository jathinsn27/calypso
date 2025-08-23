# Calypso Backend

A powerful FastAPI backend providing AI-powered checklist generation and Google Calendar integration for the Calypso family calendar system.

## ✨ Features

### 🤖 AI-Powered Services
- **Meeting Checklist Generation**: Generate contextual checklists using Google's Gemini AI
- **Task Assignment**: Intelligent task assignment based on family member availability
- **Natural Language Processing**: Understand and process natural language requests

### 📅 Google Calendar Integration
- **OAuth 2.0 Authentication**: Secure Google account integration
- **Event Management**: Create, read, and manage calendar events
- **Multi-timeframe Support**: Today, this week, next week event fetching
- **Google Meet Integration**: Automatic video conference link creation

### 🚀 High-Performance API
- **FastAPI Framework**: Modern, fast web framework with automatic API documentation
- **Async/Await**: Non-blocking operations for better performance
- **CORS Support**: Cross-origin resource sharing for frontend integration
- **Error Handling**: Comprehensive error handling and user-friendly responses

## 🚀 Quick Start

### Prerequisites
- Python 3.9 or higher
- Google Cloud Project with Calendar API enabled
- Google Gemini API access

### Installation

1. **Install dependencies:**
   ```bash
   pip install -r requirements_api.txt
   ```

2. **Set up environment variables:**
   Create a `.env` file in the backend directory:
   ```env
   # Google Calendar API Configuration
   GOOGLE_CLIENT_ID=your_google_client_id_here
   GOOGLE_CLIENT_SECRET=your_google_client_secret_here
   GOOGLE_PROJECT_ID=your_google_project_id_here

   # Google Gemini API Configuration
   GEMINI_API_KEY=your_gemini_api_key_here
   ```

3. **Start the server:**
   ```bash
   python api.py
   ```

4. **Access the API:**
   - API Server: [http://127.0.0.1:8000](http://127.0.0.1:8000)
   - Interactive Docs: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
   - OpenAPI Schema: [http://127.0.0.1:8000/openapi.json](http://127.0.0.1:8000/openapi.json)

### Google API Setup

1. **Create a Google Cloud Project:**
   - Go to [Google Cloud Console](https://console.cloud.google.com/)
   - Create a new project or select existing one

2. **Enable Google Calendar API:**
   - Navigate to "APIs & Services" > "Library"
   - Search for "Google Calendar API" and enable it

3. **Create OAuth 2.0 Credentials:**
   - Go to "APIs & Services" > "Credentials"
   - Click "Create Credentials" > "OAuth 2.0 Client ID"
   - Choose "Desktop Application"
   - Download the credentials JSON

4. **Extract credentials to .env:**
   - Copy `client_id`, `client_secret`, and `project_id` to your `.env` file

5. **Get Gemini API Key:**
   - Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
   - Create a new API key
   - Add it to your `.env` file

## 🏗️ Architecture

### Tech Stack
- **FastAPI** - Modern, fast web framework for building APIs
- **Google APIs Client Library** - Official Google Calendar API integration
- **Google Generative AI** - Gemini AI for intelligent content generation
- **Pydantic** - Data validation and settings management
- **Uvicorn** - ASGI server for FastAPI
- **Python-dotenv** - Environment variable management

### Project Structure
```
backend/
├── api.py                   # Main FastAPI application
├── checklist.py            # AI checklist generation module
├── google_calendar.py      # Google Calendar API wrapper
├── test_calendar.py        # Google Calendar testing utilities
├── requirements_api.txt    # Production dependencies
├── .env                    # Environment configuration (create this)
└── token.json             # OAuth token storage (auto-created)
```

### API Endpoints

#### Health Check
```
GET /api/health
```
Returns server health status and version information.

#### Checklist Generation
```
POST /api/checklist/generate
Content-Type: application/json

{
  "title": "Weekly Team Standup",
  "description": "Weekly check-in with development team",
  "min_items": 3,
  "max_items": 7
}
```

#### Google Calendar Events
```
GET /api/calendar/events/today     # Today's events
GET /api/calendar/events/week      # This week's events  
GET /api/calendar/events/next-week # Next week's events
```

#### Create Calendar Event
```
POST /api/calendar/events
Content-Type: application/json

{
  "title": "Team Meeting",
  "description": "Weekly standup meeting",
  "start_time": "2025-08-23T10:00:00",
  "end_time": "2025-08-23T11:00:00",
  "attendees": ["colleague@company.com"],
  "location": "Conference Room A",
  "conference_solution": true
}
```

#### AI Task Assignment
```
POST /api/ai/task-assignment
Content-Type: application/json

{
  "prompt": "Who can pick up Max tomorrow at 3pm?",
  "current_date": "2025-08-23T10:00:00Z",
  "family_calendars": [...]
}
```

#### Authentication Management
```
GET /api/calendar/auth/status      # Check authentication status
POST /api/calendar/auth/refresh    # Refresh OAuth token
```

## 🤖 AI Integration

### Gemini AI Configuration
The system uses Google's Gemini 2.0 Flash Lite model for:
- Meeting checklist generation
- Task assignment reasoning
- Natural language processing

### Checklist Generation Process
1. **Input Validation**: Validate meeting title, description, and item constraints
2. **Prompt Engineering**: Construct optimized prompts for Gemini
3. **AI Processing**: Send request to Gemini with structured schema
4. **Response Parsing**: Parse and validate JSON response
5. **Error Handling**: Fallback responses for API failures

### Task Assignment Logic
1. **Calendar Analysis**: Process family member schedules
2. **Availability Detection**: Identify time conflicts and free slots
3. **AI Reasoning**: Generate assignment recommendations
4. **Response Formatting**: Structure recommendations with explanations

## 📅 Google Calendar Integration

### OAuth 2.0 Flow
1. **Initial Authentication**: Redirect user to Google OAuth
2. **Token Storage**: Securely store refresh tokens locally
3. **Token Refresh**: Automatic token renewal when expired
4. **Error Recovery**: Graceful handling of authentication errors

### Event Management Features
- **Multi-calendar Support**: Handle multiple Google calendars
- **Event Creation**: Create events with rich metadata
- **Google Meet Integration**: Automatic video conference links
- **Time Zone Handling**: Proper timezone conversion and storage
- **Recurring Events**: Support for recurring event patterns

### API Wrapper Classes

#### ChecklistGenerator
```python
from checklist import ChecklistGenerator

generator = ChecklistGenerator()
result = await generator.generate_meeting_checklist(
    title="Team Standup",
    description="Weekly meeting",
    min_items=3,
    max_items=7
)
```

#### GoogleCalendarAPI
```python
from google_calendar import GoogleCalendarAPI

calendar = GoogleCalendarAPI(credentials)
events = await calendar.get_todays_events()
new_event = await calendar.schedule_meeting(
    title="Meeting",
    start_time=datetime.now(),
    end_time=datetime.now() + timedelta(hours=1),
    attendees=["user@example.com"]
)
```

## 🔧 Configuration

### Environment Variables
```env
# Required: Google Calendar API
GOOGLE_CLIENT_ID=576328850901-xxx.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=GOCSPX-xxx
GOOGLE_PROJECT_ID=your-project-id

# Required: Google Gemini AI
GEMINI_API_KEY=AIzaSyxxx

# Optional: Debug mode
DEBUG=false
```

### CORS Configuration
The API is configured to accept requests from:
- `http://localhost:3000` (Vite dev server)
- `http://localhost:5173` (Alternative Vite port)
- `http://127.0.0.1:3000`
- `http://127.0.0.1:5173`

### Server Configuration
```python
# Default server settings
HOST = "127.0.0.1"
PORT = 8000
RELOAD = True  # Development mode
LOG_LEVEL = "info"
```

## 🧪 Testing

### Manual Testing
```bash
# Test health endpoint
curl http://127.0.0.1:8000/api/health

# Test checklist generation
curl -X POST http://127.0.0.1:8000/api/checklist/generate \
  -H "Content-Type: application/json" \
  -d '{"title": "Test Meeting", "min_items": 2, "max_items": 4}'

# Test calendar events (requires authentication)
curl http://127.0.0.1:8000/api/calendar/events/today
```

### Test Scripts
```bash
# Run Google Calendar integration test
python test_calendar.py

# Run checklist generation test
python test_checklist.py

# Run comprehensive demo
python run_demo.py
```

### Authentication Testing
The system includes OAuth testing utilities:
- Automatic browser opening for authentication
- Token storage and validation
- Error handling for expired tokens

## 🚦 Error Handling

### Global Exception Handler
All unhandled exceptions are caught and returned as structured JSON:
```json
{
  "status": "error",
  "message": "User-friendly error message",
  "detail": "Technical details (debug mode only)"
}
```

### Specific Error Types
- **Validation Errors**: Pydantic model validation failures
- **API Errors**: External service (Google, Gemini) failures  
- **Authentication Errors**: OAuth token issues
- **Rate Limiting**: API quota exceeded handling

### Logging
Comprehensive logging for:
- API requests and responses
- Authentication flows
- Error conditions
- Performance metrics

## 🔒 Security

### Authentication Security
- OAuth 2.0 with PKCE (Proof Key for Code Exchange)
- Secure token storage with encryption
- Automatic token rotation
- Scope-limited permissions

### API Security
- CORS protection
- Request validation
- Rate limiting (planned)
- Input sanitization

### Data Privacy
- No persistent user data storage
- Local-only token management
- Minimal data collection
- GDPR compliance considerations

## 🚀 Performance

### Async Operations
All I/O operations are asynchronous:
- Google API calls
- AI model requests
- File operations
- Network requests

### Caching Strategy
- In-memory credential caching
- API response caching (planned)
- Token validation caching

### Optimization Features
- Connection pooling for HTTP requests
- Lazy loading of heavy dependencies
- Efficient JSON parsing
- Minimal memory footprint

## 📊 Monitoring

### Health Checks
The `/api/health` endpoint provides:
- Server status
- Timestamp
- Version information
- Dependency status (planned)

### Logging
Structured logging with:
- Request/response times
- Error tracking
- Authentication events
- API usage metrics

## 🔧 Deployment

### Development Deployment
```bash
python api.py
```

### Production Deployment
```bash
# Using uvicorn directly
uvicorn api:app --host 0.0.0.0 --port 8000

# Using gunicorn (recommended)
pip install gunicorn
gunicorn api:app -k uvicorn.workers.UnicornWorker
```

### Docker Deployment (Future)
```dockerfile
FROM python:3.11-slim
COPY requirements_api.txt .
RUN pip install -r requirements_api.txt
COPY . .
CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]
```

## 🛠️ Troubleshooting

### Common Issues

**"GEMINI_API_KEY not found"**
- Ensure `.env` file exists in backend directory
- Verify `GEMINI_API_KEY` is set correctly
- Check for leading/trailing spaces

**"Failed to initialize Google Calendar API"**
- Verify Google Cloud project setup
- Check OAuth 2.0 credentials configuration
- Ensure Calendar API is enabled

**"Model not found" error**
- Verify Gemini API access
- Check if model name is current
- Ensure API key has proper permissions

**Port already in use**
- Change port in `api.py`: `uvicorn.run(..., port=8001)`
- Or kill existing process: `lsof -ti:8000 | xargs kill`

### Debug Mode
Enable debug mode by setting `DEBUG=true` in `.env`:
- Detailed error messages
- Request/response logging
- Stack traces in API responses

---

Built with ⚡ using FastAPI, Google APIs, and Gemini AI