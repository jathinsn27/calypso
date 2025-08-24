#!/usr/bin/env python3
"""Gemini Voice Module for real-time audio streaming and processing."""

import asyncio
import json
import logging
from typing import Optional, Callable, Dict, Any
import google.generativeai as genai
from google.generativeai.types import LiveConnectSession
import websockets
from websockets.server import WebSocketServerProtocol
import base64
import io
import wave
import numpy as np

logger = logging.getLogger(__name__)

class GeminiVoiceManager:
    """Manages real-time voice interactions using Gemini LiveConnect."""
    
    def __init__(self, api_key: str):
        """Initialize the Gemini Voice Manager.
        
        Args:
            api_key: Google Gemini API key
        """
        self.api_key = api_key
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-2.0-flash-exp')
        self.active_sessions: Dict[str, LiveConnectSession] = {}
        self.audio_callbacks: Dict[str, Callable] = {}
        
    async def create_session(self, session_id: str, user_id: str, family_id: str) -> bool:
        """Create a new Gemini LiveConnect session.
        
        Args:
            session_id: Unique session identifier
            user_id: User ID for the session
            family_id: Family ID for context
            
        Returns:
            True if session created successfully
        """
        try:
            # Initialize Gemini LiveConnect session
            session = self.model.start_live_connect(
                config={
                    "audio": {
                        "encoding": "LINEAR16",
                        "sample_rate": 16000,
                        "channels": 1
                    }
                }
            )
            
            self.active_sessions[session_id] = session
            logger.info(f"Created Gemini session {session_id} for user {user_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to create Gemini session: {e}")
            return False
    
    async def close_session(self, session_id: str) -> bool:
        """Close an active Gemini session.
        
        Args:
            session_id: Session identifier to close
            
        Returns:
            True if session closed successfully
        """
        try:
            if session_id in self.active_sessions:
                session = self.active_sessions[session_id]
                await session.close()
                del self.active_sessions[session_id]
                logger.info(f"Closed Gemini session {session_id}")
                return True
            return False
            
        except Exception as e:
            logger.error(f"Failed to close Gemini session {session_id}: {e}")
            return False
    
    async def process_audio_input(self, session_id: str, audio_data: bytes) -> Optional[str]:
        """Process incoming audio and get Gemini's response.
        
        Args:
            session_id: Active session identifier
            audio_data: Raw audio bytes in LINEAR16 format
            
        Returns:
            Gemini's text response or None if error
        """
        try:
            if session_id not in self.active_sessions:
                logger.error(f"Session {session_id} not found")
                return None
                
            session = self.active_sessions[session_id]
            
            # Send audio to Gemini
            response = await session.send_audio(audio_data)
            
            if response and hasattr(response, 'text'):
                return response.text
            return None
            
        except Exception as e:
            logger.error(f"Error processing audio in session {session_id}: {e}")
            return None
    
    async def get_audio_response(self, session_id: str, text: str) -> Optional[bytes]:
        """Get Gemini's audio response for given text.
        
        Args:
            session_id: Active session identifier
            text: Text to convert to speech
            
        Returns:
            Audio bytes or None if error
        """
        try:
            if session_id not in self.active_sessions:
                logger.error(f"Session {session_id} not found")
                return None
                
            session = self.active_sessions[session_id]
            
            # Request audio response from Gemini
            response = await session.send_text(text)
            
            if response and hasattr(response, 'audio'):
                return response.audio
            return None
            
        except Exception as e:
            logger.error(f"Error getting audio response in session {session_id}: {e}")
            return None
    
    def set_audio_callback(self, session_id: str, callback: Callable[[bytes], None]):
        """Set callback for audio output.
        
        Args:
            session_id: Session identifier
            callback: Function to call with audio data
        """
        self.audio_callbacks[session_id] = callback
    
    async def handle_websocket_connection(self, websocket: WebSocketServerProtocol, session_id: str):
        """Handle WebSocket connection for real-time audio streaming.
        
        Args:
            websocket: WebSocket connection
            session_id: Session identifier
        """
        try:
            async for message in websocket:
                try:
                    data = json.loads(message)
                    message_type = data.get('type')
                    
                    if message_type == 'audio_input':
                        # Process incoming audio
                        audio_data = base64.b64decode(data['audio'])
                        response_text = await self.process_audio_input(session_id, audio_data)
                        
                        if response_text:
                            # Get audio response
                            audio_response = await self.get_audio_response(session_id, response_text)
                            
                            if audio_response:
                                # Send audio response back
                                await websocket.send(json.dumps({
                                    'type': 'audio_output',
                                    'audio': base64.b64encode(audio_response).decode('utf-8'),
                                    'text': response_text
                                }))
                    
                    elif message_type == 'text_input':
                        # Process text input and get audio response
                        text = data['text']
                        audio_response = await self.get_audio_response(session_id, text)
                        
                        if audio_response:
                            await websocket.send(json.dumps({
                                'type': 'audio_output',
                                'audio': base64.b64encode(audio_response).decode('utf-8'),
                                'text': text
                            }))
                    
                    elif message_type == 'ping':
                        # Keep connection alive
                        await websocket.send(json.dumps({'type': 'pong'}))
                        
                except json.JSONDecodeError:
                    logger.error(f"Invalid JSON received in session {session_id}")
                except Exception as e:
                    logger.error(f"Error processing message in session {session_id}: {e}")
                    
        except websockets.exceptions.ConnectionClosed:
            logger.info(f"WebSocket connection closed for session {session_id}")
        except Exception as e:
            logger.error(f"WebSocket error in session {session_id}: {e}")
        finally:
            await self.close_session(session_id)
    
    def get_session_info(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get information about an active session.
        
        Args:
            session_id: Session identifier
            
        Returns:
            Session information or None if not found
        """
        if session_id in self.active_sessions:
            return {
                'session_id': session_id,
                'active': True,
                'created_at': getattr(self.active_sessions[session_id], 'created_at', None)
            }
        return None
    
    def list_active_sessions(self) -> Dict[str, Dict[str, Any]]:
        """Get information about all active sessions.
        
        Returns:
            Dictionary of session information
        """
        return {
            session_id: self.get_session_info(session_id)
            for session_id in self.active_sessions.keys()
        }
