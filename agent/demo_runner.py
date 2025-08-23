#!/usr/bin/env python3
"""Demo Runner for Family Coordination Agent System"""

import asyncio
import sys
from datetime import datetime, timedelta
from typing import Dict, Any
import json
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.live import Live
from rich.layout import Layout
from rich.text import Text
from rich import box
import time

# Import our modules
from family_agents import FamilyAgents, FamilyRole
from scenario_handlers import ScenarioHandler, ScenarioType
from communication_protocol import CommunicationProtocol, Priority
from family_state_manager import FamilyStateManager

console = Console()

class FamilyCoordinationDemo:
    """Interactive demo for family coordination system"""
    
    def __init__(self):
        self.family_agents = FamilyAgents()
        self.state_manager = FamilyStateManager()
        self.communication = CommunicationProtocol()
        self.scenario_handler = ScenarioHandler(self.family_agents)
        self.running = True
        
    def display_header(self):
        """Display demo header"""
        console.print("\n")
        console.print(Panel.fit(
            "[bold cyan]🏠 Calypso Family Coordination System[/bold cyan]\n" +
            "[yellow]AI-Powered Multi-Agent Family Management Demo[/yellow]",
            border_style="bright_blue"
        ))
        console.print("\n")
    
    def display_family_status(self):
        """Display current family status"""
        table = Table(title="👨‍👩‍👧‍👦 Family Status", box=box.ROUNDED)
        table.add_column("Member", style="cyan", width=12)
        table.add_column("Status", style="green", width=15)
        table.add_column("Location", style="yellow", width=15)
        table.add_column("Activity", style="magenta", width=20)
        
        for member_id, member in self.state_manager.family_members.items():
            table.add_row(
                member.name,
                member.status,
                member.current_location,
                member.current_activity or "None"
            )
        
        console.print(table)
        console.print("\n")
    
    def display_scenarios_menu(self):
        """Display available demo scenarios"""
        scenarios = [
            ("1", "⚽ Soccer Practice Cancelled", "Max's practice cancelled due to rain"),
            ("2", "👥 Double Pickup Conflict", "Emma and Max need pickup at same time"),
            ("3", "🤒 Sick Child Emergency", "Max sick at school, needs immediate pickup"),
            ("4", "🚗 Car Breakdown", "Dad's car won't start, alternative transport needed"),
            ("5", "👕 Forgotten Uniform", "Emma forgot volleyball uniform for big game"),
            ("6", "⛈️ Weather Disruption", "Snow storm affecting all activities"),
            ("7", "📅 Schedule Conflict", "Both parents have meetings during pickup time"),
            ("8", "🎭 Last Minute Change", "Activity location changed with short notice")
        ]
        
        table = Table(title="📋 Demo Scenarios", box=box.SIMPLE)
        table.add_column("#", style="bold cyan", width=3)
        table.add_column("Scenario", style="bold white", width=30)
        table.add_column("Description", style="dim white", width=45)
        
        for num, name, desc in scenarios:
            table.add_row(num, name, desc)
        
        console.print(table)
        console.print("\n[bold]Select scenario (1-8) or 'q' to quit:[/bold] ", end="")
    
    async def run_scenario_1(self):
        """Soccer Practice Cancelled"""
        console.print("\n[bold red]📢 Scenario: Soccer Practice Cancelled[/bold red]\n")
        console.print("[yellow]Max's soccer practice at 4 PM is cancelled due to field flooding.[/yellow]\n")
        
        scenario_data = {
            "child_name": "Max",
            "activity": "soccer practice",
            "reason": "field flooding from rain",
            "time": "4:00 PM"
        }
        
        # Show initial state
        console.print("[dim]Initial notification received from soccer coach...[/dim]")
        time.sleep(1)
        
        # Run scenario
        with console.status("[bold green]Agents coordinating response..."):
            result = self.scenario_handler.handle_activity_cancelled(scenario_data)
            time.sleep(2)
        
        # Display resolution
        self._display_resolution(result)
        
        # Show communication flow
        self._show_communication_flow([
            ("Coach → System", "Practice cancelled due to flooding", Priority.HIGH),
            ("System → Mom", "Max's practice cancelled, pickup needed", Priority.HIGH),
            ("System → Dad", "Soccer cancelled, can you help?", Priority.NORMAL),
            ("Mom → System", "I can leave work early for pickup", Priority.NORMAL),
            ("System → Max", "Mom will pick you up at 3:30 PM", Priority.NORMAL)
        ])
    
    async def run_scenario_2(self):
        """Double Pickup Conflict"""
        console.print("\n[bold red]📢 Scenario: Double Booking Conflict[/bold red]\n")
        console.print("[yellow]Emma has volleyball at 3:30 PM, Max has piano at 3:45 PM - different locations![/yellow]\n")
        
        scenario_data = {
            "event1": {
                "name": "Emma's volleyball game",
                "time": "3:30 PM",
                "location": "High School Gym",
                "child": "Emma"
            },
            "event2": {
                "name": "Max's piano recital",
                "time": "3:45 PM",
                "location": "Music Academy",
                "child": "Max"
            }
        }
        
        with console.status("[bold green]Analyzing conflict and finding solution..."):
            result = self.scenario_handler.handle_double_booking(scenario_data)
            time.sleep(2)
        
        self._display_resolution(result)
        
        # Show resolution details
        console.print("\n[bold cyan]📍 Resolution Details:[/bold cyan]")
        console.print("• Mom takes Emma to volleyball (closer to her office)")
        console.print("• Dad leaves work early for Max's piano recital")
        console.print("• Grandma on standby as backup if needed")
        console.print("• Both events covered successfully! ✅")
    
    async def run_scenario_3(self):
        """Sick Child Emergency"""
        console.print("\n[bold red]🚨 EMERGENCY: Sick Child at School[/bold red]\n")
        console.print("[yellow]School nurse calling: Max has 101°F fever and headache. Needs immediate pickup.[/yellow]\n")
        
        scenario_data = {
            "child_name": "Max",
            "location": "school nurse office",
            "urgency": "immediate",
            "symptoms": "fever of 101°F and headache"
        }
        
        # Emergency broadcast
        console.print("[bold red]🚨 EMERGENCY BROADCAST TO ALL FAMILY MEMBERS 🚨[/bold red]")
        time.sleep(1)
        
        with console.status("[bold green]Coordinating emergency response..."):
            result = self.scenario_handler.handle_emergency_pickup(scenario_data)
            time.sleep(2)
        
        self._display_resolution(result)
        
        # Show timeline
        self._show_timeline([
            ("12:30 PM", "School nurse calls - Max has fever"),
            ("12:31 PM", "Emergency alert sent to parents"),
            ("12:32 PM", "Mom confirms - leaving office now"),
            ("12:33 PM", "Dad arranges meeting coverage"),
            ("12:35 PM", "Pediatrician appointment scheduled for 2:30 PM"),
            ("12:45 PM", "Mom arrives at school"),
            ("12:50 PM", "Max picked up, heading to doctor")
        ])
    
    async def run_scenario_4(self):
        """Car Breakdown"""
        console.print("\n[bold red]📢 Scenario: Transportation Emergency[/bold red]\n")
        console.print("[yellow]Dad's car won't start - dead battery. Has pickups for both kids today![/yellow]\n")
        
        scenario_data = {
            "issue": "car won't start - dead battery",
            "parent": "Dad",
            "pickups": [
                {"child": "Emma", "time": "3:00 PM", "location": "school"},
                {"child": "Max", "time": "4:30 PM", "location": "soccer field"}
            ]
        }
        
        with console.status("[bold green]Finding alternative transportation..."):
            result = self.scenario_handler.handle_transportation_issue(scenario_data)
            time.sleep(2)
        
        self._display_resolution(result)
        
        # Show backup plan
        console.print("\n[bold cyan]🚗 Backup Transportation Plan:[/bold cyan]")
        console.print("• Mom handles Emma's 3 PM pickup (adjusts meeting)")
        console.print("• Carpool arranged with Johnson family for Max")
        console.print("• AAA called for Dad's car - arrival in 45 min")
        console.print("• Rental car reserved if needed tomorrow")
    
    async def run_scenario_5(self):
        """Forgotten Item"""
        console.print("\n[bold red]📢 Scenario: Forgotten Volleyball Uniform[/bold red]\n")
        console.print("[yellow]Emma texts: 'HELP! Forgot uniform for championship game at 2 PM!'[/yellow]\n")
        
        scenario_data = {
            "child_name": "Emma",
            "item": "volleyball uniform",
            "needed_by": "2:00 PM",
            "location": "school",
            "importance": "high - championship game"
        }
        
        # Show urgency
        current_time = "12:45 PM"
        console.print(f"[bold]Current time: {current_time} | Deadline: 2:00 PM | Time remaining: 1:15[/bold]\n")
        
        with console.status("[bold green]Coordinating urgent delivery..."):
            result = self.scenario_handler.handle_forgotten_item(scenario_data)
            time.sleep(2)
        
        self._display_resolution(result)
        
        # Show delivery timeline
        self._show_timeline([
            ("12:45 PM", "Emma realizes uniform forgotten"),
            ("12:46 PM", "Alert sent to parents"),
            ("12:48 PM", "Mom checks schedule - in important meeting"),
            ("12:50 PM", "Dad confirms he can deliver"),
            ("1:00 PM", "Dad leaves office"),
            ("1:15 PM", "Dad gets uniform from home"),
            ("1:45 PM", "Uniform delivered to school office"),
            ("1:50 PM", "Emma gets uniform - crisis averted! 🎉")
        ])
    
    def _display_resolution(self, result: Dict[str, Any]):
        """Display scenario resolution"""
        console.print("\n[bold green]✅ Resolution:[/bold green]")
        
        if isinstance(result.get("resolution"), str):
            # Parse the resolution text for key information
            console.print(Panel(
                result.get("resolution", "Solution implemented successfully"),
                title="[bold]Agent Decision[/bold]",
                border_style="green"
            ))
        
        # Show notifications sent
        if result.get("notifications_sent"):
            console.print(f"\n📱 Notifications sent to: {', '.join(result['notifications_sent'])}")
    
    def _show_communication_flow(self, messages: list):
        """Display communication flow between agents"""
        console.print("\n[bold cyan]💬 Communication Flow:[/bold cyan]")
        
        table = Table(box=box.SIMPLE, show_header=False)
        table.add_column("Flow", style="cyan", width=25)
        table.add_column("Message", style="white", width=45)
        table.add_column("Priority", width=10)
        
        for sender_receiver, message, priority in messages:
            priority_style = "red" if priority == Priority.EMERGENCY else \
                           "yellow" if priority == Priority.HIGH else "green"
            table.add_row(sender_receiver, message, f"[{priority_style}]{priority.value}[/{priority_style}]")
        
        console.print(table)
    
    def _show_timeline(self, events: list):
        """Display timeline of events"""
        console.print("\n[bold cyan]⏱️ Timeline:[/bold cyan]")
        
        for time, event in events:
            console.print(f"  [bold]{time}[/bold] │ {event}")
    
    async def run_interactive(self):
        """Run interactive demo"""
        self.display_header()
        
        while self.running:
            self.display_family_status()
            self.display_scenarios_menu()
            
            choice = input().strip().lower()
            
            if choice == 'q':
                console.print("\n[bold green]Thank you for using Calypso Family Coordination System![/bold green]")
                self.running = False
                break
            
            scenarios = {
                '1': self.run_scenario_1,
                '2': self.run_scenario_2,
                '3': self.run_scenario_3,
                '4': self.run_scenario_4,
                '5': self.run_scenario_5
            }
            
            if choice in scenarios:
                await scenarios[choice]()
                console.print("\n[dim]Press Enter to continue...[/dim]")
                input()
            else:
                console.print("[red]Invalid choice. Please select 1-8 or 'q' to quit.[/red]")
    
    async def run_all_demos(self):
        """Run all demo scenarios automatically"""
        self.display_header()
        
        console.print("[bold cyan]Running all demo scenarios...[/bold cyan]\n")
        
        scenarios = [
            self.run_scenario_1,
            self.run_scenario_2,
            self.run_scenario_3,
            self.run_scenario_4,
            self.run_scenario_5
        ]
        
        for i, scenario in enumerate(scenarios, 1):
            console.print(f"\n[bold]═══ Demo {i} of {len(scenarios)} ═══[/bold]")
            await scenario()
            
            if i < len(scenarios):
                console.print("\n[dim]Next scenario in 3 seconds...[/dim]")
                time.sleep(3)
        
        console.print("\n[bold green]✅ All demo scenarios completed![/bold green]")
        console.print("\n[bold cyan]Summary:[/bold cyan]")
        console.print("• 5 scenarios executed successfully")
        console.print("• All conflicts resolved")
        console.print("• Family coordination optimized")
        console.print("• Emergency responses tested")

async def main():
    """Main entry point"""
    demo = FamilyCoordinationDemo()
    
    if len(sys.argv) > 1 and sys.argv[1] == "--all":
        await demo.run_all_demos()
    else:
        await demo.run_interactive()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        console.print("\n[yellow]Demo interrupted by user.[/yellow]")
    except Exception as e:
        console.print(f"\n[red]Error: {e}[/red]")
        sys.exit(1)