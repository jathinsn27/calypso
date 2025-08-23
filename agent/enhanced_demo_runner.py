#!/usr/bin/env python3
"""Enhanced Demo Runner for Complete Family Coordination System"""

import asyncio
import sys
from datetime import datetime, timedelta
from typing import Dict, Any, List
import json
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.live import Live
from rich.layout import Layout
from rich.text import Text
from rich import box
from rich.progress import Progress, SpinnerColumn, TextColumn
import time

# Import our enhanced modules
from enhanced_family_agents import EnhancedFamilyAgents, FamilyRole
from enhanced_scenario_handlers import EnhancedScenarioHandler, ScenarioType
from enhanced_communication_protocol import EnhancedCommunicationProtocol, Priority, MessageType
from convex_integration import ConvexClient, FamilyStateManager

# Import Gemini for LLM
from langchain_google_genai import ChatGoogleGenerativeAI
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

console = Console()

class EnhancedFamilyCoordinationDemo:
    """Interactive demo for complete family coordination system"""
    
    def __init__(self):
        # Initialize LLM
        self.llm = self._initialize_llm()
        
        # Initialize components
        self.family_agents = EnhancedFamilyAgents(llm=self.llm, verbose=True)
        self.communication = EnhancedCommunicationProtocol()
        self.scenario_handler = EnhancedScenarioHandler(self.family_agents)
        
        # Initialize Convex integration (optional)
        self.convex_client = None
        self.state_manager = None
        self._init_convex()
        
        self.running = True
        self.demo_mode = "interactive"  # interactive, automatic, showcase
        
    def _initialize_llm(self):
        """Initialize the LLM with Gemini"""
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            console.print("[yellow]Warning: GEMINI_API_KEY not found. Using mock mode.[/yellow]")
            return None
        
        return ChatGoogleGenerativeAI(
            model="gemini-1.5-flash",
            google_api_key=api_key,
            temperature=0.7
        )
    
    def _init_convex(self):
        """Initialize Convex connection if available"""
        try:
            deployment_url = os.getenv("CONVEX_DEPLOYMENT_URL")
            if deployment_url:
                self.convex_client = ConvexClient(deployment_url)
                self.state_manager = FamilyStateManager(self.convex_client)
                console.print("[green]✓ Convex integration initialized[/green]")
            else:
                console.print("[yellow]Convex not configured - using local state[/yellow]")
        except Exception as e:
            console.print(f"[yellow]Convex initialization failed: {e}[/yellow]")
    
    def display_header(self):
        """Display enhanced demo header"""
        console.clear()
        console.print("\n")
        console.print(Panel.fit(
            "[bold cyan]🏠 Calypso Family Coordination System[/bold cyan]\n" +
            "[yellow]Complete Multi-Agent AI Family Management Platform[/yellow]\n" +
            "[dim]Powered by CrewAI + Gemini[/dim]",
            border_style="bright_blue",
            padding=(1, 2)
        ))
        console.print("\n")
    
    def display_family_overview(self):
        """Display comprehensive family overview"""
        # Get family summary
        summary = self.family_agents.get_family_summary()
        
        # Create family status table
        table = Table(title="👨‍👩‍👧‍👦 The Johnson Family", box=box.ROUNDED, title_style="bold cyan")
        table.add_column("Member", style="cyan", width=12)
        table.add_column("Role", style="green", width=20)
        table.add_column("Status", style="yellow", width=15)
        table.add_column("Location", style="magenta", width=15)
        table.add_column("Current Focus", style="blue", width=25)
        
        # Add family members
        member_data = [
            ("Sarah", "Mom - Family Manager", "Available", "Home", "Planning weekend activities"),
            ("John", "Dad - Support Coord.", "Working", "Office", "Client presentation prep"),
            ("Emma", "Teen (16)", "At School", "High School", "AP Chemistry class"),
            ("Max", "Middle Schooler (13)", "At School", "Middle School", "Math class")
        ]
        
        for name, role, status, location, focus in member_data:
            table.add_row(name, role, status, location, focus)
        
        console.print(table)
        console.print("\n")
    
    def display_scenarios_menu(self):
        """Display comprehensive scenarios menu"""
        console.print(Panel.fit(
            "[bold]Demo Scenarios - Real Family Situations[/bold]",
            border_style="cyan"
        ))
        
        scenarios = [
            ("1", "🚨 Emergency Pickup", "Last-minute activity cancellation", Priority.HIGH),
            ("2", "📋 Chore Assignment", "Saturday morning task delegation", Priority.NORMAL),
            ("3", "📚 Homework Help", "Child needs educational support", Priority.HIGH),
            ("4", "👥 Double Booking", "Two kids, same time, different places", Priority.HIGH),
            ("5", "🤒 Sick Child", "Emergency pickup from school", Priority.EMERGENCY),
            ("6", "🍽️ Meal Planning", "Weekly meal coordination", Priority.LOW),
            ("7", "🚗 Transportation Issue", "Car breakdown scenario", Priority.HIGH),
            ("8", "⛈️ Weather Disruption", "Snow day coordination", Priority.HIGH),
            ("9", "🎯 Full Day Simulation", "Complete day of family coordination", Priority.NORMAL),
            ("0", "💫 Showcase All", "Run all scenarios in sequence", Priority.NORMAL)
        ]
        
        table = Table(box=box.SIMPLE_HEAD)
        table.add_column("#", style="bold cyan", width=3)
        table.add_column("Scenario", style="bold white", width=25)
        table.add_column("Description", style="dim white", width=35)
        table.add_column("Priority", width=12)
        
        for num, name, desc, priority in scenarios:
            priority_color = {
                Priority.EMERGENCY: "red",
                Priority.HIGH: "yellow",
                Priority.NORMAL: "green",
                Priority.LOW: "blue"
            }.get(priority, "white")
            
            table.add_row(
                num, 
                name, 
                desc,
                f"[{priority_color}]{priority.value}[/{priority_color}]"
            )
        
        console.print(table)
        console.print("\n[bold]Select scenario (0-9) or:[/bold]")
        console.print("  [cyan]'s'[/cyan] - System status")
        console.print("  [cyan]'c'[/cyan] - Communication metrics")
        console.print("  [cyan]'h'[/cyan] - History")
        console.print("  [cyan]'q'[/cyan] - Quit\n")
    
    async def run_scenario_1_emergency_pickup(self):
        """Scenario 1: Emergency Pickup Coordination"""
        console.print("\n" + "="*60)
        console.print(Panel.fit(
            "[bold red]🚨 Scenario 1: Emergency Pick-up Coordination[/bold red]\n" +
            "[yellow]Max's soccer practice cancelled - needs immediate pickup[/yellow]",
            border_style="red"
        ))
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            
            task = progress.add_task("[cyan]Initiating emergency coordination...", total=5)
            
            # Step 1: Child notification
            progress.update(task, description="[yellow]Max notifying system about cancellation...")
            await asyncio.sleep(1)
            
            scenario_data = {
                "child_name": "Max",
                "original_activity": "soccer practice",
                "reason": "coach sick",
                "original_time": "4:00 PM",
                "current_time": "3:30 PM"
            }
            
            # Run the scenario
            progress.update(task, description="[cyan]Orchestrator analyzing situation...")
            result = self.scenario_handler.handle_emergency_pickup_coordination(scenario_data)
            
            progress.update(task, description="[green]Checking parent availability...")
            await asyncio.sleep(1)
            
            progress.update(task, description="[blue]Coordinating pickup assignment...")
            await asyncio.sleep(1)
            
            progress.update(task, description="[magenta]Sending notifications to family...")
            await asyncio.sleep(1)
            
            progress.update(task, description="[green]✓ Emergency coordination complete!", completed=5)
        
        # Display results
        self._display_scenario_results(result)
    
    async def run_scenario_2_chore_assignment(self):
        """Scenario 2: Task Delegation and Chore Assignment"""
        console.print("\n" + "="*60)
        console.print(Panel.fit(
            "[bold cyan]📋 Scenario 2: Saturday Chore Assignment[/bold cyan]\n" +
            "[yellow]Automated fair distribution of weekend tasks[/yellow]",
            border_style="cyan"
        ))
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            
            task = progress.add_task("[cyan]Starting chore assignment process...", total=6)
            
            progress.update(task, description="[yellow]Orchestrator initiating Saturday routine...")
            await asyncio.sleep(1)
            
            scenario_data = {
                "day": "Saturday",
                "time": "9:00 AM"
            }
            
            progress.update(task, description="[cyan]Analyzing family schedules...")
            result = self.scenario_handler.handle_chore_assignment(scenario_data)
            
            progress.update(task, description="[green]Assigning age-appropriate tasks...")
            await asyncio.sleep(1)
            
            progress.update(task, description="[blue]Setting deadlines and reminders...")
            await asyncio.sleep(1)
            
            progress.update(task, description="[magenta]Notifying family members...")
            await asyncio.sleep(1)
            
            progress.update(task, description="[yellow]Activating monitoring system...")
            await asyncio.sleep(1)
            
            progress.update(task, description="[green]✓ Chores assigned successfully!", completed=6)
        
        self._display_scenario_results(result)
    
    async def run_scenario_3_education_support(self):
        """Scenario 3: Educational Support and Tutoring"""
        console.print("\n" + "="*60)
        console.print(Panel.fit(
            "[bold magenta]📚 Scenario 3: Homework Help & Tutoring[/bold magenta]\n" +
            "[yellow]Max struggling with algebra - needs immediate help[/yellow]",
            border_style="magenta"
        ))
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            
            task = progress.add_task("[cyan]Processing help request...", total=6)
            
            progress.update(task, description="[red]Max: 'I don't get this math problem!'")
            await asyncio.sleep(1)
            
            scenario_data = {
                "child_name": "Max",
                "subject": "math",
                "problem": "algebra equations",
                "time": "7:00 PM"
            }
            
            progress.update(task, description="[cyan]AI Tutor analyzing problem...")
            result = self.scenario_handler.handle_education_support(scenario_data)
            
            progress.update(task, description="[green]Providing personalized explanation...")
            await asyncio.sleep(1)
            
            progress.update(task, description="[blue]Notifying parents about struggle...")
            await asyncio.sleep(1)
            
            progress.update(task, description="[magenta]Searching for tutoring options...")
            await asyncio.sleep(1)
            
            progress.update(task, description="[yellow]Scheduling online tutor session...")
            await asyncio.sleep(1)
            
            progress.update(task, description="[green]✓ Educational support arranged!", completed=6)
        
        self._display_scenario_results(result)
    
    def _display_scenario_results(self, result: Dict[str, Any]):
        """Display scenario execution results"""
        console.print("\n")
        console.print(Panel.fit(
            "[bold green]✅ Scenario Completed Successfully[/bold green]",
            border_style="green"
        ))
        
        # Create results table
        table = Table(box=box.SIMPLE)
        table.add_column("Outcome", style="cyan", width=25)
        table.add_column("Details", style="white", width=50)
        
        # Extract key results
        for key, value in result.items():
            if key not in ["resolution", "scenario"]:
                if isinstance(value, bool):
                    value = "✓ Yes" if value else "✗ No"
                elif isinstance(value, (list, dict)):
                    value = json.dumps(value, indent=2)[:50] + "..."
                
                table.add_row(key.replace("_", " ").title(), str(value))
        
        console.print(table)
        console.print("\n[dim]Press Enter to continue...[/dim]")
        input()
    
    async def run_full_day_simulation(self):
        """Run a complete day simulation"""
        console.print("\n" + "="*60)
        console.print(Panel.fit(
            "[bold yellow]🎯 Full Day Family Coordination Simulation[/bold yellow]\n" +
            "[cyan]Experience a typical day in the Johnson family[/cyan]",
            border_style="yellow"
        ))
        
        day_events = [
            ("7:00 AM", "Morning coordination - breakfast and departure"),
            ("8:30 AM", "Kids at school, parents at work"),
            ("2:00 PM", "Max feels sick at school"),
            ("3:30 PM", "Emma's volleyball practice"),
            ("4:00 PM", "Max's piano lesson (cancelled due to illness)"),
            ("5:30 PM", "Dinner planning and preparation"),
            ("7:00 PM", "Homework help session"),
            ("8:30 PM", "Next day planning")
        ]
        
        for time, event in day_events:
            console.print(f"\n[bold cyan]⏰ {time}[/bold cyan] - {event}")
            await asyncio.sleep(2)
            
            # Simulate agent interactions
            if "sick" in event.lower():
                await self._simulate_sick_child()
            elif "homework" in event.lower():
                await self._simulate_homework_help()
            elif "planning" in event.lower():
                await self._simulate_planning()
        
        console.print("\n[bold green]✅ Day simulation complete![/bold green]")
    
    async def _simulate_sick_child(self):
        """Simulate sick child scenario"""
        console.print("  [red]→ Emergency: Max reported sick[/red]")
        console.print("  [yellow]→ Mom leaving work to pick up Max[/yellow]")
        console.print("  [green]→ Doctor appointment scheduled[/green]")
        console.print("  [cyan]→ Dad notified, will handle Emma's pickup[/cyan]")
    
    async def _simulate_homework_help(self):
        """Simulate homework help"""
        console.print("  [magenta]→ Emma needs help with calculus[/magenta]")
        console.print("  [cyan]→ AI Tutor providing explanation[/cyan]")
        console.print("  [green]→ Dad assisting with practice problems[/green]")
    
    async def _simulate_planning(self):
        """Simulate planning session"""
        console.print("  [blue]→ Reviewing tomorrow's schedule[/blue]")
        console.print("  [yellow]→ Potential conflict detected[/yellow]")
        console.print("  [green]→ Carpool arranged with neighbors[/green]")
    
    def display_communication_metrics(self):
        """Display communication system metrics"""
        metrics = self.communication.get_communication_metrics()
        
        console.print(Panel.fit(
            "[bold cyan]📊 Communication System Metrics[/bold cyan]",
            border_style="cyan"
        ))
        
        table = Table(box=box.SIMPLE)
        table.add_column("Metric", style="cyan", width=30)
        table.add_column("Value", style="yellow", width=20)
        
        table.add_row("Total Messages", str(metrics["total_messages"]))
        table.add_row("Pending Responses", str(metrics["pending_responses"]))
        table.add_row("Active Threads", str(metrics["active_threads"]))
        table.add_row("Messages (Last Hour)", str(metrics["messages_last_hour"]))
        table.add_row("Messages (Last Day)", str(metrics["messages_last_day"]))
        
        console.print(table)
        console.print("\n[dim]Press Enter to continue...[/dim]")
        input()
    
    def display_system_status(self):
        """Display comprehensive system status"""
        console.print(Panel.fit(
            "[bold green]🔧 System Status[/bold green]",
            border_style="green"
        ))
        
        status_items = [
            ("CrewAI Agents", "✓ Active", "green"),
            ("Gemini LLM", "✓ Connected" if self.llm else "✗ Mock Mode", "green" if self.llm else "yellow"),
            ("Convex Database", "✓ Connected" if self.convex_client else "✗ Local Mode", "green" if self.convex_client else "yellow"),
            ("Communication Protocol", "✓ Active", "green"),
            ("Scenario Handlers", "✓ Ready", "green"),
            ("Family Profiles", "✓ Loaded", "green")
        ]
        
        table = Table(box=box.SIMPLE)
        table.add_column("Component", style="cyan", width=25)
        table.add_column("Status", width=20)
        
        for component, status, color in status_items:
            table.add_row(component, f"[{color}]{status}[/{color}]")
        
        console.print(table)
        console.print("\n[dim]Press Enter to continue...[/dim]")
        input()
    
    async def run_interactive_demo(self):
        """Run the interactive demo"""
        while self.running:
            self.display_header()
            self.display_family_overview()
            self.display_scenarios_menu()
            
            choice = console.input("[bold]Your choice: [/bold]").strip().lower()
            
            if choice == "1":
                await self.run_scenario_1_emergency_pickup()
            elif choice == "2":
                await self.run_scenario_2_chore_assignment()
            elif choice == "3":
                await self.run_scenario_3_education_support()
            elif choice == "4":
                await self.run_scenario_double_booking()
            elif choice == "5":
                await self.run_scenario_sick_child()
            elif choice == "6":
                await self.run_scenario_meal_planning()
            elif choice == "9":
                await self.run_full_day_simulation()
            elif choice == "0":
                await self.run_all_scenarios()
            elif choice == "s":
                self.display_system_status()
            elif choice == "c":
                self.display_communication_metrics()
            elif choice == "h":
                self.display_history()
            elif choice == "q":
                self.running = False
                console.print("\n[bold green]Thank you for using Calypso![/bold green]")
                console.print("[dim]Goodbye! 👋[/dim]\n")
            else:
                console.print("[red]Invalid choice. Please try again.[/red]")
                await asyncio.sleep(1)
    
    async def run_scenario_double_booking(self):
        """Run double booking scenario"""
        scenario_data = {
            "event1": {
                "child": "Emma",
                "event": "Volleyball game",
                "location": "High school gym",
                "time": "6:00 PM"
            },
            "event2": {
                "child": "Max",
                "event": "Piano recital",
                "location": "Community center",
                "time": "6:30 PM"
            }
        }
        result = self.scenario_handler.handle_double_booking(scenario_data)
        self._display_scenario_results(result)
    
    async def run_scenario_sick_child(self):
        """Run sick child scenario"""
        scenario_data = {
            "child_name": "Max",
            "symptoms": "fever, headache",
            "location": "school nurse",
            "severity": "moderate"
        }
        result = self.scenario_handler.handle_sick_child(scenario_data)
        self._display_scenario_results(result)
    
    async def run_scenario_meal_planning(self):
        """Run meal planning scenario"""
        scenario_data = {
            "week_start": "Monday",
            "restrictions": ["Emma - vegetarian"]
        }
        result = self.scenario_handler.handle_meal_planning(scenario_data)
        self._display_scenario_results(result)
    
    async def run_all_scenarios(self):
        """Run all scenarios in sequence"""
        console.print("\n[bold yellow]Running all scenarios...[/bold yellow]")
        
        scenarios = [
            self.run_scenario_1_emergency_pickup,
            self.run_scenario_2_chore_assignment,
            self.run_scenario_3_education_support,
            self.run_scenario_double_booking,
            self.run_scenario_sick_child,
            self.run_scenario_meal_planning
        ]
        
        for i, scenario in enumerate(scenarios, 1):
            console.print(f"\n[cyan]Scenario {i} of {len(scenarios)}[/cyan]")
            await scenario()
            await asyncio.sleep(2)
        
        console.print("\n[bold green]All scenarios completed![/bold green]")
    
    def display_history(self):
        """Display scenario execution history"""
        history = self.scenario_handler.get_scenario_history()
        
        if not history:
            console.print("[yellow]No scenario history available yet.[/yellow]")
        else:
            table = Table(title="Scenario History", box=box.ROUNDED)
            table.add_column("Time", style="cyan")
            table.add_column("Scenario", style="green")
            table.add_column("Status", style="yellow")
            
            for entry in history[-5:]:  # Show last 5
                table.add_row(
                    entry["timestamp"][:19],
                    entry["scenario"],
                    "✓ Completed"
                )
            
            console.print(table)
        
        console.print("\n[dim]Press Enter to continue...[/dim]")
        input()
    
    async def cleanup(self):
        """Clean up resources"""
        if self.convex_client:
            await self.convex_client.close()

async def main():
    """Main entry point"""
    demo = EnhancedFamilyCoordinationDemo()
    
    try:
        await demo.run_interactive_demo()
    except KeyboardInterrupt:
        console.print("\n[yellow]Demo interrupted by user[/yellow]")
    except Exception as e:
        console.print(f"\n[red]Error: {e}[/red]")
    finally:
        await demo.cleanup()

if __name__ == "__main__":
    asyncio.run(main())