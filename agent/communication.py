"""Communication protocols and message handling for FamilyFlow"""

from typing import Dict, List, Any, Optional, Callable
from datetime import datetime
from enum import Enum
import asyncio
import json
from models import AgentMessage, CoordinationResponse, PickupArrangement
from database import ConvexDatabase

class MessagePriority(Enum):
    """Message priority levels"""
    URGENT = "urgent"
    HIGH = "high"
    NORMAL = "normal"
    LOW = "low"

class MessageType(Enum):
    """Types of messages in the system"""
    SCHEDULE_CHANGE = "schedule_change"
    AVAILABILITY_QUERY = "availability_query"
    AVAILABILITY_RESPONSE = "availability_response"
    COORDINATION_REQUEST = "coordination_request"
    COORDINATION_RESPONSE = "coordination_response"
    CONFIRMATION_REQUEST = "confirmation_request"
    CONFIRMATION_RESPONSE = "confirmation_response"
    NOTIFICATION = "notification"
    STATUS_UPDATE = "status_update"
    ERROR = "error"

class CommunicationProtocol:
    """Manages communication between agents in FamilyFlow"""
    
    def __init__(self, database: Optional[ConvexDatabase] = None):
        """Initialize communication protocol"""
        self.db = database or ConvexDatabase()
        self.message_handlers: Dict[str, List[Callable]] = {}
        self.active_conversations: Dict[str, Dict] = {}
        self.response_timeout = 180  # 3 minutes in seconds
    
    def register_handler(self, message_type: str, handler: Callable):
        """Register a handler for a specific message type"""
        if message_type not in self.message_handlers:
            self.message_handlers[message_type] = []
        self.message_handlers[message_type].append(handler)
    
    async def send_message(self, sender_id: str, recipient_id: str,
                          message_type: MessageType, content: Dict[str, Any],
                          priority: MessagePriority = MessagePriority.NORMAL,
                          requires_response: bool = False) -> str:
        """
        Send a message from one agent to another
        
        Args:
            sender_id: ID of sending agent
            recipient_id: ID of receiving agent
            message_type: Type of message
            content: Message content
            priority: Message priority
            requires_response: Whether a response is required
        
        Returns:
            Message ID
        """
        message = AgentMessage(
            sender_id=sender_id,
            recipient_id=recipient_id,
            message_type=message_type.value,
            content=content,
            priority=priority.value,
            requires_response=requires_response
        )
        
        message_id = self.db.send_agent_message(message)
        
        # Track conversation if response required
        if requires_response:
            self.active_conversations[message_id] = {
                'sender': sender_id,
                'recipient': recipient_id,
                'sent_time': datetime.now(),
                'status': 'awaiting_response'
            }
        
        # Trigger handlers asynchronously
        await self._trigger_handlers(message_type.value, message)
        
        return message_id
    
    async def broadcast_message(self, sender_id: str, recipient_ids: List[str],
                               message_type: MessageType, content: Dict[str, Any],
                               priority: MessagePriority = MessagePriority.NORMAL) -> List[str]:
        """
        Broadcast a message to multiple recipients
        
        Args:
            sender_id: ID of sending agent
            recipient_ids: List of recipient IDs
            message_type: Type of message
            content: Message content
            priority: Message priority
        
        Returns:
            List of message IDs
        """
        message_ids = []
        
        for recipient_id in recipient_ids:
            message_id = await self.send_message(
                sender_id, recipient_id, message_type, 
                content, priority, requires_response=False
            )
            message_ids.append(message_id)
        
        return message_ids
    
    async def request_confirmation(self, sender_id: str, recipient_id: str,
                                  request_content: Dict[str, Any],
                                  timeout_seconds: int = 180) -> Optional[Dict]:
        """
        Send a confirmation request and wait for response
        
        Args:
            sender_id: ID of requesting agent
            recipient_id: ID of agent to confirm
            request_content: Content of confirmation request
            timeout_seconds: Timeout for response
        
        Returns:
            Confirmation response or None if timeout
        """
        message_id = await self.send_message(
            sender_id, recipient_id,
            MessageType.CONFIRMATION_REQUEST,
            request_content,
            MessagePriority.HIGH,
            requires_response=True
        )
        
        # Wait for response
        response = await self._wait_for_response(message_id, timeout_seconds)
        
        return response
    
    async def query_availability(self, coordinator_id: str, 
                                parent_ids: List[str],
                                time_window: Dict[str, Any]) -> Dict[str, Dict]:
        """
        Query multiple parents for availability
        
        Args:
            coordinator_id: ID of coordinator making query
            parent_ids: List of parent IDs to query
            time_window: Time window for availability check
        
        Returns:
            Dictionary of parent responses
        """
        responses = {}
        query_tasks = []
        
        for parent_id in parent_ids:
            task = self._query_single_parent(
                coordinator_id, parent_id, time_window
            )
            query_tasks.append(task)
        
        # Execute queries in parallel
        results = await asyncio.gather(*query_tasks, return_exceptions=True)
        
        for parent_id, result in zip(parent_ids, results):
            if isinstance(result, Exception):
                responses[parent_id] = {
                    'available': False,
                    'error': str(result)
                }
            else:
                responses[parent_id] = result
        
        return responses
    
    async def _query_single_parent(self, coordinator_id: str,
                                  parent_id: str,
                                  time_window: Dict[str, Any]) -> Dict:
        """Query a single parent for availability"""
        message_id = await self.send_message(
            coordinator_id, parent_id,
            MessageType.AVAILABILITY_QUERY,
            time_window,
            MessagePriority.HIGH,
            requires_response=True
        )
        
        response = await self._wait_for_response(message_id, 60)  # 1 minute timeout
        
        if response:
            return response['content']
        else:
            return {'available': False, 'reason': 'No response'}
    
    async def negotiate_pickup(self, coordinator_id: str,
                              arrangement: PickupArrangement,
                              parent_ids: List[str]) -> CoordinationResponse:
        """
        Negotiate pickup arrangement with parents
        
        Args:
            coordinator_id: ID of coordinator
            arrangement: Proposed pickup arrangement
            parent_ids: List of parent IDs in priority order
        
        Returns:
            Final coordination response
        """
        for parent_id in parent_ids:
            # Send coordination request
            message_id = await self.send_message(
                coordinator_id, parent_id,
                MessageType.COORDINATION_REQUEST,
                arrangement.dict(),
                MessagePriority.URGENT,
                requires_response=True
            )
            
            # Wait for response
            response = await self._wait_for_response(message_id, 120)  # 2 minutes
            
            if response and response['content'].get('accepted'):
                # Parent accepted, create confirmation
                arrangement.assigned_to = parent_id
                arrangement.confirmed = True
                
                return CoordinationResponse(
                    request_id=message_id,
                    proposed_arrangement=arrangement,
                    confidence_score=0.95,
                    reasoning=f"Pickup confirmed by {parent_id}",
                    requires_confirmation=False
                )
        
        # No parent available, return with alternatives
        return CoordinationResponse(
            request_id="",
            proposed_arrangement=arrangement,
            alternatives=[],
            confidence_score=0.3,
            reasoning="No parent confirmed availability",
            requires_confirmation=True
        )
    
    async def send_status_update(self, agent_id: str,
                                status: str,
                                details: Dict[str, Any]):
        """
        Send a status update to interested parties
        
        Args:
            agent_id: ID of agent sending update
            status: Status message
            details: Additional details
        """
        # Determine recipients based on agent role
        recipients = self._get_status_recipients(agent_id)
        
        await self.broadcast_message(
            agent_id, recipients,
            MessageType.STATUS_UPDATE,
            {'status': status, 'details': details},
            MessagePriority.NORMAL
        )
    
    async def handle_emergency(self, coordinator_id: str,
                              emergency_details: Dict[str, Any]) -> Dict:
        """
        Handle emergency communication protocol
        
        Args:
            coordinator_id: ID of coordinator
            emergency_details: Details of emergency
        
        Returns:
            Emergency response summary
        """
        # Get all parent IDs
        parent_ids = emergency_details.get('parent_ids', [])
        
        # Broadcast emergency to all parents
        await self.broadcast_message(
            coordinator_id, parent_ids,
            MessageType.SCHEDULE_CHANGE,
            {
                'type': 'emergency',
                'details': emergency_details,
                'action_required': True
            },
            MessagePriority.URGENT
        )
        
        # Query all parents simultaneously
        responses = await self.query_availability(
            coordinator_id, parent_ids, 
            {'emergency': True, 'immediate': True}
        )
        
        # Find first available parent
        for parent_id, response in responses.items():
            if response.get('available'):
                return {
                    'handled': True,
                    'assigned_to': parent_id,
                    'response_time': 'immediate'
                }
        
        return {
            'handled': False,
            'reason': 'No parent immediately available',
            'backup_required': True
        }
    
    async def _wait_for_response(self, message_id: str, 
                                timeout_seconds: int) -> Optional[Dict]:
        """Wait for a response to a message"""
        start_time = datetime.now()
        
        while (datetime.now() - start_time).seconds < timeout_seconds:
            # Check for response in database
            messages = self.db.get_unprocessed_messages(message_id)
            
            for message in messages:
                if message.message_type == MessageType.CONFIRMATION_RESPONSE.value:
                    self.db.mark_message_processed(message.id)
                    return {
                        'message_id': message.id,
                        'content': message.content,
                        'sender': message.sender_id
                    }
            
            await asyncio.sleep(5)  # Check every 5 seconds
        
        return None
    
    async def _trigger_handlers(self, message_type: str, message: AgentMessage):
        """Trigger registered handlers for a message type"""
        handlers = self.message_handlers.get(message_type, [])
        
        for handler in handlers:
            try:
                if asyncio.iscoroutinefunction(handler):
                    await handler(message)
                else:
                    handler(message)
            except Exception as e:
                print(f"Error in message handler: {e}")
    
    def _get_status_recipients(self, agent_id: str) -> List[str]:
        """Determine recipients for status updates based on agent role"""
        # In a real implementation, this would query the database
        # For now, return a default list
        if 'child' in agent_id:
            return ['coordinator', 'parent_mom', 'parent_dad']
        elif 'parent' in agent_id:
            return ['coordinator']
        else:
            return ['parent_mom', 'parent_dad']
    
    def get_conversation_status(self, message_id: str) -> Optional[Dict]:
        """Get the status of an active conversation"""
        return self.active_conversations.get(message_id)
    
    def close_conversation(self, message_id: str):
        """Close an active conversation"""
        if message_id in self.active_conversations:
            self.active_conversations[message_id]['status'] = 'closed'
            self.active_conversations[message_id]['closed_time'] = datetime.now()