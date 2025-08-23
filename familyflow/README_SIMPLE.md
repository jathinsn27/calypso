# FamilyFlow - Parent-to-Parent Pickup Coordination System

A streamlined AI-powered system for coordinating child pickups between parents using CrewAI and Google Gemini.

## 🎯 Focus: Parent-Only Coordination

This system focuses exclusively on coordinating pickups between two parents - no external contacts, no complex networks. Just smart, efficient coordination between Mom and Dad.

## 🚀 Quick Start (5 Minutes)

### 1. Install Dependencies
```bash
# Create virtual environment
python -m venv familyflow-env
source familyflow-env/bin/activate  # Windows: familyflow-env\Scripts\activate

# Install packages
pip install -r requirements.txt
```

### 2. Set API Key
Create `.env` file:
```bash
GEMINI_API_KEY=your_gemini_api_key_here
```

Get your free API key at: https://makersuite.google.com/app/apikey

### 3. Setup Your Family
```bash
python simple_setup_wizard.py
```

Follow the interactive prompts:
- Enter parent names and work schedules
- Add your children and their activities
- Save your family configuration

### 4. Run Scenarios
```bash
# Interactive mode
python scenario_runner.py

# Or use demo family
python scenario_runner.py --demo
```

## 📋 Progressive Scenarios

### Scenario 1: Single Activity Cancellation (Week 1-2)
**Goal**: Basic coordination when one activity is cancelled

**Example**:
- Emma's soccer practice cancelled at 4pm
- Sarah works until 5pm (unavailable)
- Mike has flexible schedule (available)
- **Result**: Mike picks up Emma at 4pm

```bash
python scenario_runner.py --demo --scenario 1
```

### Scenario 2: Multiple Children Coordination (Week 3-4)
**Goal**: Optimize pickups for multiple children

**Example**:
- Emma needs pickup at 4pm (soccer cancelled)
- Jake needs pickup at 4:30pm (swimming)
- Both parents coordinate to handle overlapping times
- **Result**: Optimized parent assignments

```bash
python scenario_runner.py --demo --scenario 2
```

### Scenario 3: Crisis Management (Week 5-6)
**Goal**: Handle parent unavailability crisis

**Example**:
- Sarah stuck in meeting until 7pm
- Mike's car broke down
- Both children need pickup
- **Result**: Creative solutions (taxi, leave early, reschedule)

```bash
python scenario_runner.py --demo --scenario 3
```

## 👨‍👩‍👧‍👦 Family Configuration Examples

### Basic Family (2 parents, 1 child)
```yaml
family_id: sarah_mike_family
parents:
  - name: Sarah
    work_schedule: 9-5_weekdays
    pickup_preference: after_work
  - name: Mike
    work_schedule: flexible
    pickup_preference: anytime
children:
  - name: Emma
    age: 8
    activities:
      - name: soccer
        day: tuesday
        time: 16:00-17:00
        location: Community Park
```

### Busy Family (2 parents, 3 children)
```yaml
family_id: busy_family
parents:
  - name: Sarah
    work_schedule: 9-5_weekdays
    pickup_preference: after_work
  - name: Mike
    work_schedule: work_from_home
    pickup_preference: anytime
children:
  - name: Emma
    age: 10
    activities: [soccer, piano, tutoring]
  - name: Jake
    age: 8
    activities: [basketball, art]
  - name: Sophie
    age: 5
    activities: [dance, swimming]
```

## 🏗️ System Architecture

```
familyflow/
├── simple_setup_wizard.py     # Interactive family setup
├── parent_coordinator.py      # Core coordination logic
├── scenarios.py              # Scenario implementations
├── scenario_runner.py        # Test runner
├── configs/                  # Family configurations (YAML)
│   ├── demo_family.yaml
│   └── your_family.yaml
└── .env                     # API keys
```

## 🤖 How It Works

1. **Family Setup**: Configure your family's unique situation
2. **Activity Monitoring**: System tracks children's activities
3. **Change Detection**: Identifies cancellations or schedule changes
4. **Parent Analysis**: Evaluates each parent's availability
5. **Smart Coordination**: AI determines optimal pickup assignments
6. **Clear Communication**: Generates messages for both parents

## 📊 Features by Scenario

| Feature | Scenario 1 | Scenario 2 | Scenario 3 |
|---------|-----------|-----------|-----------|
| Single child coordination | ✅ | ✅ | ✅ |
| Multi-child optimization | ❌ | ✅ | ✅ |
| Travel time consideration | ✅ | ✅ | ✅ |
| Parent preference respect | ✅ | ✅ | ⚠️ |
| Crisis resolution | ❌ | ❌ | ✅ |
| Alternative solutions | ❌ | ✅ | ✅ |

## 🎮 Interactive Commands

### Setup Wizard
```bash
# Create new family
python simple_setup_wizard.py

# Options:
1. Setup your family (custom)
2. Use demo family (quick test)
```

### Scenario Runner
```bash
# Interactive mode (choose family and scenario)
python scenario_runner.py

# Run specific scenario with config
python scenario_runner.py --config configs/my_family.yaml --scenario 1

# Run all scenarios
python scenario_runner.py --config configs/my_family.yaml --all

# Quick demo
python scenario_runner.py --demo --all
```

## 📈 Development Roadmap

### ✅ Phase 1: Foundation (Complete)
- Interactive family setup wizard
- Basic parent-to-parent coordination
- Single activity cancellation handling

### 🚧 Phase 2: Multi-Child (In Progress)
- Multiple children coordination
- Overlapping activity optimization
- Travel time calculations

### 📋 Phase 3: Crisis Management (Planned)
- Parent unavailability handling
- Emergency protocols
- Alternative solutions

## 🔧 Configuration Options

### Parent Work Schedules
- `9-5_weekdays`: Standard office hours
- `flexible`: Variable schedule
- `work_from_home`: Remote work
- `custom`: Define your own

### Pickup Preferences
- `after_work`: Only after work hours
- `anytime`: Flexible availability
- `limited`: Restricted availability

### Activity Types
- Sports: soccer, basketball, swimming
- Arts: piano, dance, art
- Academic: tutoring, chess, robotics

## 📝 Example Output

```
🔄 Coordinating pickup for Emma
   Activity: soccer (cancelled due to weather)
   Time: 16:00 on tuesday

✅ Coordination Complete:
   • Assigned Parent: Mike
   • Reasoning: Flexible schedule allows pickup

📱 Parent Messages:
   Sarah: No action needed, Emma's soccer cancelled. Mike will pick up at 16:00.
   Mike: You will pick up Emma at 16:00. Soccer was cancelled due to weather.
```

## 🐛 Troubleshooting

### Missing API Key
```
❌ GEMINI_API_KEY not found in environment
```
**Solution**: Add key to `.env` file

### No Family Configuration
```
❌ No family configurations found!
```
**Solution**: Run `python simple_setup_wizard.py`

### Import Errors
```
ModuleNotFoundError: No module named 'crewai'
```
**Solution**: Install dependencies: `pip install -r requirements.txt`

## 🤝 Contributing

1. Start with your own family configuration
2. Test all three scenarios
3. Report issues or suggest improvements
4. Share your scenario ideas

## 📄 License

MIT License - Use freely for your family coordination needs!

## 🙏 Acknowledgments

- Built with [CrewAI](https://www.crewai.com/) for agent orchestration
- Powered by [Google Gemini](https://ai.google.dev/) for intelligent reasoning
- Inspired by real parent coordination challenges

---

**Start with Scenario 1** → Master basic coordination → Progress to complex scenarios

**Questions?** Run `python scenario_runner.py --help` for all options.