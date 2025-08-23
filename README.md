# 🌟 Calypso: AI-Powered Family Calendar System

<div align="center">
  <img src="https://i.imgur.com/placeholder.png" alt="Calypso Banner" width="800"/>
  
  **The ultimate AI-powered family calendar and productivity system**
  
  [![Built with React](https://img.shields.io/badge/Frontend-React-61dafb?style=flat-square&logo=react)](https://reactjs.org/)
  [![Powered by FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688?style=flat-square&logo=fastapi)](https://fastapi.tiangolo.com/)
  [![Google Calendar](https://img.shields.io/badge/Integration-Google%20Calendar-4285f4?style=flat-square&logo=google-calendar)](https://developers.google.com/calendar)
  [![Gemini AI](https://img.shields.io/badge/AI-Google%20Gemini-4285f4?style=flat-square&logo=google)](https://ai.google.com/)
</div>

---

## ✨ What is Calypso?

Calypso is a sophisticated AI-powered family calendar system that combines beautiful design with intelligent automation. It helps families coordinate schedules, assign tasks, and generate meeting checklists using advanced AI technology.

### 🎯 Key Features

- **🎨 Beautiful Calendar Interface** - Week and day views with smooth animations
- **🤖 AI Task Assignment** - Intelligent assignment of tasks to family members
- **📋 Smart Checklist Generation** - AI-powered meeting preparation checklists
- **📅 Google Calendar Integration** - Two-way sync with Google Calendar
- **👥 Family Member Management** - Color-coded calendars for each family member
- **💬 Conversational AI** - Natural language interaction with your calendar
- **🎛️ Resizable Interface** - Customizable layout with smooth interactions

## 🚀 Live Demo

**Frontend**: [http://localhost:3000](http://localhost:3000) *(after setup)*  
**Backend API Docs**: [http://localhost:8000/docs](http://localhost:8000/docs) *(after setup)*

## 📸 Screenshots

<div align="center">
  <table>
    <tr>
      <td><img src="https://i.imgur.com/placeholder1.png" alt="Week View" width="400"/><br/><em>Week View with Family Events</em></td>
      <td><img src="https://i.imgur.com/placeholder2.png" alt="AI Chat" width="400"/><br/><em>AI-Powered Task Assignment</em></td>
    </tr>
    <tr>
      <td><img src="https://i.imgur.com/placeholder3.png" alt="Checklist Generation" width="400"/><br/><em>Smart Checklist Generation</em></td>
      <td><img src="https://i.imgur.com/placeholder4.png" alt="Calendar Sync" width="400"/><br/><em>Google Calendar Integration</em></td>
    </tr>
  </table>
</div>

## 🏗️ Architecture

```mermaid
graph TD
    A[React Frontend] -->|API Calls| B[FastAPI Backend]
    B -->|AI Requests| C[Google Gemini]
    B -->|OAuth| D[Google Calendar API]
    B -->|Checklist Generation| C
    B -->|Task Assignment| C
    D -->|Events| B
    C -->|AI Responses| B
    B -->|JSON API| A
```

### Technology Stack

#### Frontend (`/frontend`)
- **React 18** + **TypeScript** - Modern UI framework with type safety
- **Vite** - Lightning-fast build tool and dev server
- **Tailwind CSS** - Utility-first styling with custom design system
- **React Query** - Server state management and caching
- **Axios** - HTTP client with interceptors

#### Backend (`/backend`)
- **FastAPI** - High-performance async Python web framework
- **Google Calendar API** - Calendar integration and OAuth
- **Google Gemini AI** - Advanced language model for AI features
- **Pydantic** - Data validation and serialization
- **Uvicorn** - ASGI server for production deployment

## 🚀 Quick Start

### Prerequisites
- **Node.js 18+** for the frontend
- **Python 3.9+** for the backend
- **Google Cloud Account** for Calendar and Gemini API access

### 1. Clone the Repository
```bash
git clone <your-repo-url>
cd calypso
```

### 2. Backend Setup
```bash
cd backend

# Install Python dependencies
pip install -r requirements_api.txt

# Create environment file
cp .env.example .env
# Edit .env with your API keys (see Backend Setup Guide)

# Start the backend server
python api.py
```

**Backend will run on**: [http://127.0.0.1:8000](http://127.0.0.1:8000)

### 3. Frontend Setup
```bash
cd ../frontend

# Install Node.js dependencies
npm install

# Start the development server
npm run dev
```

**Frontend will run on**: [http://localhost:3000](http://localhost:3000)

### 4. API Keys Setup

#### Google Calendar API
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing
3. Enable the Google Calendar API
4. Create OAuth 2.0 credentials (Desktop Application)
5. Add credentials to `.env` file

#### Google Gemini API
1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a new API key
3. Add to `.env` file as `GEMINI_API_KEY`

## 📖 Detailed Documentation

- **[Frontend Documentation](./frontend/README.md)** - React app setup, components, and features
- **[Backend Documentation](./backend/README.md)** - FastAPI server, AI integration, and Google APIs
- **[API Documentation](http://localhost:8000/docs)** - Interactive API explorer (after starting backend)

## 🎯 Core Features Deep Dive

### 🤖 AI-Powered Task Assignment
```typescript
// Natural language task assignment
"Who can pick up Max tomorrow at 3pm?"
→ AI analyzes family calendars and suggests the best person

// Smart conflict detection
"Schedule team meeting for everyone next week"
→ AI finds optimal time slots when everyone is available
```

### 📋 Intelligent Checklist Generation
```typescript
// Context-aware checklist creation
Meeting: "Q3 Planning Session"
→ Generates: Budget reports, team availability, conference room booking, etc.

Meeting: "Client Presentation" 
→ Generates: Presentation slides, demo environment, client contact info, etc.
```

### 📅 Seamless Google Calendar Integration
- **Import Events** - Pull events from your Google Calendar
- **Create Events** - Add events with Google Meet links automatically
- **Two-way Sync** - Changes reflect in both systems
- **OAuth Security** - Secure authentication with Google

## 🎨 Design System

### Color Themes
Each family member gets a unique color theme:
- **Sarah** - Violet (`#8b5cf6`)
- **John** - Sky (`#0ea5e9`) 
- **Emily** - Green (`#10b981`)
- **Max** - Amber (`#f59e0b`)

### UI/UX Features
- **Smooth Animations** - Directional slide transitions for date navigation
- **Responsive Design** - Works beautifully on all screen sizes
- **Resizable Panels** - Customize your workspace layout
- **Dark Mode Chat** - Professional dark interface for AI chat
- **Hover Effects** - Subtle interactions throughout the interface

## 🚦 Usage Examples

### Family Coordination
```
👤 You: "Who can drive Emily to soccer practice on Thursday?"
🤖 AI: "John has the most availability on Thursday afternoon. I've checked everyone's schedule and he's free from 2-6 PM."
```

### Meeting Planning
```
📋 Generate checklist for "Board Meeting"
→ ✅ Financial reports prepared
→ ✅ Quarterly metrics compiled  
→ ✅ Presentation slides ready
→ ✅ Conference room booked
→ ✅ Attendee list confirmed
```

### Smart Scheduling
```
📅 "Schedule family dinner for this weekend"
→ AI analyzes everyone's weekend plans
→ Suggests optimal time when all family members are free
→ Creates event with location suggestions
```

## 🔧 Development

### Project Structure
```
calypso/
├── frontend/                 # React TypeScript frontend
│   ├── src/
│   │   ├── components/      # UI components
│   │   ├── services/        # API integration
│   │   ├── types/           # TypeScript definitions
│   │   └── utils/           # Helper functions
│   └── package.json
├── backend/                  # FastAPI Python backend
│   ├── api.py              # Main FastAPI app
│   ├── checklist.py        # AI checklist generation
│   ├── google_calendar.py  # Google Calendar integration
│   └── requirements_api.txt
└── new_ui/                  # Original design reference
```

### Development Workflow
1. **Backend First** - Start the Python API server
2. **Frontend Development** - React app with hot reload
3. **API Integration** - Frontend proxies to backend
4. **Testing** - Both manual testing and automated checks

## 🧪 Testing

### Backend Testing
```bash
cd backend

# Test health endpoint
curl http://127.0.0.1:8000/api/health

# Test checklist generation
python test_checklist.py

# Test Google Calendar integration
python test_calendar.py

# Run comprehensive demo
python run_demo.py
```

### Frontend Testing
```bash
cd frontend

# Type checking
npm run type-check

# Linting
npm run lint

# Build test
npm run build
```

## 🔒 Security & Privacy

- **OAuth 2.0** - Secure Google account integration
- **Local Storage** - Sensitive data stored locally only
- **CORS Protection** - Backend configured for frontend-only access
- **Input Validation** - All API inputs validated and sanitized
- **No Data Persistence** - No permanent storage of personal information

## 🚀 Deployment

### Development
Both servers run locally:
- Backend: `python api.py` → [http://127.0.0.1:8000](http://127.0.0.1:8000)
- Frontend: `npm run dev` → [http://localhost:3000](http://localhost:3000)

### Production (Future)
- **Frontend**: Build with `npm run build`, serve with Nginx/Apache
- **Backend**: Deploy with Docker, use Gunicorn + Uvicorn workers
- **Database**: Add PostgreSQL for persistent storage
- **Hosting**: AWS/GCP/Vercel for scalable deployment

## 🗺️ Roadmap

### Phase 1 (Current)
- ✅ Core calendar functionality
- ✅ AI task assignment
- ✅ Google Calendar integration
- ✅ Checklist generation

### Phase 2 (Planned)
- 🔄 Mobile responsive design improvements
- 🔄 User authentication system
- 🔄 Multi-family support
- 🔄 Push notifications

### Phase 3 (Future)
- 📱 Mobile app (React Native)
- 🔔 Smart notifications
- 📊 Analytics dashboard
- 🌐 PWA capabilities
- 🎨 Custom themes
- 🔄 Offline support

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guide](CONTRIBUTING.md) for details.

### Development Setup
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

### Areas for Contribution
- **UI/UX Improvements** - Design enhancements and animations
- **AI Features** - Enhanced natural language processing
- **Integration** - Additional calendar and productivity service integrations
- **Mobile Support** - Responsive design improvements
- **Testing** - Automated test coverage
- **Documentation** - User guides and developer docs

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Google** - For the powerful Gemini AI and Calendar APIs
- **FastAPI** - For the incredible Python web framework
- **React Team** - For the robust frontend framework
- **Tailwind CSS** - For the beautiful, utility-first styling system
- **Vite** - For the lightning-fast development experience

## 📞 Support

### Getting Help
- 📖 **Documentation**: Check the detailed READMEs in `frontend/` and `backend/`
- 🐛 **Issues**: Report bugs or request features on GitHub Issues
- 💬 **Discussions**: Join community discussions on GitHub Discussions

### Common Issues
- **API Keys**: Ensure all environment variables are set correctly
- **Port Conflicts**: Default ports are 3000 (frontend) and 8000 (backend)
- **Google APIs**: Verify Calendar API is enabled in Google Cloud Console
- **Dependencies**: Use Node.js 18+ and Python 3.9+

---

<div align="center">
  <p><strong>Built with ❤️ by the Calypso team</strong></p>
  <p><em>Making family coordination effortless through AI</em></p>
  
  [![Stars](https://img.shields.io/github/stars/your-username/calypso?style=social)](https://github.com/your-username/calypso)
  [![Forks](https://img.shields.io/github/forks/your-username/calypso?style=social)](https://github.com/your-username/calypso/fork)
  [![License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
</div>