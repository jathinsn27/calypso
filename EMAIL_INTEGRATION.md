# 📧 Calypso Email Integration with AgentMail

## Overview

The Calypso Family Coordination System now includes comprehensive email integration using **AgentMail**, providing each family member with their own email agent for notifications and daily summaries.

## Features

### 🤖 Individual Email Agents
- **Mom (Sarah)**: `mom@agentmail.to` - Manages educational tasks and morning routines
- **Dad (Mike)**: `dad@agentmail.to` - Handles transportation and technical coordination
- **Emma (12yo)**: `emma@agentmail.to` - Receives school and activity notifications
- **Alex (8yo)**: `alex@agentmail.to` - Gets simplified family coordination updates

### 📅 Automatic Calendar Notifications
- **Event Creation Alerts**: When tasks are assigned via AI chat, all family members receive email notifications
- **Personalized Messages**: Assigned member gets "Your Task" emails, others get "Family Event" notifications
- **Detailed Context**: Includes event time, location, description, and AI reasoning

### 📊 Daily Email Summaries
- **Smart Email Parsing**: Categorizes emails into urgent, calendar-related, school, family, financial, and health
- **Family Dashboard**: View all family members' email status in one interface
- **Priority Highlighting**: Urgent items are flagged and displayed prominently

## Setup Instructions

### 1. AgentMail Configuration

1. **Get AgentMail API Key**:
   - Visit [agentmail.to](https://agentmail.to)
   - Sign up and get your API key
   - Your key: `fe79078e0ef1311b955ac00f39ba887b6e04b3570300d5e8a5d1db1ea95432ea`

2. **Configure Environment**:
   ```bash
   # In /Users/alhinai/yc/calypso/backend/.env
   AGENTMAIL_API_KEY=fe79078e0ef1311b955ac00f39ba887b6e04b3570300d5e8a5d1db1ea95432ea
   
   # Family Member Inboxes
   MOM_INBOX_ID=mom@agentmail.to
   DAD_INBOX_ID=dad@agentmail.to
   EMMA_INBOX_ID=emma@agentmail.to
   ALEX_INBOX_ID=alex@agentmail.to
   ```

### 2. Backend Setup

The email service is automatically integrated with the FastAPI backend:

- **Email Router**: `/api/email/` endpoints for all email operations
- **Auto-Notifications**: Calendar events trigger automatic email notifications
- **Background Tasks**: Email sending happens asynchronously

### 3. Frontend Integration

The Email Panel is accessible from the main calendar interface:

- **Email Center Button**: Purple "📧 Email Center" button in header
- **Family Dashboard**: View all family members' email summaries
- **Real-time Status**: Check email service connectivity
- **Test Functions**: Test email notifications

## API Endpoints

### Email Service Status
```
GET /api/email/
```

### Send Calendar Notification
```
POST /api/email/notify/calendar
{
  "member": "mom",
  "event_title": "Pick up Alex from soccer",
  "event_time": "2025-08-24T17:00:00",
  "event_details": {"location": "Memorial Park"}
}
```

### Notify All Family Members
```
POST /api/email/notify/all
{
  "event_title": "Family Dinner",
  "event_time": "2025-08-24T18:00:00", 
  "assigned_member": "mom",
  "event_details": {"reasoning": "Mom is available and skilled at cooking"}
}
```

### Get Family Email Summaries
```
GET /api/email/summary/all
```

### Get Individual Member Summary
```
GET /api/email/summary/mom
```

### Test Email Notification
```
POST /api/email/test/notification
```

## How It Works

### 1. **Automatic Calendar Notifications**
When you ask the AI "Who can pick up Alex at 5pm tomorrow?":

1. **AI Processing**: Agent system analyzes family availability
2. **Task Assignment**: Determines best family member (e.g., Mike)
3. **Email Notifications**: Automatically sends emails to all family members:
   - **Mike**: "📋 Your Task: Pick up Alex from soccer practice"
   - **Sarah, Emma, Alex**: "📅 Family Event: Pick up Alex from soccer practice (assigned to Mike)"

### 2. **Daily Email Summaries**
Each family member's emails are analyzed daily for:
- **Urgent Items**: Flagged with keywords like "urgent", "ASAP", "deadline"
- **Calendar Related**: Meeting, appointment, event, schedule mentions
- **School Notifications**: Teacher, homework, grade, parent conference
- **Family Coordination**: Pickup, drop-off, babysitter, family activities
- **Financial**: Bills, payments, invoices, banking
- **Health**: Doctor appointments, medical, dentist visits

### 3. **Smart Email Categorization**
The system intelligently categorizes emails using keyword analysis:

```python
urgent_keywords = ['urgent', 'asap', 'emergency', 'important', 'deadline']
calendar_keywords = ['meeting', 'appointment', 'event', 'schedule', 'reminder']
school_keywords = ['school', 'teacher', 'homework', 'grade', 'parent conference']
family_keywords = ['pickup', 'drop off', 'babysitter', 'family', 'children']
```

## Usage Examples

### Chat Integration
```
User: "Who can take Emma to her piano lesson at 3pm?"
AI: "Sarah is available and handles educational activities"
📧 Automatic emails sent to entire family
```

### Email Panel Features
- **📊 Family Dashboard**: See unread counts, urgent items, calendar events for all members
- **👤 Individual Views**: Deep dive into each family member's email summary
- **🧪 Test Functions**: Test email connectivity and notifications
- **🔄 Real-time Refresh**: Update summaries on demand

### Agent System Integration
The email system integrates seamlessly with the existing Agent System Panel:

```
[6:04:15 PM] 📧 Email notifications sent for task: Pick up Alex from soccer practice
[6:04:16 PM] ✅ 4 family members notified via AgentMail
[6:04:17 PM] 📊 Email summaries updated with new coordination activity
```

## Benefits

### For Parents
- **Never Miss Important Family Coordination**: Get notified about every task assignment
- **Stay Informed**: Know when tasks are assigned to other family members  
- **Email Organization**: Automatically categorized daily email summaries

### For Children
- **Age-Appropriate Notifications**: Simplified messages suitable for their age level
- **Family Awareness**: Understand family coordination and their role in it
- **Digital Literacy**: Learn email communication in a family-safe environment

### For the Family System
- **Seamless Integration**: Email notifications happen automatically with AI task assignments
- **Comprehensive Logging**: All family email activity is logged in the Agent System Panel
- **Multi-Channel Communication**: Combines in-app notifications with email alerts

## Architecture

### Backend Components
- **`FamilyEmailService`**: Core email service with AgentMail integration
- **`EmailRouter`**: FastAPI endpoints for email operations
- **Background Tasks**: Asynchronous email sending
- **Auto-Integration**: Calendar event notifications trigger email sending

### Frontend Components  
- **`EmailPanel`**: Main email dashboard interface
- **Header Integration**: Easy access via "📧 Email Center" button
- **Real-time Status**: Connection and service health monitoring

### AgentMail Integration
- **Individual Inboxes**: Each family member has dedicated email agent
- **Smart Parsing**: Categorizes emails by importance and type
- **Family Coordination**: Sends appropriate notifications to all members

## Troubleshooting

### Email Service Not Working
1. **Check API Key**: Ensure `AGENTMAIL_API_KEY` is set correctly in `.env`
2. **Verify Inbox IDs**: Make sure family member inbox IDs are configured
3. **Test Connection**: Use the "🧪 Test Email" button in Email Panel
4. **Check Logs**: Look for email errors in Agent System Panel logs

### No Email Notifications
1. **Environment Variables**: Verify all email inbox IDs are set
2. **AgentMail Status**: Check if AgentMail service is accessible
3. **Background Tasks**: Email sending happens asynchronously, may take a moment

### Email Summaries Empty
1. **AgentMail API**: Ensure API key has access to read emails
2. **Inbox Configuration**: Verify inbox IDs match your AgentMail setup
3. **Date Range**: Email summaries are generated for current day

## Future Enhancements

- **📱 Mobile Notifications**: Push notifications via email bridges
- **🤖 AI Email Responses**: Auto-reply to simple family coordination emails
- **📈 Email Analytics**: Detailed family communication insights
- **🔗 Calendar Integration**: Direct email-to-calendar event creation
- **👨‍👩‍👧‍👦 Family Email Templates**: Pre-designed templates for common family scenarios

## Security & Privacy

- **Individual Agent Isolation**: Each family member has separate email agent
- **No Email Content Storage**: Summaries are generated on-demand, not stored
- **Secure API Communication**: All AgentMail API calls use authenticated HTTPS
- **Family-Only Access**: Email summaries only accessible within family dashboard

---

The email integration transforms Calypso from a calendar coordination tool into a comprehensive family communication hub, ensuring every family member stays informed and coordinated through multiple channels. 📧✨