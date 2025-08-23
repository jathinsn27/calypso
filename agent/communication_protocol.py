"""Communication Protocol for Agent Interactions"""

from typing import Dict, List, Any, Optional
from datetime import datetime
from enum import Enum
import json
import asyncio
from dataclasses import dataclass, asdict

class MessageType(Enum):
    """Types of messages between agents"""
    REQUEST = "request"
    RESPONSE = "response"
    NOTIFICATION = "notification"
    ALERT = "alert"
    UPDATE = "update"
    QUERY = "query"
    CONFIRMATION = "confirmation"
    DELEGATION = "delegation"
    BROADCAST = "broadcast"

class Priority(Enum):
    """Message priority levels"""
    EMERGENCY = "emergency"  # Immediate attention required
    HIGH = "high"           # Important, handle soon
    NORMAL = "normal"       # Regular priority
    LOW = "low"            # Can be deferred

class CommunicationChannel(Enum):
    """Communication channels for family"""
    INTERNAL = "internal"    # Agent-to-agent
    SMS = "sms"             # Text message
    EMAIL = "email"         # Email notification
    APP_PUSH = "app_push"   # Mobile app notification
    VOICE = "voice"         # Phone call for emergencies
    CALENDAR = "calendar"   # Calendar update

@dataclass
class Message:
    """Standard message format for agent communication"""
    id: str
    sender: str
    recipient: str  # Can be specific agent or "all"
    message_type: MessageType
    priority: Priority
    subject: str
    content: Dict[str, Any]
    timestamp: datetime
    requires_response: bool = False
    response_deadline: Optional[datetime] = None
    channel: CommunicationChannel = CommunicationChannel.INTERNAL
    metadata: Dict[str, Any] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert message to dictionary"""
        data = asdict(self)
        data['message_type'] = self.message_type.value
        data['priority'] = self.priority.value
        data['channel'] = self.channel.value
        data['timestamp'] = self.timestamp.isoformat()
        if self.response_deadline:
            data['response_deadline'] = self.response_deadline.isoformat()
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Message':
        """Create message from dictionary"""
        data['message_type'] = MessageType(data['message_type'])
        data['priority'] = Priority(data['priority'])
        data['channel'] = CommunicationChannel(data['channel'])
        data['timestamp'] = datetime.fromisoformat(data['timestamp'])
        if data.get('response_deadline'):
            data['response_deadline'] = datetime.fromisoformat(data['response_deadline'])
        return cls(**data)

class CommunicationProtocol:
    """Manages communication between family agents"""
    
    def __init__(self):
        self.message_queue: List[Message] = []
        self.message_history: List[Message] = []
        self.pending_responses: Dict[str, Message] = {}
        self.broadcast_channels: Dict[str, List[str]] = {
            "family": ["mom", "dad", "child1", "child2"],
            "parents": ["mom", "dad"],
            "children": ["child1", "child2"],
            "emergency": ["mom", "dad", "orchestrator"]
        }
        self.notification_preferences = {
            "mom": {
                "emergency": [CommunicationChannel.VOICE, CommunicationChannel.SMS],
                "high": [CommunicationChannel.SMS, CommunicationChannel.APP_PUSH],
                "normal": [CommunicationChannel.APP_PUSH, CommunicationChannel.EMAIL]
            },
            "dad": {
                "emergency": [CommunicationChannel.VOICE, CommunicationChannel.SMS],
                "high": [CommunicationChannel.SMS, CommunicationChannel.APP_PUSH],
                "normal": [CommunicationChannel.APP_PUSH, CommunicationChannel.EMAIL]
            },
            "child1": {
                "emergency": [CommunicationChannel.SMS],
                "high": [CommunicationChannel.SMS, CommunicationChannel.APP_PUSH],
                "normal": [CommunicationChannel.APP_PUSH]
            },
            "child2": {
                "emergency": [CommunicationChannel.SMS],
                "high": [CommunicationChannel.APP_PUSH],
                "normal": [CommunicationChannel.APP_PUSH]
            }
        }
    
    def create_message(
        self,
        sender: str,
        recipient: str,
        subject: str,
        content: Dict[str, Any],
        message_type: MessageType = MessageType.REQUEST,
        priority: Priority = Priority.NORMAL,
        requires_response: bool = False,
        response_deadline: Optional[datetime] = None
    ) -> Message:
        """Create a new message"""
        import uuid
        
        message = Message(
            id=str(uuid.uuid4()),
            sender=sender,
            recipient=recipient,
            message_type=message_type,
            priority=priority,
            subject=subject,
            content=content,
            timestamp=datetime.now(),
            requires_response=requires_response,
            response_deadline=response_deadline
        )
        
        # Determine communication channel based on priority
        if priority == Priority.EMERGENCY:
            message.channel = CommunicationChannel.VOICE
        elif priority == Priority.HIGH:
            message.channel = CommunicationChannel.SMS
        else:
            message.channel = CommunicationChannel.INTERNAL
        
        return message
    
    def send_message(self, message: Message) -> bool:
        """Send a message through the appropriate channel"""
        # Add to queue
        self.message_queue.append(message)
        
        # Route based on recipient
        if message.recipient == "all":
            return self.broadcast_message(message, "family")
        elif message.recipient in ["parents", "children", "emergency"]:
            return self.broadcast_message(message, message.recipient)
        else:
            return self.route_message(message)
    
    def broadcast_message(self, message: Message, group: str) -> bool:
        """Broadcast message to a group"""
        recipients = self.broadcast_channels.get(group, [])
        
        for recipient in recipients:
            individual_message = Message(
                id=f"{message.id}_{recipient}",
                sender=message.sender,
                recipient=recipient,
                message_type=message.message_type,
                priority=message.priority,
                subject=message.subject,
                content=message.content,
                timestamp=message.timestamp,
                requires_response=message.requires_response,
                response_deadline=message.response_deadline,
                channel=message.channel,
                metadata={"broadcast_group": group, "original_id": message.id}
            )
            self.route_message(individual_message)
        
        return True
    
    def route_message(self, message: Message) -> bool:
        """Route message to specific recipient"""
        # Log message
        self.message_history.append(message)
        
        # Track if response needed
        if message.requires_response:
            self.pending_responses[message.id] = message
        
        # Get notification preferences
        if message.recipient in self.notification_preferences:
            prefs = self.notification_preferences[message.recipient]
            channels = prefs.get(message.priority.value, [CommunicationChannel.INTERNAL])
            
            # Send through preferred channels
            for channel in channels:
                self._send_via_channel(message, channel)
        
        return True
    
    def _send_via_channel(self, message: Message, channel: CommunicationChannel):
        """Send message through specific channel (mock implementation)"""
        # In production, this would integrate with actual communication services
        print(f"[{channel.value.upper()}] To: {message.recipient} | {message.subject}")
        
        if channel == CommunicationChannel.SMS:
            self._send_sms(message)
        elif channel == CommunicationChannel.EMAIL:
            self._send_email(message)
        elif channel == CommunicationChannel.APP_PUSH:
            self._send_push_notification(message)
        elif channel == CommunicationChannel.VOICE:
            self._make_call(message)
        elif channel == CommunicationChannel.CALENDAR:
            self._update_calendar(message)
    
    def _send_sms(self, message: Message):
        """Mock SMS sending"""
        print(f"SMS to {message.recipient}: {message.subject[:50]}...")
    
    def _send_email(self, message: Message):
        """Mock email sending"""
        print(f"Email to {message.recipient}: Subject: {message.subject}")
    
    def _send_push_notification(self, message: Message):
        """Mock push notification"""
        print(f"Push to {message.recipient}: {message.subject}")
    
    def _make_call(self, message: Message):
        """Mock voice call for emergencies"""
        print(f"CALLING {message.recipient}: EMERGENCY - {message.subject}")
    
    def _update_calendar(self, message: Message):
        """Mock calendar update"""
        print(f"Calendar update for {message.recipient}: {message.subject}")
    
    def receive_response(self, message_id: str, response: Dict[str, Any]) -> bool:
        """Process response to a message"""
        if message_id in self.pending_responses:
            original_message = self.pending_responses[message_id]
            
            # Create response message
            response_message = Message(
                id=f"response_{message_id}",
                sender=response.get("sender", "unknown"),
                recipient=original_message.sender,
                message_type=MessageType.RESPONSE,
                priority=Priority.NORMAL,
                subject=f"Re: {original_message.subject}",
                content=response,
                timestamp=datetime.now(),
                metadata={"original_message_id": message_id}
            )
            
            # Remove from pending
            del self.pending_responses[message_id]
            
            # Send response back
            return self.send_message(response_message)
        
        return False
    
    def get_pending_responses(self, agent: str = None) -> List[Message]:
        """Get messages awaiting response"""
        if agent:
            return [msg for msg in self.pending_responses.values() 
                   if msg.recipient == agent]
        return list(self.pending_responses.values())
    
    def get_message_history(
        self, 
        agent: str = None, 
        message_type: MessageType = None,
        since: datetime = None
    ) -> List[Message]:
        """Get message history with filters"""
        history = self.message_history
        
        if agent:
            history = [msg for msg in history 
                      if msg.sender == agent or msg.recipient == agent]
        
        if message_type:
            history = [msg for msg in history 
                      if msg.message_type == message_type]
        
        if since:
            history = [msg for msg in history 
                      if msg.timestamp >= since]
        
        return history
    
    def clear_old_messages(self, days: int = 7):
        """Clear messages older than specified days"""
        cutoff = datetime.now() - timedelta(days=days)
        self.message_history = [msg for msg in self.message_history 
                               if msg.timestamp >= cutoff]
    
    async def process_message_queue(self):
        """Process queued messages asynchronously"""
        while self.message_queue:
            message = self.message_queue.pop(0)
            
            # Check for deadline violations
            if message.response_deadline and datetime.now() > message.response_deadline:
                self._handle_deadline_violation(message)
            
            await asyncio.sleep(0.1)  # Prevent blocking
    
    def _handle_deadline_violation(self, message: Message):
        """Handle messages that exceeded response deadline"""
        alert = self.create_message(
            sender="orchestrator",
            recipient=message.recipient,
            subject=f"Urgent: Response needed for '{message.subject}'",
            content={
                "original_message": message.to_dict(),
                "deadline_exceeded_by": (datetime.now() - message.response_deadline).total_seconds()
            },
            message_type=MessageType.ALERT,
            priority=Priority.HIGH
        )
        self.send_message(alert)
    
    def create_emergency_broadcast(self, subject: str, content: Dict[str, Any]) -> Message:
        """Create and send emergency broadcast to all family members"""
        emergency_msg = self.create_message(
            sender="orchestrator",
            recipient="emergency",
            subject=f"🚨 EMERGENCY: {subject}",
            content=content,
            message_type=MessageType.ALERT,
            priority=Priority.EMERGENCY,
            requires_response=True,
            response_deadline=datetime.now() + timedelta(minutes=5)
        )
        
        self.send_message(emergency_msg)
        return emergency_msg
    
    def get_communication_summary(self) -> Dict[str, Any]:
        """Get summary of communication activity"""
        now = datetime.now()
        last_hour = now - timedelta(hours=1)
        last_day = now - timedelta(days=1)
        
        return {
            "total_messages": len(self.message_history),
            "pending_responses": len(self.pending_responses),
            "messages_last_hour": len([m for m in self.message_history 
                                      if m.timestamp >= last_hour]),
            "messages_last_day": len([m for m in self.message_history 
                                     if m.timestamp >= last_day]),
            "emergency_messages": len([m for m in self.message_history 
                                      if m.priority == Priority.EMERGENCY]),
            "by_type": {
                msg_type.value: len([m for m in self.message_history 
                                    if m.message_type == msg_type])
                for msg_type in MessageType
            },
            "by_agent": {
                agent: {
                    "sent": len([m for m in self.message_history if m.sender == agent]),
                    "received": len([m for m in self.message_history if m.recipient == agent])
                }
                for agent in ["mom", "dad", "child1", "child2", "orchestrator"]
            }
        }