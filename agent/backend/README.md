# 🐍 FamilyFlow Backend

The Python backend engine for FamilyFlow, providing family coordination logic, scenario testing, and configuration management.

## 🏗️ **Architecture**

```
backend/
├── familyflow/             # Main package
│   ├── __init__.py         # Package initialization
│   ├── cli.py              # Command-line interface
│   ├── models/             # Data models and schemas
│   │   ├── __init__.py     # Model exports
│   │   ├── family.py       # Family, Parent, Child, Activity
│   │   ├── scenarios.py    # Scenario definitions
│   │   └── coordination.py # Coordination models
│   ├── core/               # Business logic engines
│   │   ├── __init__.py     # Core exports
│   │   ├── coordinator.py  # Family coordination engine
│   │   └── scenario_engine.py # Scenario execution
│   └── config/             # Configuration management
│       ├── __init__.py     # Config exports
│       └── family_config.py # Family config manager
├── setup.py                # Package setup
└── requirements.txt        # Dependencies
```

## 🚀 **Quick Start**

### **Installation**

```bash
cd familyflow/backend

# Install dependencies
pip install -r requirements.txt

# Install package in development mode
pip install -e .
```

### **Basic Usage**

```bash
# Run full demonstration
familyflow demo

# Run specific components
familyflow coordination
familyflow scenarios
familyflow config
```

## 🎯 **Core Components**

### **1. Family Models (`models/family.py`)**

Clean data structures for family members and activities:

```python
from familyflow.models.family import Family, Parent, Child, Activity

# Create a parent
parent = Parent(
    name="Sarah",
    work_schedule=WorkSchedule.STANDARD_9_5,
    pickup_preference=PickupPreference.AFTER_WORK,
    work_location="Downtown Office"
)

# Create a child with activities
child = Child(
    name="Emma",
    age=10,
    activities=[
        Activity(
            name="Soccer",
            day="Tuesday",
            time="16:00-17:00",
            location="Community Park"
        )
    ]
)
```

### **2. Coordination Engine (`core/coordinator.py`)**

Handles parent-to-parent coordination:

```python
from familyflow.core import FamilyCoordinator

coordinator = FamilyCoordinator(family)

# Create pickup request
request = coordinator.create_pickup_request(
    child_name="Emma",
    activity_name="Soccer",
    pickup_time="16:00",
    pickup_day="Tuesday",
    location="Community Park",
    reason="cancelled due to weather"
)

# Get optimal pickup assignment
parent, reasoning = coordinator.get_optimal_pickup_assignment(
    child_name="Emma",
    activity_name="Soccer",
    pickup_time="16:00",
    pickup_day="Tuesday"
)
```

### **3. Scenario Engine (`core/scenario_engine.py`)**

Executes progressive development scenarios:

```python
from familyflow.core import ScenarioEngine

engine = ScenarioEngine(family)

# Create progressive scenarios
scenarios = engine.create_progressive_scenarios()

# Execute single scenario
result = engine.execute_scenario(scenarios[0])

# Run all scenarios
all_results = engine.run_all_scenarios()
```

### **4. Configuration Management (`config/family_config.py`)**

Manages family configuration files:

```python
from familyflow.config import FamilyConfigManager

config_manager = FamilyConfigManager()

# Save family configuration
config_manager.save_family_config(family, "yaml")

# Load family configuration
loaded_family = config_manager.load_family_config("family_id")

# List available configurations
configs = config_manager.list_family_configs()
```

## 🧪 **Testing & Development**

### **Running Tests**

```bash
# Install test dependencies
pip install -e .[dev]

# Run tests
pytest

# Run with coverage
pytest --cov=familyflow
```

### **Code Quality**

```bash
# Format code
black familyflow/

# Lint code
flake8 familyflow/

# Type checking
mypy familyflow/
```

### **Development Mode**

```bash
# Install in development mode
pip install -e .

# Run CLI directly
python -m familyflow.cli demo
```

## 📊 **Data Models**

### **Family Structure**

```python
@dataclass
class Family:
    family_id: str
    family_name: str
    parents: List[Parent]          # Exactly 2 parents
    children: List[Child]          # At least 1 child
    setup_date: datetime
    preferences: Dict[str, Any]
```

### **Parent Model**

```python
@dataclass
class Parent:
    name: str
    work_schedule: WorkSchedule    # Enum: STANDARD_9_5, FLEXIBLE, etc.
    pickup_preference: PickupPreference  # Enum: ANYTIME, AFTER_WORK, etc.
    work_location: str
    availability_score: int        # Calculated 1-10 score
```

### **Child Model**

```python
@dataclass
class Child:
    name: str
    age: int                       # 3-18 years
    activities: List[Activity]     # Up to 3 activities
    preferred_pickup_parent: Optional[str]
    special_needs: Optional[str]
    emergency_contact: str
```

### **Activity Model**

```python
@dataclass
class Activity:
    name: str
    day: str                       # Day of week
    time: str                      # Time range
    location: str
    duration: str
    cancellation_probability: float  # 0.0-1.0
    emergency_contact: str
```

## 🔄 **Coordination Flow**

### **1. Request Creation**
```python
request = coordinator.create_pickup_request(
    child_name="Emma",
    activity_name="Soccer",
    pickup_time="16:00",
    pickup_day="Tuesday",
    location="Community Park",
    reason="cancelled due to weather",
    urgency="medium"
)
```

### **2. Optimal Assignment**
```python
assigned_parent, reasoning = coordinator.get_optimal_pickup_assignment(
    child_name="Emma",
    activity_name="Soccer",
    pickup_time="16:00",
    pickup_day="Tuesday"
)
```

### **3. Request Processing**
```python
result = coordinator.process_coordination_request(
    request_id=request.request_id,
    assigned_parent=assigned_parent,
    reasoning=reasoning,
    messages={
        assigned_parent: "I'll pick up Emma from Soccer.",
        "Coordinator": "Pickup assigned successfully."
    }
)
```

## 🧪 **Scenario Testing**

### **Progressive Development**

1. **Week 1-2: Single Activity Cancellation**
   - Basic coordination between parents
   - Simple pickup assignment
   - Weather cancellation simulation

2. **Week 3-4: Multiple Children**
   - Complex optimization
   - Overlapping schedules
   - Route planning

3. **Week 5-6: Crisis Management**
   - Emergency coordination
   - Parent unavailability
   - Backup strategies

### **Running Scenarios**

```bash
# Run all scenarios
familyflow scenarios

# Run specific scenario
python -c "
from familyflow.core import ScenarioEngine
from familyflow.models.family import create_sample_family

family = create_sample_family()
engine = ScenarioEngine(family)
results = engine.run_all_scenarios()
print(f'Executed {len(results)} scenarios')
"
```

## ⚙️ **Configuration**

### **Environment Variables**

```bash
# Optional: AI/ML capabilities
export OPENAI_API_KEY="your-api-key"
export GEMINI_API_KEY="your-api-key"

# Optional: Database connection
export DATABASE_URL="postgresql://user:pass@localhost/familyflow"
```

### **Family Configuration Files**

The system supports both YAML and JSON formats:

```yaml
# family_config.yaml
family_id: "sarah_mike_family"
family_name: "The Sarah & Mike Family"
parents:
  - name: "Sarah"
    work_schedule: "9-5_weekdays"
    pickup_preference: "after_work"
    work_location: "Downtown Office"
  - name: "Mike"
    work_schedule: "flexible"
    pickup_preference: "anytime"
    work_location: "Home Office"
children:
  - name: "Emma"
    age: 10
    activities:
      - name: "Soccer"
        day: "Tuesday"
        time: "16:00-17:00"
        location: "Community Park"
```

## 🚀 **API Development**

### **Future REST API**

The backend is designed to support a REST API using FastAPI:

```python
# Future implementation
from fastapi import FastAPI
from familyflow.core import FamilyCoordinator

app = FastAPI()

@app.post("/coordination/request")
async def create_coordination_request(request_data: dict):
    coordinator = FamilyCoordinator(family)
    return coordinator.create_pickup_request(**request_data)

@app.get("/family/{family_id}/status")
async def get_family_status(family_id: str):
    coordinator = FamilyCoordinator(family)
    return coordinator.get_family_status()
```

## 🔧 **Customization**

### **Adding New Scenarios**

```python
from familyflow.models.scenarios import Scenario, ScenarioSetup, ScenarioType

custom_scenario = Scenario(
    name="Custom Emergency",
    description="Custom emergency coordination scenario",
    complexity=ScenarioComplexity.COMPLEX,
    week="7-8",
    setup=ScenarioSetup(
        scenario_type=ScenarioType.CRISIS_MANAGEMENT,
        crisis_type="custom_emergency"
    )
)
```

### **Extending Models**

```python
from familyflow.models.family import Parent

class ExtendedParent(Parent):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.emergency_contact = kwargs.get('emergency_contact', '911')
    
    def is_available_for_pickup(self, time: str, day: str) -> bool:
        # Custom availability logic
        return super().is_available_for_pickup(time, day)
```

## 📚 **API Reference**

### **FamilyCoordinator**

- `create_pickup_request()` - Create coordination request
- `get_optimal_pickup_assignment()` - Determine best parent
- `process_coordination_request()` - Process and assign pickup
- `get_family_status()` - Get family coordination status
- `get_coordination_history()` - Get coordination history

### **ScenarioEngine**

- `create_progressive_scenarios()` - Create week 1-6 scenarios
- `execute_scenario()` - Execute single scenario
- `run_all_scenarios()` - Run all scenarios sequentially
- `get_scenario_summary()` - Get execution summary

### **FamilyConfigManager**

- `save_family_config()` - Save configuration to file
- `load_family_config()` - Load configuration from file
- `list_family_configs()` - List available configurations
- `delete_family_config()` - Remove configuration file

## 🤝 **Contributing**

1. **Follow the architecture** - Keep concerns separated
2. **Add tests** - Ensure new features are tested
3. **Update documentation** - Keep READMEs current
4. **Use type hints** - Maintain type safety
5. **Follow PEP 8** - Maintain code style

## 📄 **License**

MIT License - see LICENSE file for details.

---

**🐍 FamilyFlow Backend: Powering intelligent family coordination with clean Python architecture!**
