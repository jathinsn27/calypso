#!/usr/bin/env python3
"""Convex Integration for Family State Management"""

import os
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import httpx
import asyncio
from dataclasses import dataclass, asdict
import json
from enum import Enum

class ConvexClient:
    """Client for interacting with Convex backend"""
    
    def __init__(self, deployment_url: str = None, deploy_key: str = None):
        self.deployment_url = deployment_url or os.getenv("CONVEX_DEPLOYMENT_URL", "https://your-app.convex.cloud")
        self.deploy_key = deploy_key or os.getenv("CONVEX_DEPLOY_KEY")
        self.client = httpx.AsyncClient()
        
    async def query(self, function_name: str, args: Dict[str, Any] = None) -> Any:
        """Execute a Convex query function"""
        url = f"{self.deployment_url}/api/query"
        payload = {
            "path": function_name,
            "args": args or {}
        }
        
        headers = {}
        if self.deploy_key:
            headers["Authorization"] = f"Convex {self.deploy_key}"
        
        try:
            response = await self.client.post(url, json=payload, headers=headers)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Convex query error: {e}")
            return None
    
    async def mutation(self, function_name: str, args: Dict[str, Any] = None) -> Any:
        """Execute a Convex mutation function"""
        url = f"{self.deployment_url}/api/mutation"
        payload = {
            "path": function_name,
            "args": args or {}
        }
        
        headers = {}
        if self.deploy_key:
            headers["Authorization"] = f"Convex {self.deploy_key}"
        
        try:
            response = await self.client.post(url, json=payload, headers=headers)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Convex mutation error: {e}")
            return None
    
    async def action(self, function_name: str, args: Dict[str, Any] = None) -> Any:
        """Execute a Convex action function"""
        url = f"{self.deployment_url}/api/action"
        payload = {
            "path": function_name,
            "args": args or {}
        }
        
        headers = {}
        if self.deploy_key:
            headers["Authorization"] = f"Convex {self.deploy_key}"
        
        try:
            response = await self.client.post(url, json=payload, headers=headers)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Convex action error: {e}")
            return None
    
    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()

class FamilyStateManager:
    """Manages family state in Convex database"""
    
    def __init__(self, convex_client: ConvexClient = None):
        self.convex = convex_client or ConvexClient()
        self.local_cache = {}
        
    async def initialize_family(self, family_data: Dict[str, Any]) -> str:
        """Initialize a new family in Convex"""
        result = await self.convex.mutation("families:create", {
            "familyName": family_data.get("name", "Sample Family"),
            "members": family_data.get("members", []),
            "preferences": family_data.get("preferences", {}),
            "createdAt": datetime.now().isoformat()
        })
        
        if result:
            family_id = result.get("_id")
            self.local_cache["family_id"] = family_id
            return family_id
        return None
    
    async def get_family(self, family_id: str = None) -> Dict[str, Any]:
        """Get family data from Convex"""
        fid = family_id or self.local_cache.get("family_id")
        if not fid:
            return None
        
        result = await self.convex.query("families:get", {"familyId": fid})
        return result
    
    async def update_member_status(self, member_id: str, status: Dict[str, Any]) -> bool:
        """Update a family member's status"""
        result = await self.convex.mutation("families:updateMemberStatus", {
            "memberId": member_id,
            "status": status.get("status", "available"),
            "location": status.get("location", "unknown"),
            "currentActivity": status.get("activity"),
            "updatedAt": datetime.now().isoformat()
        })
        return result is not None
    
    async def add_calendar_event(self, event_data: Dict[str, Any]) -> str:
        """Add an event to the family calendar"""
        result = await self.convex.mutation("activities:create", {
            "familyId": self.local_cache.get("family_id"),
            "title": event_data.get("title"),
            "description": event_data.get("description"),
            "startTime": event_data.get("start_time"),
            "endTime": event_data.get("end_time"),
            "participants": event_data.get("participants", []),
            "location": event_data.get("location"),
            "type": event_data.get("type", "event"),
            "priority": event_data.get("priority", "normal"),
            "createdAt": datetime.now().isoformat()
        })
        
        if result:
            return result.get("_id")
        return None
    
    async def get_calendar_events(self, date_range: Dict[str, str] = None) -> List[Dict[str, Any]]:
        """Get calendar events for a date range"""
        args = {
            "familyId": self.local_cache.get("family_id")
        }
        
        if date_range:
            args["startDate"] = date_range.get("start")
            args["endDate"] = date_range.get("end")
        
        result = await self.convex.query("activities:list", args)
        return result or []
    
    async def update_calendar_event(self, event_id: str, updates: Dict[str, Any]) -> bool:
        """Update an existing calendar event"""
        result = await self.convex.mutation("activities:update", {
            "activityId": event_id,
            **updates,
            "updatedAt": datetime.now().isoformat()
        })
        return result is not None
    
    async def cancel_event(self, event_id: str, reason: str) -> bool:
        """Cancel a calendar event"""
        result = await self.convex.mutation("activities:cancel", {
            "activityId": event_id,
            "reason": reason,
            "cancelledAt": datetime.now().isoformat()
        })
        return result is not None
    
    async def log_coordination_event(self, coordination_data: Dict[str, Any]) -> str:
        """Log a coordination event for history"""
        result = await self.convex.mutation("coordination:logEvent", {
            "familyId": self.local_cache.get("family_id"),
            "type": coordination_data.get("type"),
            "description": coordination_data.get("description"),
            "participants": coordination_data.get("participants", []),
            "resolution": coordination_data.get("resolution"),
            "timestamp": datetime.now().isoformat(),
            "metadata": coordination_data.get("metadata", {})
        })
        
        if result:
            return result.get("_id")
        return None
    
    async def get_coordination_history(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent coordination history"""
        result = await self.convex.query("coordination:getHistory", {
            "familyId": self.local_cache.get("family_id"),
            "limit": limit
        })
        return result or []
    
    async def add_task(self, task_data: Dict[str, Any]) -> str:
        """Add a task/chore to the system"""
        result = await self.convex.mutation("tasks:create", {
            "familyId": self.local_cache.get("family_id"),
            "title": task_data.get("title"),
            "description": task_data.get("description"),
            "assignedTo": task_data.get("assigned_to"),
            "dueDate": task_data.get("due_date"),
            "priority": task_data.get("priority", "normal"),
            "status": "pending",
            "createdAt": datetime.now().isoformat()
        })
        
        if result:
            return result.get("_id")
        return None
    
    async def update_task_status(self, task_id: str, status: str) -> bool:
        """Update task completion status"""
        result = await self.convex.mutation("tasks:updateStatus", {
            "taskId": task_id,
            "status": status,
            "updatedAt": datetime.now().isoformat()
        })
        return result is not None
    
    async def get_pending_tasks(self, member_id: str = None) -> List[Dict[str, Any]]:
        """Get pending tasks for a member or all members"""
        args = {
            "familyId": self.local_cache.get("family_id"),
            "status": "pending"
        }
        
        if member_id:
            args["assignedTo"] = member_id
        
        result = await self.convex.query("tasks:list", args)
        return result or []
    
    async def store_message(self, message_data: Dict[str, Any]) -> str:
        """Store an inter-agent message"""
        result = await self.convex.mutation("messages:create", {
            "familyId": self.local_cache.get("family_id"),
            "sender": message_data.get("sender"),
            "recipient": message_data.get("recipient"),
            "type": message_data.get("type"),
            "content": message_data.get("content"),
            "priority": message_data.get("priority", "normal"),
            "timestamp": datetime.now().isoformat()
        })
        
        if result:
            return result.get("_id")
        return None
    
    async def get_messages(self, recipient: str = None, unread_only: bool = False) -> List[Dict[str, Any]]:
        """Get messages for a recipient"""
        args = {
            "familyId": self.local_cache.get("family_id")
        }
        
        if recipient:
            args["recipient"] = recipient
        if unread_only:
            args["read"] = False
        
        result = await self.convex.query("messages:list", args)
        return result or []
    
    async def mark_message_read(self, message_id: str) -> bool:
        """Mark a message as read"""
        result = await self.convex.mutation("messages:markRead", {
            "messageId": message_id,
            "readAt": datetime.now().isoformat()
        })
        return result is not None
    
    async def get_family_stats(self) -> Dict[str, Any]:
        """Get family coordination statistics"""
        result = await self.convex.query("analytics:getFamilyStats", {
            "familyId": self.local_cache.get("family_id")
        })
        
        if not result:
            return {
                "total_events": 0,
                "completed_tasks": 0,
                "coordination_events": 0,
                "active_members": 0
            }
        
        return result
    
    async def sync_with_external_calendar(self, calendar_type: str, credentials: Dict[str, Any]) -> bool:
        """Sync with external calendar services"""
        result = await self.convex.action("integrations:syncCalendar", {
            "familyId": self.local_cache.get("family_id"),
            "calendarType": calendar_type,  # google, outlook, apple
            "credentials": credentials
        })
        return result is not None

class ConvexRealtimeSubscriber:
    """Subscribe to real-time updates from Convex"""
    
    def __init__(self, convex_client: ConvexClient):
        self.convex = convex_client
        self.subscriptions = {}
        self.running = False
        
    async def subscribe(self, query: str, args: Dict[str, Any], callback):
        """Subscribe to a Convex query for real-time updates"""
        subscription_id = f"{query}_{id(callback)}"
        self.subscriptions[subscription_id] = {
            "query": query,
            "args": args,
            "callback": callback,
            "last_value": None
        }
        
        if not self.running:
            asyncio.create_task(self._poll_subscriptions())
        
        return subscription_id
    
    async def unsubscribe(self, subscription_id: str):
        """Unsubscribe from a query"""
        if subscription_id in self.subscriptions:
            del self.subscriptions[subscription_id]
    
    async def _poll_subscriptions(self):
        """Poll subscriptions for updates"""
        self.running = True
        
        while self.subscriptions:
            for sub_id, sub_data in list(self.subscriptions.items()):
                try:
                    result = await self.convex.query(sub_data["query"], sub_data["args"])
                    
                    # Check if value changed
                    if result != sub_data["last_value"]:
                        sub_data["last_value"] = result
                        await sub_data["callback"](result)
                
                except Exception as e:
                    print(f"Subscription error for {sub_id}: {e}")
            
            await asyncio.sleep(1)  # Poll every second
        
        self.running = False

# Example usage functions
async def example_family_setup():
    """Example of setting up a family in Convex"""
    convex = ConvexClient()
    state_manager = FamilyStateManager(convex)
    
    # Initialize family
    family_data = {
        "name": "The Johnsons",
        "members": [
            {"name": "Sarah", "role": "mom", "id": "sarah_johnson"},
            {"name": "John", "role": "dad", "id": "john_johnson"},
            {"name": "Emma", "role": "child1", "id": "emma_johnson"},
            {"name": "Max", "role": "child2", "id": "max_johnson"}
        ],
        "preferences": {
            "notification_time": "8:00 AM",
            "planning_day": "Sunday",
            "emergency_contacts": ["grandma", "neighbor"]
        }
    }
    
    family_id = await state_manager.initialize_family(family_data)
    print(f"Family created with ID: {family_id}")
    
    # Add some calendar events
    event = await state_manager.add_calendar_event({
        "title": "Emma's Volleyball Game",
        "description": "Regional championship game",
        "start_time": "2024-01-20T18:00:00",
        "end_time": "2024-01-20T20:00:00",
        "participants": ["emma_johnson", "sarah_johnson"],
        "location": "High School Gym",
        "type": "sports",
        "priority": "high"
    })
    print(f"Event added: {event}")
    
    # Add a task
    task = await state_manager.add_task({
        "title": "Take out trash",
        "description": "Weekly trash collection",
        "assigned_to": "max_johnson",
        "due_date": "2024-01-20T12:00:00",
        "priority": "normal"
    })
    print(f"Task added: {task}")
    
    # Get family stats
    stats = await state_manager.get_family_stats()
    print(f"Family stats: {stats}")
    
    await convex.close()

if __name__ == "__main__":
    # Run example
    asyncio.run(example_family_setup())