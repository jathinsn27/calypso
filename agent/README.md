# 🏠 FamilyFlow - Family Coordination System

A modern web application for intelligent family logistics coordination, built with a clean frontend/backend architecture.

## 🏗️ **Project Structure**

```
agent/                      # 🤖 AI Agent System (flattened structure)
├── app/                    # ⚛️ Next.js Frontend Application
│   ├── page.tsx           # Main entry point (Setup Wizard First)
│   ├── layout.tsx         # Root layout
│   └── globals.css        # Global styles
├── components/             # React Components
│   ├── SetupWizard.tsx    # 🎯 MAIN ENTRY POINT - Family Setup
│   ├── FamilyDashboard.tsx # Family overview dashboard
│   ├── ChildInterface.tsx # Child communication interface
│   ├── ParentInterface.tsx # Parent management interface
│   ├── CoordinatorView.tsx # Coordination management
│   └── ScenarioTester.tsx # Progressive development testing
├── backend/                # 🐍 Python Backend Engine
│   ├── familyflow/         # Backend package
│   │   ├── cli.py         # Command-line interface
│   │   ├── models/        # Data models and schemas
│   │   ├── core/          # Business logic engines
│   │   └── config/        # Configuration management
│   ├── setup.py           # Backend package setup
│   └── requirements.txt   # Python dependencies
├── lib/                    # TypeScript agent implementations
│   ├── agents/            # Individual agent classes
│   └── communication/     # Agent communication protocols
├── convex/                 # Database schema and operations
├── agents.py              # Core Python agent implementations
├── coordinator.py         # Main coordination logic
├── gemini_agents.py       # AI-powered agents using Gemini
├── scenarios.py           # Testing scenarios
├── main.py               # Entry point for agent system
├── frontend/              # TypeScript type definitions
│   └── types/             # Frontend type interfaces
└── README_REFACTORED.md   # Detailed architecture documentation
```

## 🎯 **Key Features**

### **🏠 Setup Wizard (Main Entry Point)**
- **Step 1**: Parent 1 Configuration (name, work schedule, pickup preferences)
- **Step 2**: Parent 2 Configuration (name, work schedule, pickup preferences)
- **Step 3**: Children & Activities Setup (names, ages, activities, special needs)
- **Step 4**: Review & Save Configuration

### **📊 Family Dashboard**
- Family member overview
- Activity schedules
- Quick coordination actions
- Recent events and updates

### **🧪 Progressive Development Scenarios**
- **Week 1-2**: Single Activity Cancellation (Basic)
- **Week 3-4**: Multiple Children Coordination (Moderate)
- **Week 5-6**: Crisis Management (Complex)

## 🚀 **Getting Started**

### **Frontend Development (Next.js)**
```bash
cd agent

# Install dependencies
npm install

# Start development server
npm run dev

# Build for production
npm run build

# Start production server
npm start
```

### **Backend Development (Python)**
```bash
cd agent/backend

# Install dependencies
pip install -r requirements.txt

# Install backend package in development mode
pip install -e .

# Run CLI demo
familyflow demo

# Run specific demos
familyflow coordination
familyflow scenarios
familyflow config
```

### **Full Stack Development**
```bash
# Terminal 1: Frontend
cd agent
npm run dev

# Terminal 2: Backend
cd agent/backend
familyflow demo
```

## 🌐 **Access the Application**

1. **Start the frontend**: `npm run dev`
2. **Open browser**: Navigate to [http://localhost:3000](http://localhost:3000)
3. **Setup Wizard**: Complete family configuration (main entry point)
4. **Access Features**: Dashboard, coordination, scenarios, etc.

## 🏛️ **Architecture Overview**

### **Frontend (Next.js + TypeScript)**
- **Setup Wizard First**: Main entry point for all users
- **Component-based**: Modular React components
- **Type-safe**: Strong TypeScript interfaces
- **Responsive**: Tailwind CSS for modern UI

### **Backend (Python)**
- **Clean Architecture**: Separated concerns and responsibilities
- **Data Models**: Validated family and coordination structures
- **Core Engines**: Coordination and scenario execution
- **Configuration**: YAML/JSON family configuration management

### **Data Flow**
1. **Setup Wizard** → Family configuration
2. **Configuration** → Backend processing
3. **Coordination** → Parent-to-parent communication
4. **Scenarios** → Progressive development testing

## 🔧 **Technology Stack**

### **Frontend**
- **Next.js 15** - React framework
- **TypeScript** - Type safety
- **Tailwind CSS** - Styling
- **React Hooks** - State management

### **Backend**
- **Python 3.9+** - Backend engine
- **Pydantic** - Data validation
- **PyYAML** - Configuration files
- **FastAPI** - Future API endpoints

## 📚 **Documentation**

- **Main README**: This file - quick start and overview
- **Architecture README**: `README_REFACTORED.md` - detailed technical documentation
- **Backend Docs**: `backend/README.md` - Python backend documentation
- **API Reference**: `docs/api.md` - API endpoints and usage

## 🎯 **Development Workflow**

1. **Setup First**: Always start with family configuration
2. **Progressive Testing**: Build complexity through scenarios
3. **Real-time Coordination**: Test parent-to-parent communication
4. **Iterative Improvement**: Refine based on family needs

## 🚀 **Deployment**

### **Frontend (Vercel/Netlify)**
```bash
npm run build
# Deploy dist/ folder to your hosting platform
```

### **Backend (Docker/Python)**
```bash
cd backend
pip install -r requirements.txt
python -m familyflow.cli demo
```

## 🤝 **Contributing**

1. **Fork** the repository
2. **Create** a feature branch
3. **Follow** the established architecture
4. **Test** with progressive scenarios
5. **Submit** a pull request

## 📄 **License**

MIT License - see LICENSE file for details.

---

**🏠 FamilyFlow: Making family coordination simple, intelligent, and efficient!**
