"""Interactive family setup wizard for FamilyFlow"""

import os
import yaml
import json
from typing import Dict, List, Any, Optional
from datetime import time
from rich.console import Console
from rich.prompt import Prompt, IntPrompt, Confirm
from rich.table import Table
from rich.panel import Panel
from rich import print as rprint

from family_config import (
    FamilyConfiguration, ParentConfig, ChildConfig, BackupContact,
    DaySchedule, ActivitySchedule, WorkScheduleType, AvailabilityLevel,
    ActivityComplexity, ACTIVITY_TEMPLATES, FAMILY_PRESETS,
    FamilyConfigManager
)

console = Console()

class FamilySetupWizard:
    """Interactive wizard for setting up family configuration"""
    
    def __init__(self):
        self.config_manager = FamilyConfigManager()
        self.family_config = None
        
    def run(self) -> FamilyConfiguration:
        """Run the complete setup wizard"""
        console.clear()
        self._show_welcome()
        
        # Choose setup method
        setup_method = self._choose_setup_method()
        
        if setup_method == "preset":
            self.family_config = self._setup_from_preset()
        elif setup_method == "custom":
            self.family_config = self._custom_setup()
        else:  # guided
            self.family_config = self._guided_setup()
        
        # Review and confirm
        self._review_configuration()
        
        # Save configuration
        self._save_configuration()
        
        return self.family_config
    
    def _show_welcome(self):
        """Display welcome message"""
        welcome_text = """
        [bold cyan]Welcome to FamilyFlow Setup Wizard[/bold cyan]
        
        This wizard will help you configure your family's logistics coordination system.
        We'll set up:
        • Parent work schedules and availability
        • Children and their activities
        • Backup contacts (optional)
        • Communication preferences
        
        The setup takes about 5-10 minutes.
        """
        
        console.print(Panel(welcome_text, title="FamilyFlow", border_style="cyan"))
    
    def _choose_setup_method(self) -> str:
        """Let user choose setup method"""
        console.print("\n[bold]How would you like to set up your family?[/bold]\n")
        console.print("1. [green]Quick Setup[/green] - Use a preset configuration")
        console.print("2. [yellow]Custom Setup[/yellow] - Build from scratch")
        console.print("3. [cyan]Guided Setup[/cyan] - Step-by-step with AI assistance")
        
        choice = Prompt.ask("\nChoose option", choices=["1", "2", "3"], default="3")
        
        return {"1": "preset", "2": "custom", "3": "guided"}[choice]
    
    def _setup_from_preset(self) -> FamilyConfiguration:
        """Setup using a preset configuration"""
        console.print("\n[bold]Available Presets:[/bold]\n")
        
        # Display preset options
        table = Table(title="Family Presets")
        table.add_column("Option", style="cyan")
        table.add_column("Description")
        table.add_column("Complexity")
        
        for i, (key, preset) in enumerate(FAMILY_PRESETS.items(), 1):
            table.add_row(
                str(i),
                preset["description"],
                preset["complexity"]
            )
        
        console.print(table)
        
        # Choose preset
        choice = IntPrompt.ask("\nSelect preset", default=1)
        preset_key = list(FAMILY_PRESETS.keys())[choice - 1]
        
        # Get family name
        family_name = Prompt.ask("\nEnter your family name", default="MyFamily")
        
        # Create from preset
        config = self.config_manager.create_from_preset(preset_key, family_name)
        
        # Allow customization
        if Confirm.ask("\nWould you like to customize names and details?"):
            config = self._customize_preset(config)
        
        return config
    
    def _custom_setup(self) -> FamilyConfiguration:
        """Complete custom setup from scratch"""
        console.print("\n[bold cyan]Custom Family Setup[/bold cyan]\n")
        
        # Basic information
        family_name = Prompt.ask("Family name")
        family_id = family_name.lower().replace(" ", "_")
        
        # Setup parents
        console.print("\n[bold]Parent Setup[/bold]")
        parents = self._setup_parents()
        
        # Setup children
        console.print("\n[bold]Children Setup[/bold]")
        children = self._setup_children()
        
        # Setup backup contacts
        backup_contacts = []
        if Confirm.ask("\nDo you have backup contacts (grandparents, friends)?"):
            backup_contacts = self._setup_backup_contacts()
        
        # Home address
        home_address = Prompt.ask("\nHome address (optional)", default="")
        
        # Preferences
        preferences = self._setup_preferences()
        
        return FamilyConfiguration(
            family_id=family_id,
            family_name=family_name,
            parents=parents,
            children=children,
            backup_contacts=backup_contacts,
            home_address=home_address if home_address else None,
            preferences=preferences
        )
    
    def _guided_setup(self) -> FamilyConfiguration:
        """AI-guided setup with recommendations"""
        console.print("\n[bold cyan]AI-Guided Family Setup[/bold cyan]\n")
        console.print("I'll help you set up your family configuration with personalized recommendations.\n")
        
        # Start with family size to recommend approach
        family_name = Prompt.ask("What's your family name?")
        parent_count = IntPrompt.ask("How many parents/guardians?", default=2)
        child_count = IntPrompt.ask("How many children?", default=1)
        
        # AI recommendation based on size
        if parent_count == 2 and child_count <= 2:
            console.print("\n[green]Recommended: Basic family setup with standard coordination[/green]")
            complexity = "basic"
        elif parent_count == 2 and child_count <= 4:
            console.print("\n[yellow]Recommended: Moderate setup with activity optimization[/yellow]")
            complexity = "moderate"
        else:
            console.print("\n[red]Recommended: Advanced setup with full AI coordination[/red]")
            complexity = "complex"
        
        # Build configuration step by step
        parents = []
        for i in range(parent_count):
            console.print(f"\n[bold]Setting up Parent {i+1}[/bold]")
            parent = self._guided_parent_setup(i)
            parents.append(parent)
        
        children = []
        for i in range(child_count):
            console.print(f"\n[bold]Setting up Child {i+1}[/bold]")
            child = self._guided_child_setup(i)
            children.append(child)
        
        # Backup contacts
        backup_contacts = []
        if complexity != "basic":
            if Confirm.ask("\nDo you need backup pickup support?"):
                backup_contacts = self._setup_backup_contacts()
        
        # Create configuration
        config = FamilyConfiguration(
            family_id=family_name.lower().replace(" ", "_"),
            family_name=family_name,
            parents=parents,
            children=children,
            backup_contacts=backup_contacts,
            preferences=self._get_ai_recommended_preferences(complexity)
        )
        
        return config
    
    def _setup_parents(self) -> List[ParentConfig]:
        """Setup parent configurations"""
        parents = []
        parent_count = IntPrompt.ask("How many parents?", default=2)
        
        for i in range(parent_count):
            console.print(f"\n[cyan]Parent {i+1} Information:[/cyan]")
            
            name = Prompt.ask("Name")
            role = f"Parent {chr(65+i)}"  # Parent A, B, etc.
            
            # Work schedule type
            console.print("\nWork schedule type:")
            console.print("1. Fixed (9-5 office)")
            console.print("2. Flexible (variable hours)")
            console.print("3. Remote (work from home)")
            console.print("4. Hybrid (mix of office/home)")
            console.print("5. Shift (rotating schedule)")
            
            work_type_choice = Prompt.ask("Choose", choices=["1","2","3","4","5"], default="1")
            work_type = [WorkScheduleType.FIXED, WorkScheduleType.FLEXIBLE, 
                        WorkScheduleType.REMOTE, WorkScheduleType.HYBRID, 
                        WorkScheduleType.SHIFT][int(work_type_choice)-1]
            
            # Simplified work schedule
            work_schedule = self._setup_work_schedule(work_type)
            
            # Availability
            console.print("\nEmergency availability:")
            console.print("1. Always available")
            console.print("2. Work hours only")
            console.print("3. Emergency only")
            
            avail_choice = Prompt.ask("Choose", choices=["1","2","3"], default="1")
            availability = [AvailabilityLevel.ALWAYS_AVAILABLE,
                          AvailabilityLevel.WORK_HOURS_ONLY,
                          AvailabilityLevel.EMERGENCY_ONLY][int(avail_choice)-1]
            
            # Contact info
            phone = Prompt.ask("Phone number (optional)", default="")
            email = Prompt.ask("Email (optional)", default="")
            
            parent = ParentConfig(
                name=name,
                role=role,
                work_schedule=work_schedule,
                work_type=work_type,
                emergency_availability=availability,
                phone=phone if phone else None,
                email=email if email else None
            )
            
            parents.append(parent)
        
        return parents
    
    def _setup_children(self) -> List[ChildConfig]:
        """Setup children configurations"""
        children = []
        child_count = IntPrompt.ask("How many children?", default=1)
        
        for i in range(child_count):
            console.print(f"\n[cyan]Child {i+1} Information:[/cyan]")
            
            name = Prompt.ask("Name")
            age = IntPrompt.ask("Age")
            school = Prompt.ask("School name")
            grade = Prompt.ask("Grade (optional)", default="")
            
            # Car seat needed?
            needs_car_seat = age < 8
            if age >= 4 and age < 8:
                needs_car_seat = Confirm.ask("Does child need a car seat?", default=True)
            
            # Activities
            activities = []
            if Confirm.ask("\nAdd activities for this child?"):
                activities = self._setup_activities(name)
            
            child = ChildConfig(
                name=name,
                age=age,
                school=school,
                grade=grade if grade else None,
                regular_activities=activities,
                needs_car_seat=needs_car_seat
            )
            
            children.append(child)
        
        return children
    
    def _setup_activities(self, child_name: str) -> List[ActivitySchedule]:
        """Setup activities for a child"""
        activities = []
        
        while True:
            console.print(f"\n[bold]Add activity for {child_name}[/bold]")
            
            # Show common activities
            console.print("\nCommon activities:")
            for i, (key, template) in enumerate(ACTIVITY_TEMPLATES.items(), 1):
                console.print(f"{i}. {template.name} ({template.category})")
            console.print(f"{len(ACTIVITY_TEMPLATES)+1}. Custom activity")
            
            choice = IntPrompt.ask("Choose activity", default=1)
            
            if choice <= len(ACTIVITY_TEMPLATES):
                # Use template
                template_key = list(ACTIVITY_TEMPLATES.keys())[choice-1]
                template = ACTIVITY_TEMPLATES[template_key]
                
                # Get schedule details
                days = Prompt.ask("Days (e.g., Monday,Wednesday)", default="Tuesday,Thursday")
                time_str = Prompt.ask("Time (e.g., 16:00-17:30)", default="16:00-17:30")
                location = Prompt.ask("Location")
                
                activity = ActivitySchedule(
                    name=template.name,
                    activity_type=template.category,
                    days=days.split(","),
                    time=time_str,
                    location=location,
                    complexity=template.pickup_complexity,
                    cancellation_frequency=template.cancellation_frequency
                )
            else:
                # Custom activity
                name = Prompt.ask("Activity name")
                activity_type = Prompt.ask("Type (sports/arts/academic)", default="sports")
                days = Prompt.ask("Days (comma-separated)")
                time_str = Prompt.ask("Time (HH:MM-HH:MM)")
                location = Prompt.ask("Location")
                
                activity = ActivitySchedule(
                    name=name,
                    activity_type=activity_type,
                    days=days.split(","),
                    time=time_str,
                    location=location
                )
            
            activities.append(activity)
            
            if not Confirm.ask("\nAdd another activity?"):
                break
        
        return activities
    
    def _setup_backup_contacts(self) -> List[BackupContact]:
        """Setup backup contacts"""
        contacts = []
        
        while True:
            console.print("\n[cyan]Backup Contact Information:[/cyan]")
            
            name = Prompt.ask("Name")
            relationship = Prompt.ask("Relationship (grandparent/aunt/friend/etc.)")
            
            console.print("\nAvailability:")
            console.print("1. Always available")
            console.print("2. Weekday afternoons")
            console.print("3. Emergency only")
            console.print("4. Specific schedule")
            
            avail_choice = Prompt.ask("Choose", choices=["1","2","3","4"], default="3")
            availability = ["always", "weekday_afternoons", "emergency_only", "scheduled"][int(avail_choice)-1]
            
            phone = Prompt.ask("Phone (optional)", default="")
            
            contact = BackupContact(
                name=name,
                relationship=relationship,
                availability=availability,
                pickup_preference="flexible",
                phone=phone if phone else None
            )
            
            contacts.append(contact)
            
            if not Confirm.ask("\nAdd another backup contact?"):
                break
        
        return contacts
    
    def _setup_work_schedule(self, work_type: WorkScheduleType) -> Dict[str, DaySchedule]:
        """Setup work schedule based on type"""
        schedule = {}
        
        if work_type == WorkScheduleType.FIXED:
            # Standard 9-5 for weekdays
            for day in ["monday", "tuesday", "wednesday", "thursday", "friday"]:
                schedule[day] = DaySchedule(start="09:00", end="17:00", flexible=False)
        
        elif work_type == WorkScheduleType.FLEXIBLE:
            console.print("\nFlexible schedule - enter core hours:")
            start = Prompt.ask("Earliest start time", default="08:00")
            end = Prompt.ask("Latest end time", default="18:00")
            
            for day in ["monday", "tuesday", "wednesday", "thursday", "friday"]:
                schedule[day] = DaySchedule(start=start, end=end, flexible=True)
        
        else:
            # Custom for each day
            console.print("\nEnter schedule for each day (or 'off' for no work):")
            for day in ["monday", "tuesday", "wednesday", "thursday", "friday"]:
                working = Confirm.ask(f"Working on {day.capitalize()}?", default=True)
                if working:
                    start = Prompt.ask(f"  {day.capitalize()} start time", default="09:00")
                    end = Prompt.ask(f"  {day.capitalize()} end time", default="17:00")
                    schedule[day] = DaySchedule(start=start, end=end, 
                                              flexible=(work_type != WorkScheduleType.FIXED))
        
        return schedule
    
    def _setup_preferences(self) -> Dict[str, Any]:
        """Setup family preferences"""
        console.print("\n[bold]Family Preferences[/bold]")
        
        prefs = {}
        prefs["max_travel_time"] = IntPrompt.ask("Maximum travel time (minutes)", default=30)
        prefs["preferred_pickup_buffer"] = IntPrompt.ask("Pickup buffer time (minutes)", default=10)
        prefs["allow_automated_decisions"] = Confirm.ask("Allow automated decisions?", default=False)
        prefs["require_confirmation"] = Confirm.ask("Require confirmation for all pickups?", default=True)
        
        return prefs
    
    def _guided_parent_setup(self, index: int) -> ParentConfig:
        """Guided setup for a parent with AI recommendations"""
        name = Prompt.ask(f"Parent {index+1} name")
        
        # AI suggests based on name/index
        console.print(f"\n[cyan]Setting up {name}'s schedule[/cyan]")
        console.print("AI Suggestion: Most families use Fixed (9-5) or Flexible schedules\n")
        
        work_type = Prompt.ask(
            "Work type (fixed/flexible/remote/hybrid)", 
            default="fixed"
        )
        work_type_map = {
            "fixed": WorkScheduleType.FIXED,
            "flexible": WorkScheduleType.FLEXIBLE,
            "remote": WorkScheduleType.REMOTE,
            "hybrid": WorkScheduleType.HYBRID
        }
        
        # Simple schedule for guided setup
        if work_type == "fixed":
            work_schedule = {
                day: DaySchedule(start="09:00", end="17:00")
                for day in ["monday", "tuesday", "wednesday", "thursday", "friday"]
            }
        else:
            start = Prompt.ask("Usual start time", default="09:00")
            end = Prompt.ask("Usual end time", default="17:00")
            work_schedule = {
                day: DaySchedule(start=start, end=end, flexible=True)
                for day in ["monday", "tuesday", "wednesday", "thursday", "friday"]
            }
        
        return ParentConfig(
            name=name,
            role=f"Parent {chr(65+index)}",
            work_schedule=work_schedule,
            work_type=work_type_map.get(work_type, WorkScheduleType.FIXED)
        )
    
    def _guided_child_setup(self, index: int) -> ChildConfig:
        """Guided setup for a child with activity recommendations"""
        name = Prompt.ask(f"Child {index+1} name")
        age = IntPrompt.ask("Age")
        school = Prompt.ask("School")
        
        # AI recommendations based on age
        console.print(f"\n[cyan]Activity recommendations for {name} (age {age}):[/cyan]")
        
        if age < 6:
            console.print("• Swimming (great for young children)")
            console.print("• Dance (develops coordination)")
        elif age < 10:
            console.print("• Soccer (team sports)")
            console.print("• Piano (music education)")
            console.print("• Art class (creativity)")
        else:
            console.print("• Sports teams (soccer, basketball)")
            console.print("• Robotics/STEM clubs")
            console.print("• Music lessons")
        
        activities = []
        if Confirm.ask("\nAdd activities?"):
            activities = self._setup_activities(name)
        
        return ChildConfig(
            name=name,
            age=age,
            school=school,
            regular_activities=activities,
            needs_car_seat=(age < 8)
        )
    
    def _get_ai_recommended_preferences(self, complexity: str) -> Dict[str, Any]:
        """Get AI-recommended preferences based on complexity"""
        if complexity == "basic":
            return {
                "max_travel_time": 30,
                "preferred_pickup_buffer": 10,
                "allow_automated_decisions": False,
                "require_confirmation": True
            }
        elif complexity == "moderate":
            return {
                "max_travel_time": 25,
                "preferred_pickup_buffer": 15,
                "allow_automated_decisions": True,
                "require_confirmation": True
            }
        else:  # complex
            return {
                "max_travel_time": 20,
                "preferred_pickup_buffer": 15,
                "allow_automated_decisions": True,
                "require_confirmation": False
            }
    
    def _customize_preset(self, config: FamilyConfiguration) -> FamilyConfiguration:
        """Customize a preset configuration"""
        console.print("\n[bold]Customize Names and Details[/bold]\n")
        
        # Customize parent names
        for i, parent in enumerate(config.parents):
            new_name = Prompt.ask(f"Parent {i+1} name", default=parent.name)
            parent.name = new_name
        
        # Customize child names
        for i, child in enumerate(config.children):
            new_name = Prompt.ask(f"Child {i+1} name", default=child.name)
            child.name = new_name
            child.age = IntPrompt.ask(f"{new_name}'s age", default=child.age)
        
        return config
    
    def _review_configuration(self):
        """Review and confirm configuration"""
        console.print("\n[bold cyan]Configuration Review[/bold cyan]\n")
        
        # Family overview
        table = Table(title=f"{self.family_config.family_name} Family Configuration")
        table.add_column("Category", style="cyan")
        table.add_column("Details")
        
        table.add_row("Family Name", self.family_config.family_name)
        table.add_row("Parents", str(self.family_config.get_parent_count()))
        table.add_row("Children", str(self.family_config.get_child_count()))
        table.add_row("Total Activities", str(self.family_config.get_total_activities()))
        table.add_row("Complexity", self.family_config.get_complexity_level())
        
        console.print(table)
        
        # Show parents
        console.print("\n[bold]Parents:[/bold]")
        for parent in self.family_config.parents:
            console.print(f"  • {parent.name} ({parent.work_type.value} schedule)")
        
        # Show children
        console.print("\n[bold]Children:[/bold]")
        for child in self.family_config.children:
            activities = [a.name for a in child.regular_activities]
            console.print(f"  • {child.name}, age {child.age}")
            if activities:
                console.print(f"    Activities: {', '.join(activities)}")
        
        # Show backup contacts
        if self.family_config.backup_contacts:
            console.print("\n[bold]Backup Contacts:[/bold]")
            for backup in self.family_config.backup_contacts:
                console.print(f"  • {backup.name} ({backup.relationship})")
        
        if not Confirm.ask("\n[bold]Is this configuration correct?[/bold]", default=True):
            console.print("[yellow]Please run the wizard again to make changes.[/yellow]")
            exit(1)
    
    def _save_configuration(self):
        """Save configuration to file"""
        console.print("\n[bold]Save Configuration[/bold]")
        
        # Choose format
        format_choice = Prompt.ask(
            "Save format",
            choices=["yaml", "json"],
            default="yaml"
        )
        
        # Generate filename
        filename = f"{self.family_config.family_id}_config.{format_choice}"
        filepath = Prompt.ask("Save location", default=f"./configs/{filename}")
        
        # Create directory if needed
        os.makedirs(os.path.dirname(filepath) if os.path.dirname(filepath) else ".", exist_ok=True)
        
        # Save
        if format_choice == "yaml":
            self.config_manager.save_to_yaml(self.family_config, filepath)
        else:
            self.config_manager.save_to_json(self.family_config, filepath)
        
        console.print(f"\n[green]✓ Configuration saved to {filepath}[/green]")
        
        # Show next steps
        console.print("\n[bold cyan]Next Steps:[/bold cyan]")
        console.print("1. Set your GEMINI_API_KEY environment variable")
        console.print("2. Run: python main.py --config " + filepath)
        console.print("3. Test with: python main.py --demo\n")

def main():
    """Run the setup wizard"""
    wizard = FamilySetupWizard()
    config = wizard.run()
    
    console.print("\n[bold green]Setup Complete![/bold green]")
    console.print(f"Your {config.family_name} family is ready for FamilyFlow coordination.\n")

if __name__ == "__main__":
    # Check for required package
    try:
        from rich import print
    except ImportError:
        print("Please install rich: pip install rich")
        exit(1)
    
    main()