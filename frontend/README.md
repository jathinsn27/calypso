# Calypso Frontend

A beautiful, AI-powered family calendar and checklist system built with React, TypeScript, and Tailwind CSS.

## ✨ Features

### 🎯 Core Calendar Features
- **Week & Day Views**: Switch between comprehensive week view and detailed day view
- **Family Member Management**: Color-coded calendar events for each family member
- **Event Management**: Click events for detailed information, overlapping event handling
- **Responsive Design**: Beautiful animations and smooth interactions

### 🤖 AI-Powered Features
- **Task Assignment**: AI suggests the best family member for tasks based on availability
- **Meeting Checklist Generation**: Generate contextual checklists for any meeting type
- **Smart Scheduling**: Intelligent event placement and conflict detection

### 📅 Google Calendar Integration
- **Real-time Sync**: Import events from Google Calendar
- **Two-way Integration**: Create events that sync back to Google Calendar
- **OAuth Authentication**: Secure Google account integration
- **Event Creation**: Create events with Google Meet links, locations, and attendees

### 💬 Interactive Chat Interface
- **AI Assistant**: Chat with Calypso for task assignment and scheduling
- **Contextual Responses**: AI understands your family's schedule and preferences
- **Event Creation**: Create events directly from chat conversations

## 🚀 Quick Start

### Prerequisites
- Node.js 18.0.0 or higher
- Python backend server running (see `../backend/README.md`)

### Installation

1. **Install dependencies:**
   ```bash
   npm install
   ```

2. **Start the development server:**
   ```bash
   npm run dev
   ```

3. **Access the application:**
   Open [http://localhost:3000](http://localhost:3000) in your browser

### Build for Production

```bash
npm run build
npm run preview
```

## 🏗️ Architecture

### Tech Stack
- **React 18** - UI framework with hooks and modern patterns
- **TypeScript** - Type safety and better developer experience
- **Vite** - Fast build tool and development server
- **Tailwind CSS** - Utility-first styling with custom design system
- **React Query** - Server state management and caching
- **Axios** - HTTP client with request/response interceptors

### Project Structure
```
frontend/
├── src/
│   ├── components/          # React components
│   │   ├── CalendarView.tsx # Week view calendar grid
│   │   ├── DayView.tsx      # Day view for individual schedules
│   │   ├── Sidebar.tsx      # Avatar panel + AI chat
│   │   ├── Header.tsx       # Navigation and date controls
│   │   ├── ChecklistPanel.tsx # AI checklist generation
│   │   ├── CalendarSync.tsx # Google Calendar integration
│   │   └── Icons.tsx        # SVG icon components
│   ├── services/
│   │   └── api.ts           # API client and endpoints
│   ├── types/               # TypeScript type definitions
│   ├── constants/           # App constants and sample data
│   ├── utils/               # Utility functions
│   └── styles/              # Global styles
├── public/                  # Static assets
└── package.json            # Dependencies and scripts
```

### Key Components

#### App.tsx
Main application component managing:
- Calendar state and view modes
- Family member selection
- Event management
- Sidebar resizing
- Modal states

#### Sidebar.tsx
Integrated panel containing:
- **AvatarPanel**: Family member selection with color-coded avatars
- **ChatPanel**: AI-powered chat interface for task assignment

#### CalendarView.tsx & DayView.tsx
Calendar rendering components with:
- Complex overlapping event layout algorithms
- Responsive grid systems
- Event positioning calculations
- Interactive event selection

#### ChecklistPanel.tsx
AI-powered checklist generation with:
- Dynamic form inputs
- Real-time checklist generation
- Error handling and retry logic

#### CalendarSync.tsx
Google Calendar integration featuring:
- OAuth authentication flow
- Event importing from multiple time ranges
- New event creation with Google Meet links
- Bidirectional calendar synchronization

### State Management
- **React State**: Local component state for UI interactions
- **React Query**: Server state, caching, and synchronization
- **Custom Hooks**: Reusable state logic (planned for future)

## 🎨 Design System

### Color Themes
Each family member has a dedicated color theme:
- **Sarah**: Violet (`violet-500`, `violet-100/60`)
- **John**: Sky (`sky-500`, `sky-100/60`)
- **Emily**: Green (`green-500`, `green-100/60`)
- **Max**: Amber (`amber-500`, `amber-100/60`)

### Animations
- **Slide Transitions**: Smooth date navigation with directional awareness
- **Fade In/Scale**: Modal and popover entrances
- **Hover Effects**: Subtle transformations and color changes

### Layout
- **Responsive Grid**: CSS Grid for complex calendar layouts
- **Flexbox**: Component internal layouts
- **Resizable Sidebar**: Dynamic width adjustment (320px - 600px)

## 🔧 Configuration

### Environment Variables
Create a `.env.local` file:
```env
# Vite automatically loads these
VITE_API_URL=http://localhost:8000
```

### API Configuration
The frontend communicates with the Python backend via proxy configuration in `vite.config.ts`:

```typescript
server: {
  proxy: {
    '/api': 'http://127.0.0.1:8000'
  }
}
```

## 🧪 Development

### Available Scripts
- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run preview` - Preview production build
- `npm run lint` - Run ESLint
- `npm run type-check` - Run TypeScript compiler checks

### Development Server
The Vite development server includes:
- Hot Module Replacement (HMR)
- TypeScript compilation
- Tailwind CSS processing
- API proxying to backend
- Source maps

### Code Style
- **ESLint**: Configured for React and TypeScript
- **TypeScript**: Strict mode enabled
- **Prettier**: Code formatting (recommended)

## 🚦 API Integration

### Backend Communication
All API calls go through the `services/api.ts` module:

```typescript
// Example API usage
import { generateChecklist, getTodaysEvents } from '@/services/api';

// Generate AI checklist
const checklist = await generateChecklist({
  title: "Team Meeting",
  description: "Weekly standup",
  min_items: 3,
  max_items: 7
});

// Get today's calendar events
const events = await getTodaysEvents();
```

### Error Handling
- Global error interceptor in axios
- User-friendly error messages
- Retry mechanisms for failed requests
- Loading states throughout the UI

## 🎯 Future Enhancements

### Planned Features
- **Offline Support**: PWA capabilities with service workers
- **Push Notifications**: Reminders and event notifications
- **Custom Themes**: User-selectable color schemes
- **Advanced AI**: More sophisticated natural language processing
- **Mobile App**: React Native companion app
- **Team Collaboration**: Multi-family support
- **Calendar Templates**: Pre-built event types and templates
- **Analytics**: Usage insights and optimization suggestions

### Performance Optimizations
- **Code Splitting**: Route-based and component-based
- **Image Optimization**: WebP support and lazy loading
- **Bundle Analysis**: Regular bundle size monitoring
- **Caching Strategy**: Aggressive caching for static assets

## 📞 Support

### Troubleshooting

**Frontend won't start:**
1. Ensure Node.js 18+ is installed
2. Clear `node_modules` and reinstall: `rm -rf node_modules package-lock.json && npm install`
3. Check if port 3000 is available

**API calls failing:**
1. Ensure backend server is running on port 8000
2. Check proxy configuration in `vite.config.ts`
3. Verify CORS settings in backend

**Styling issues:**
1. Ensure Tailwind CSS is building correctly
2. Check for conflicting CSS rules
3. Verify custom styles in `index.css`

### Performance Tips
- Use browser dev tools to monitor network requests
- Check React DevTools for unnecessary re-renders
- Monitor bundle size with `npm run build`

---

Built with ❤️ using React, TypeScript, and Tailwind CSS