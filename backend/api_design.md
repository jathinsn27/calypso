# Unified API Design: Calypso + FamilyFlow Integration

## Overview
This document outlines the unified API structure that combines the calendar functionality of Calypso with the family coordination capabilities of FamilyFlow.

## API Structure

### Base URL
- Development: `http://127.0.0.1:8000`
- Production: `https://api.calypso.com`

### Authentication
- JWT-based authentication for user sessions
- Google OAuth for calendar access
- Session management for family coordination

---

## Endpoint Categories

### 1. System & Health
```
GET  /api/health                     # System health check
GET  /api/version                    # API version info
GET  /api/config/status              # Configuration status
```

### 2. Authentication & Security
```
POST /api/auth/login                 # User login
POST /api/auth/logout                # User logout
POST /api/auth/refresh               # Refresh JWT token
GET  /api/auth/user                  # Get current user info
```

### 3. Google Integration
```
GET  /api/google/auth/status         # Google auth status
POST /api/google/auth/refresh        # Refresh Google tokens
GET  /api/google/calendar/events/today      # Today's events
GET  /api/google/calendar/events/week       # Week's events  
GET  /api/google/calendar/events/next-week  # Next week's events
POST /api/google/calendar/events            # Create calendar event
```

### 4. Family Management
```
POST /api/family/setup               # Initial family setup (wizard)
GET  /api/family/{family_id}         # Get family details
PUT  /api/family/{family_id}         # Update family config
DELETE /api/family/{family_id}       # Delete family
GET  /api/family/{family_id}/status  # Family status overview

# Family Members
GET  /api/family/{family_id}/members      # List all family members
POST /api/family/{family_id}/parents     # Add parent
PUT  /api/family/{family_id}/parents/{parent_id}  # Update parent
DELETE /api/family/{family_id}/parents/{parent_id} # Remove parent

POST /api/family/{family_id}/children    # Add child
PUT  /api/family/{family_id}/children/{child_id}   # Update child
DELETE /api/family/{family_id}/children/{child_id} # Remove child

# Activities
GET  /api/family/{family_id}/activities       # List all activities
POST /api/family/{family_id}/children/{child_id}/activities    # Add activity
PUT  /api/family/{family_id}/activities/{activity_id}          # Update activity
DELETE /api/family/{family_id}/activities/{activity_id}        # Remove activity
```

### 5. Coordination & Logistics
```
# Coordination Requests
POST /api/coordination/requests       # Create pickup request
GET  /api/coordination/requests       # List active requests  
GET  /api/coordination/requests/{request_id}    # Get specific request
PUT  /api/coordination/requests/{request_id}    # Update request
DELETE /api/coordination/requests/{request_id}  # Cancel request

# Coordination Processing
POST /api/coordination/assign         # Process and assign pickup
POST /api/coordination/optimize       # Get optimal assignment
GET  /api/coordination/history        # Coordination history

# Parent Communication
POST /api/coordination/notify         # Send notifications
GET  /api/coordination/messages       # Get messages/communication log
```

### 6. AI & Automation
```
POST /api/ai/task-assignment          # AI-powered task assignment
POST /api/ai/checklist/generate       # Generate meeting checklists
POST /api/ai/coordination/suggest     # AI coordination suggestions
POST /api/ai/optimize/schedule        # AI schedule optimization
GET  /api/ai/insights/{family_id}     # Family coordination insights
```

### 7. Scenarios & Testing
```
GET  /api/scenarios/{family_id}       # List available scenarios
POST /api/scenarios/{family_id}/run   # Run specific scenario
GET  /api/scenarios/{family_id}/results # Get scenario results
POST /api/scenarios/{family_id}/create  # Create custom scenario
```

### 8. Analytics & Reports
```
GET  /api/analytics/{family_id}/overview    # Family coordination overview
GET  /api/analytics/{family_id}/efficiency  # Coordination efficiency metrics
GET  /api/analytics/{family_id}/patterns    # Activity and coordination patterns
GET  /api/reports/{family_id}/monthly       # Monthly coordination report
```

---

## Data Models

### Core Models
- `Family`: Complete family configuration
- `Parent`: Parent with availability and preferences  
- `Child`: Child with activities and preferences
- `Activity`: Activity with scheduling and location details

### Coordination Models
- `CoordinationRequest`: Pickup/coordination request
- `CoordinationResult`: Result of coordination process
- `CoordinationSession`: Complete coordination session

### Calendar Models
- `CalendarEvent`: Unified calendar event (Google + internal)
- `EventAttendee`: Event attendee information

### AI Models
- `TaskAssignment`: AI-generated task assignment
- `Checklist`: AI-generated checklist
- `CoordinationSuggestion`: AI coordination suggestion

---

## Request/Response Format

### Standard Response Structure
```json
{
  "status": "success|error", 
  "message": "Human readable message",
  "data": { ... },           // Response data
  "timestamp": "2024-01-01T12:00:00Z",
  "request_id": "uuid"
}
```

### Error Response Structure
```json
{
  "status": "error",
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid input data",
    "details": { ... },       // Detailed error info
    "field_errors": { ... }   // Field-specific errors
  },
  "timestamp": "2024-01-01T12:00:00Z",
  "request_id": "uuid"
}
```

---

## Security Considerations

### Authentication
- JWT tokens with configurable expiration
- Google OAuth for calendar access
- Family-level access control

### Authorization
- Family members can only access their own family data
- Parents have full access, children have limited access
- Admin endpoints for system management

### Data Protection
- All sensitive data encrypted at rest
- PII handling compliance
- Secure communication (HTTPS only)

---

## Rate Limiting

### API Limits
- General endpoints: 100 requests/minute per user
- AI endpoints: 20 requests/minute per user  
- Google API endpoints: Follows Google's rate limits
- Coordination endpoints: 50 requests/minute per family

### Scenarios
- Scenario testing: 10 scenarios/hour per family
- Heavy operations: 5 requests/minute per user

---

## Versioning Strategy

### URL Versioning
- Current: `/api/v1/...`
- Future: `/api/v2/...`

### Backward Compatibility
- v1 endpoints maintained for 12 months after v2 release
- Deprecation warnings in response headers
- Migration guides for breaking changes

---

## Integration Points

### Frontend Integration
- React components consume unified API
- Real-time updates via WebSocket (future)
- Offline support with local caching

### External Services
- Google Calendar API integration
- Email notification services
- Push notification services (future)

### Database Integration
- Convex for real-time data
- Local SQLite for development
- PostgreSQL for production (future)

---

This unified API design provides a comprehensive foundation for integrating both calendar and family coordination functionality while maintaining scalability and extensibility.