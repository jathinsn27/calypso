#!/usr/bin/env python3
"""Enhanced Communication Protocol for Multi-Agent Family System"""

from typing import Dict, List, Any, Optional, Callable
from datetime import datetime, timedelta
from enum import Enum
import json
import asyncio
from dataclasses import dataclass, asdict, field
import uuid
from collections import defaultdict

class MessageType(Enum):
    """Enhanced message types for agent communication"""
    # Core message types
    REQUEST = "request"
    RESPONSE = "response"
    NOTIFICATION = "notification"
    ALERT = "alert"
    UPDATE = "update"
    QUERY = "query"
    CONFIRMATION = "confirmation"
    DELEGATION = "delegation"
    BROADCAST = "broadcast"
    
    # Scenario-specific types
    SCHEDULE_CHANGE = "schedule_change"
    EMERGENCY = "emergency"
    TASK_ASSIGNMENT = "task_assignment"
    HELP_REQUEST = "help_request"
    STATUS_UPDATE = "status_update"
    COORDINATION = "coordination"
    CONFLICT_RESOLUTION = "conflict_resolution"

class Priority(Enum):
    """Message priority levels"""
    EMERGENCY = "emergency"  # Immediate attention required
    HIGH = "high"           # Important, handle soon
    NORMAL = "normal"       # Regular priority
    LOW = "low"            # Can be deferred
    BACKGROUND = "background"  # Process when idle

class CommunicationChannel(Enum):
    """Communication channels for family"""
    INTERNAL = "internal"    # Agent-to-agent
    SMS = "sms"             # Text message
    EMAIL = "email"         # Email notification
    APP_PUSH = "app_push"   # Mobile app notification
    VOICE = "voice"         # Phone call for emergencies
    CALENDAR = "calendar"   # Calendar update
    WEBHOOK = "webhook"     # External service webhook
    REALTIME = "realtime"   # Real-time websocket

@dataclass
class AgentMessage:
    """Enhanced message format for agent communication"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    sender: str = ""
    recipients: List[str] = field(default_factory=list)  # Multiple recipients
    message_type: MessageType = MessageType.REQUEST
    priority: Priority = Priority.NORMAL
    subject: str = ""
    content: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)
    requires_response: bool = False
    response_deadline: Optional[datetime] = None
    channels: List[CommunicationChannel] = field(default_factory=lambda: [CommunicationChannel.INTERNAL])
    metadata: Dict[str, Any] = field(default_factory=dict)
    parent_message_id: Optional[str] = None  # For threading
    scenario_context: Optional[str] = None  # Link to scenario
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert message to dictionary"""
        data = asdict(self)
        data['message_type'] = self.message_type.value
        data['priority'] = self.priority.value
        data['channels'] = [ch.value for ch in self.channels]
        data['timestamp'] = self.timestamp.isoformat()
        if self.response_deadline:
            data['response_deadline'] = self.response_deadline.isoformat()
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'AgentMessage':
        """Create message from dictionary"""
        data['message_type'] = MessageType(data['message_type'])
        data['priority'] = Priority(data['priority'])
        data['channels'] = [CommunicationChannel(ch) for ch in data.get('channels', ['internal'])]
        data['timestamp'] = datetime.fromisoformat(data['timestamp'])
        if data.get('response_deadline'):
            data['response_deadline'] = datetime.fromisoformat(data['response_deadline'])
        return cls(**data)

@dataclass
class ConversationThread:
    """Represents a conversation thread between agents"""
    thread_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    participants: List[str] = field(default_factory=list)
    subject: str = ""
    messages: List[AgentMessage] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    last_activity: datetime = field(default_factory=datetime.now)
    status: str = "active"  # active, resolved, archived
    scenario_id: Optional[str] = None

class MessageRouter:
    """Routes messages between agents efficiently"""
    
    def __init__(self):
        self.routes: Dict[str, List[Callable]] = defaultdict(list)
        self.message_queue: asyncio.Queue = asyncio.Queue()
        self.processing = False
        
    def register_handler(self, agent_id: str, handler: Callable):
        """Register a message handler for an agent"""
        self.routes[agent_id].append(handler)
    
    def unregister_handler(self, agent_id: str, handler: Callable):
        """Unregister a message handler"""
        if agent_id in self.routes and handler in self.routes[agent_id]:
            self.routes[agent_id].remove(handler)
    
    async def route_message(self, message: AgentMessage):
        """Route message to appropriate handlers"""
        await self.message_queue.put(message)
        
        if not self.processing:
            asyncio.create_task(self._process_queue())
    
    async def _process_queue(self):
        """Process messages in queue"""
        self.processing = True
        
        while not self.message_queue.empty():
            message = await self.message_queue.get()
            
            # Route to all recipients
            for recipient in message.recipients:
                if recipient in self.routes:
                    for handler in self.routes[recipient]:
                        try:
                            await handler(message)
                        except Exception as e:
                            print(f"Handler error for {recipient}: {e}")
            
            # Special handling for broadcasts
            if "all" in message.recipients or "family" in message.recipients:
                for agent_id, handlers in self.routes.items():
                    for handler in handlers:
                        try:
                            await handler(message)
                        except Exception as e:
                            print(f"Broadcast handler error for {agent_id}: {e}")
        
        self.processing = False

class EnhancedCommunicationProtocol:
    """Enhanced protocol for multi-agent family communication"""
    
    def __init__(self):
        self.router = MessageRouter()
        self.threads: Dict[str, ConversationThread] = {}
        self.message_history: List[AgentMessage] = []
        self.pending_responses: Dict[str, AgentMessage] = {}
        
        # Agent groups for targeted communication
        self.agent_groups = {
            "family": ["mom", "dad", "child1", "child2", "orchestrator"],
            "parents": ["mom", "dad"],
            "children": ["child1", "child2"],
            "adults": ["mom", "dad", "orchestrator"],
            "emergency_responders": ["mom", "dad", "orchestrator"]
        }
        
        # Channel preferences by priority and agent
        self.channel_preferences = {
            "mom": {
                Priority.EMERGENCY: [CommunicationChannel.VOICE, CommunicationChannel.SMS, CommunicationChannel.APP_PUSH],
                Priority.HIGH: [CommunicationChannel.SMS, CommunicationChannel.APP_PUSH],
                Priority.NORMAL: [CommunicationChannel.APP_PUSH, CommunicationChannel.EMAIL],
                Priority.LOW: [CommunicationChannel.EMAIL, CommunicationChannel.CALENDAR]
            },
            "dad": {
                Priority.EMERGENCY: [CommunicationChannel.VOICE, CommunicationChannel.SMS],
                Priority.HIGH: [CommunicationChannel.SMS, CommunicationChannel.APP_PUSH],
                Priority.NORMAL: [CommunicationChannel.APP_PUSH, CommunicationChannel.EMAIL],
                Priority.LOW: [CommunicationChannel.EMAIL]
            },
            "child1": {
                Priority.EMERGENCY: [CommunicationChannel.SMS, CommunicationChannel.APP_PUSH],
                Priority.HIGH: [CommunicationChannel.APP_PUSH, CommunicationChannel.SMS],
                Priority.NORMAL: [CommunicationChannel.APP_PUSH],
                Priority.LOW: [CommunicationChannel.APP_PUSH]
            },
            "child2": {
                Priority.EMERGENCY: [CommunicationChannel.SMS, CommunicationChannel.APP_PUSH],
                Priority.HIGH: [CommunicationChannel.APP_PUSH],
                Priority.NORMAL: [CommunicationChannel.APP_PUSH],
                Priority.LOW: [CommunicationChannel.APP_PUSH]
            },
            "orchestrator": {
                Priority.EMERGENCY: [CommunicationChannel.INTERNAL, CommunicationChannel.REALTIME],
                Priority.HIGH: [CommunicationChannel.INTERNAL, CommunicationChannel.REALTIME],
                Priority.NORMAL: [CommunicationChannel.INTERNAL],
                Priority.LOW: [CommunicationChannel.INTERNAL]
            }
        }
    
    def create_message(
        self,
        sender: str,
        recipients: List[str],
        subject: str,
        content: Dict[str, Any],
        message_type: MessageType = MessageType.REQUEST,
        priority: Priority = Priority.NORMAL,
        requires_response: bool = False,
        response_deadline: Optional[datetime] = None,
        scenario_context: Optional[str] = None
    ) -> AgentMessage:
        """Create a new enhanced message"""
        
        # Expand group recipients
        expanded_recipients = []
        for recipient in recipients:
            if recipient in self.agent_groups:
                expanded_recipients.extend(self.agent_groups[recipient])
            else:
                expanded_recipients.append(recipient)
        
        # Remove duplicates
        expanded_recipients = list(set(expanded_recipients))
        
        # Determine channels based on priority and recipients
        channels = self._determine_channels(expanded_recipients, priority)
        
        message = AgentMessage(
            sender=sender,
            recipients=expanded_recipients,
            message_type=message_type,
            priority=priority,
            subject=subject,
            content=content,
            requires_response=requires_response,
            response_deadline=response_deadline,
            channels=channels,
            scenario_context=scenario_context
        )
        
        return message
    
    def _determine_channels(self, recipients: List[str], priority: Priority) -> List[CommunicationChannel]:
        """Determine optimal channels for message delivery"""
        channels = set()
        
        for recipient in recipients:
            if recipient in self.channel_preferences:
                prefs = self.channel_preferences[recipient].get(priority, [CommunicationChannel.INTERNAL])
                channels.update(prefs)
        
        return list(channels)
    
    async def send_message(self, message: AgentMessage) -> bool:
        """Send message through appropriate channels"""
        # Add to history
        self.message_history.append(message)
        
        # Track if response needed
        if message.requires_response:
            self.pending_responses[message.id] = message
            
            # Set up deadline monitoring
            if message.response_deadline:
                asyncio.create_task(self._monitor_deadline(message))
        
        # Route through internal system
        await self.router.route_message(message)
        
        # Send through external channels
        for channel in message.channels:
            if channel != CommunicationChannel.INTERNAL:
                await self._send_external(message, channel)
        
        return True
    
    async def _send_external(self, message: AgentMessage, channel: CommunicationChannel):
        """Send message through external channel"""
        # In production, integrate with real services
        print(f"[{channel.value.upper()}] {message.sender} → {', '.join(message.recipients)}: {message.subject}")
        
        if channel == CommunicationChannel.SMS:
            await self._send_sms(message)
        elif channel == CommunicationChannel.EMAIL:
            await self._send_email(message)
        elif channel == CommunicationChannel.APP_PUSH:
            await self._send_push(message)
        elif channel == CommunicationChannel.VOICE:
            await self._make_call(message)
        elif channel == CommunicationChannel.CALENDAR:
            await self._update_calendar(message)
        elif channel == CommunicationChannel.WEBHOOK:
            await self._call_webhook(message)
        elif channel == CommunicationChannel.REALTIME:
            await self._send_realtime(message)
    
    async def _send_sms(self, message: AgentMessage):
        """Send SMS notification"""
        # Mock implementation
        for recipient in message.recipients:
            print(f"  SMS to {recipient}: {message.subject[:50]}")
    
    async def _send_email(self, message: AgentMessage):
        """Send email notification"""
        # Mock implementation
        for recipient in message.recipients:
            print(f"  Email to {recipient}: {message.subject}")
    
    async def _send_push(self, message: AgentMessage):
        """Send push notification"""
        # Mock implementation
        for recipient in message.recipients:
            print(f"  Push to {recipient}: {message.subject}")
    
    async def _make_call(self, message: AgentMessage):
        """Make voice call for emergency"""
        # Mock implementation
        for recipient in message.recipients:
            print(f"  📞 CALLING {recipient}: {message.subject}")
    
    async def _update_calendar(self, message: AgentMessage):
        """Update calendar with message content"""
        # Mock implementation
        print(f"  📅 Calendar updated: {message.subject}")
    
    async def _call_webhook(self, message: AgentMessage):
        """Call external webhook"""
        # Mock implementation
        print(f"  🔗 Webhook called: {message.metadata.get('webhook_url', 'N/A')}")
    
    async def _send_realtime(self, message: AgentMessage):
        """Send real-time update"""
        # Mock implementation
        print(f"  ⚡ Real-time update: {message.subject}")
    
    async def _monitor_deadline(self, message: AgentMessage):
        """Monitor message response deadline"""
        if not message.response_deadline:
            return
        
        # Wait until deadline
        wait_time = (message.response_deadline - datetime.now()).total_seconds()
        if wait_time > 0:
            await asyncio.sleep(wait_time)
        
        # Check if response received
        if message.id in self.pending_responses:
            # Send escalation
            escalation = self.create_message(
                sender="orchestrator",
                recipients=message.recipients,
                subject=f"⚠️ Response overdue: {message.subject}",
                content={
                    "original_message": message.to_dict(),
                    "deadline_exceeded": True
                },
                message_type=MessageType.ALERT,
                priority=Priority.HIGH
            )
            await self.send_message(escalation)
    
    async def send_response(self, original_message_id: str, response_content: Dict[str, Any], responder: str) -> bool:
        """Send response to a message"""
        if original_message_id not in self.pending_responses:
            return False
        
        original = self.pending_responses[original_message_id]
        
        response = self.create_message(
            sender=responder,
            recipients=[original.sender],
            subject=f"Re: {original.subject}",
            content=response_content,
            message_type=MessageType.RESPONSE,
            priority=Priority.NORMAL,
            scenario_context=original.scenario_context
        )
        response.parent_message_id = original_message_id
        
        # Remove from pending
        del self.pending_responses[original_message_id]
        
        await self.send_message(response)
        return True
    
    def create_thread(self, subject: str, participants: List[str], scenario_id: Optional[str] = None) -> ConversationThread:
        """Create a new conversation thread"""
        thread = ConversationThread(
            subject=subject,
            participants=participants,
            scenario_id=scenario_id
        )
        self.threads[thread.thread_id] = thread
        return thread
    
    def add_to_thread(self, thread_id: str, message: AgentMessage) -> bool:
        """Add message to existing thread"""
        if thread_id not in self.threads:
            return False
        
        thread = self.threads[thread_id]
        thread.messages.append(message)
        thread.last_activity = datetime.now()
        return True
    
    def get_thread(self, thread_id: str) -> Optional[ConversationThread]:
        """Get conversation thread"""
        return self.threads.get(thread_id)
    
    def get_active_threads(self) -> List[ConversationThread]:
        """Get all active conversation threads"""
        return [t for t in self.threads.values() if t.status == "active"]
    
    async def broadcast_emergency(self, subject: str, content: Dict[str, Any], sender: str = "orchestrator") -> AgentMessage:
        """Broadcast emergency to all family members"""
        message = self.create_message(
            sender=sender,
            recipients=["emergency_responders"],
            subject=f"🚨 EMERGENCY: {subject}",
            content=content,
            message_type=MessageType.EMERGENCY,
            priority=Priority.EMERGENCY,
            requires_response=True,
            response_deadline=datetime.now() + timedelta(minutes=2)
        )
        
        await self.send_message(message)
        return message
    
    async def coordinate_agents(self, coordination_request: Dict[str, Any]) -> ConversationThread:
        """Coordinate multiple agents for a task"""
        thread = self.create_thread(
            subject=coordination_request.get("subject", "Coordination Request"),
            participants=coordination_request.get("participants", ["orchestrator"]),
            scenario_id=coordination_request.get("scenario_id")
        )
        
        # Send initial coordination message
        message = self.create_message(
            sender="orchestrator",
            recipients=thread.participants,
            subject=thread.subject,
            content=coordination_request,
            message_type=MessageType.COORDINATION,
            priority=coordination_request.get("priority", Priority.NORMAL),
            scenario_context=thread.scenario_id
        )
        
        self.add_to_thread(thread.thread_id, message)
        await self.send_message(message)
        
        return thread
    
    def get_communication_metrics(self) -> Dict[str, Any]:
        """Get communication system metrics"""
        now = datetime.now()
        last_hour = now - timedelta(hours=1)
        last_day = now - timedelta(days=1)
        
        metrics = {
            "total_messages": len(self.message_history),
            "pending_responses": len(self.pending_responses),
            "active_threads": len(self.get_active_threads()),
            "messages_last_hour": len([m for m in self.message_history if m.timestamp >= last_hour]),
            "messages_last_day": len([m for m in self.message_history if m.timestamp >= last_day]),
            "by_priority": {},
            "by_type": {},
            "by_channel": {},
            "average_response_time": None
        }
        
        # Count by priority
        for priority in Priority:
            metrics["by_priority"][priority.value] = len(
                [m for m in self.message_history if m.priority == priority]
            )
        
        # Count by type
        for msg_type in MessageType:
            metrics["by_type"][msg_type.value] = len(
                [m for m in self.message_history if m.message_type == msg_type]
            )
        
        # Count by channel
        for channel in CommunicationChannel:
            metrics["by_channel"][channel.value] = len(
                [m for m in self.message_history if channel in m.channels]
            )
        
        return metrics