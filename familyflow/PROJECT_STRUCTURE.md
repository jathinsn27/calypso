# 🏗️ FamilyFlow Project Structure

Complete overview of the refactored FamilyFlow codebase with clear frontend/backend separation.

## 📁 **Root Directory Structure**

```
familyflow/
├── 📁 app/                          # ⚛️ Next.js Frontend Application
├── 📁 components/                   # React Components
├── 📁 backend/                      # 🐍 Python Backend Engine
├── 📁 frontend/                     # TypeScript Type Definitions
├── 📁 configs/                      # Family Configuration Files
├── 📁 docs/                         # Documentation
├── 📄 package.json                  # Frontend Dependencies
├── 📄 README.md                     # Main Project README
├── 📄 README_REFACTORED.md          # Architecture Documentation
├── 📄 PROJECT_STRUCTURE.md          # This File
└── 📄 .gitignore                    # Git Ignore Rules
```

## ⚛️ **Frontend Structure (`app/` + `components/`)**

### **Next.js App Directory (`app/`)**
```
app/
├── 📄 page.tsx                      # 🎯 MAIN ENTRY POINT
│   # - Setup Wizard First (Default View)
│   # - Navigation to other views
│   # - Family configuration management
├── 📄 layout.tsx                    # Root layout with fonts
└── 📄 globals.css                   # Global styles and Tailwind
```

### **React Components (`components/`)**
```
components/
├── 📄 SetupWizard.tsx               # 🏠 MAIN ENTRY POINT
│   # - Step 1: Parent 1 Setup
│   # - Step 2: Parent 2 Setup
│   # - Step 3: Children & Activities
│   # - Step 4: Review & Save
├── 📄 FamilyDashboard.tsx           # 📊 Family Overview Dashboard
├── 📄 ChildInterface.tsx            # 👶 Child Communication
├── 📄 ParentInterface.tsx           # 👨‍💼 Parent Management
├── 📄 CoordinatorView.tsx           # 🎯 Coordination Management
└── 📄 ScenarioTester.tsx            # 🧪 Progressive Development Testing
```

### **TypeScript Types (`frontend/types/`)**
```
frontend/types/
├── 📄 __init__.ts                   # Type exports
├── 📄 family.ts                     # Family data types
├── 📄 scenarios.ts                  # Scenario types
├── 📄 coordination.ts               # Coordination types
└── 📄 ui.ts                         # UI component types
```

## 🐍 **Backend Structure (`backend/`)**

### **Main Package (`backend/familyflow/`)**
```
backend/familyflow/
├── 📄 __init__.py                   # Package initialization
├── 📄 cli.py                        # Command-line interface
├── 📁 models/                       # Data models and schemas
├── 📁 core/                         # Business logic engines
└── 📁 config/                       # Configuration management
```

### **Data Models (`backend/familyflow/models/`)**
```
models/
├── 📄 __init__.py                   # Model exports
├── 📄 family.py                     # Family, Parent, Child, Activity
├── 📄 scenarios.py                  # Scenario definitions
└── 📄 coordination.py               # Coordination models
```

### **Core Logic (`backend/familyflow/core/`)**
```
core/
├── 📄 __init__.py                   # Core exports
├── 📄 coordinator.py                # Family coordination engine
├── 📄 scenario_engine.py            # Scenario execution engine
└── 📄 optimizer.py                  # Pickup optimization logic
```

### **Configuration (`backend/familyflow/config/`)**
```
config/
├── 📄 __init__.py                   # Config exports
└── 📄 family_config.py              # Family configuration manager
```

### **Package Files (`backend/`)**
```
backend/
├── 📄 setup.py                      # Python package setup
├── 📄 requirements.txt              # Python dependencies
└── 📄 README.md                     # Backend documentation
```

## 🔄 **Data Flow Architecture**

### **1. Setup Wizard Flow (Main Entry Point)**
```
User Opens App → Setup Wizard (Default) → Family Configuration → Save to localStorage → Navigate to Dashboard
```

### **2. Application Flow**
```
Setup Wizard → Family Dashboard → Other Views (Child, Parent, Coordinator, Scenarios)
```

### **3. Backend Integration Flow**
```
Frontend Request → Backend Processing → Data Validation → Business Logic → Response
```

## 🎯 **Key Architectural Decisions**

### **1. Setup Wizard First**
- **Primary Entry Point**: All users start with family setup
- **No Bypass**: Must complete setup before accessing other features
- **Progressive Configuration**: Step-by-step family setup process
- **Data Persistence**: Configuration saved to localStorage

### **2. Frontend/Backend Separation**
- **Frontend**: Pure UI components, no business logic
- **Backend**: Pure business logic, no UI dependencies
- **Data Models**: Shared between frontend and backend
- **API Ready**: Backend designed for future REST API

### **3. Component Architecture**
- **Single Responsibility**: Each component has one clear purpose
- **Reusable**: Components can be used across different views
- **Type Safe**: Strong TypeScript interfaces for all data
- **State Management**: React hooks for local state

### **4. Progressive Development**
- **Week 1-2**: Basic coordination (single activity cancellation)
- **Week 3-4**: Moderate complexity (multiple children)
- **Week 5-6**: Advanced scenarios (crisis management)

## 🚀 **Development Workflow**

### **Frontend Development**
```bash
cd familyflow
npm install
npm run dev
# Open http://localhost:3000
# Setup Wizard is the main entry point
```

### **Backend Development**
```bash
cd familyflow/backend
pip install -r requirements.txt
pip install -e .
familyflow demo
```

### **Full Stack Development**
```bash
# Terminal 1: Frontend
cd familyflow
npm run dev

# Terminal 2: Backend
cd familyflow/backend
familyflow demo
```

## 📊 **File Dependencies**

### **Frontend Dependencies**
```
app/page.tsx
├── components/SetupWizard.tsx
├── components/FamilyDashboard.tsx
├── components/ChildInterface.tsx
├── components/ParentInterface.tsx
├── components/CoordinatorView.tsx
└── components/ScenarioTester.tsx

components/*.tsx
├── frontend/types/*.ts
└── app/globals.css
```

### **Backend Dependencies**
```
familyflow/cli.py
├── familyflow/core/coordinator.py
├── familyflow/core/scenario_engine.py
├── familyflow/config/family_config.py
└── familyflow/models/*.py

familyflow/core/*.py
└── familyflow/models/*.py
```

## 🔧 **Configuration Management**

### **Family Configuration**
- **Format**: YAML or JSON
- **Storage**: File system (backend) + localStorage (frontend)
- **Validation**: Backend data model validation
- **Persistence**: Automatic saving and loading

### **Environment Configuration**
- **Frontend**: Next.js environment variables
- **Backend**: Python environment variables
- **Development**: Local configuration files
- **Production**: Environment-specific settings

## 🧪 **Testing Strategy**

### **Frontend Testing**
- **Component Testing**: Individual React components
- **Integration Testing**: Component interactions
- **E2E Testing**: Complete user workflows
- **Type Testing**: TypeScript compilation

### **Backend Testing**
- **Unit Testing**: Individual functions and classes
- **Integration Testing**: Module interactions
- **Scenario Testing**: Progressive development scenarios
- **CLI Testing**: Command-line interface

## 📚 **Documentation Structure**

### **User Documentation**
- **README.md**: Quick start and overview
- **Setup Guide**: Step-by-step family configuration
- **User Manual**: Feature explanations and usage

### **Developer Documentation**
- **README_REFACTORED.md**: Detailed architecture
- **PROJECT_STRUCTURE.md**: This file
- **Backend README**: Python backend documentation
- **API Reference**: Future API endpoints

### **Code Documentation**
- **Inline Comments**: Function and class explanations
- **Type Definitions**: TypeScript interface documentation
- **Docstrings**: Python function documentation
- **Examples**: Usage examples and demos

## 🎯 **Key Benefits of This Structure**

### **1. Maintainability**
- **Clear Separation**: Frontend and backend are completely separate
- **Modular Design**: Each component has a single responsibility
- **Type Safety**: Strong typing prevents runtime errors
- **Documentation**: Comprehensive documentation for all components

### **2. Scalability**
- **API Ready**: Backend designed for future REST API
- **Component Reuse**: Components can be reused across views
- **Extensible**: Easy to add new features and scenarios
- **Performance**: Optimized for production deployment

### **3. Developer Experience**
- **Clear Workflow**: Setup wizard first, then other features
- **Easy Navigation**: Clear project structure and file organization
- **Testing Ready**: Architecture supports comprehensive testing
- **Documentation**: Everything is well-documented

### **4. User Experience**
- **Setup First**: Users must configure family before using features
- **Progressive Complexity**: Features build from simple to complex
- **Intuitive Navigation**: Clear navigation between different views
- **Responsive Design**: Works on all device sizes

## 🚀 **Next Steps**

### **Immediate Improvements**
- [ ] Add comprehensive unit tests
- [ ] Implement error logging and monitoring
- [ ] Add performance metrics
- [ ] Create deployment scripts

### **Feature Enhancements**
- [ ] Real-time coordination updates
- [ ] AI-powered optimization
- [ ] Mobile app development
- [ ] Integration with calendar systems

### **Scalability Improvements**
- [ ] Database integration
- [ ] User authentication
- [ ] Multi-family support
- [ ] API rate limiting

---

**🏗️ This project structure provides a solid foundation for building and extending FamilyFlow with clean, maintainable, and scalable code.**
