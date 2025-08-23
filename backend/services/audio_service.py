#!/usr/bin/env python3
"""
Gemini Live API Audio Service for Calypso
Provides proactive audio interaction with family calendar awareness
"""

import os
import asyncio
import base64
import io
import traceback
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from pathlib import Path

# Optional imports for audio/video functionality
try:
    import cv2
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False
    print("⚠️  opencv-python not available - video features disabled")

try:
    import pyaudio
    PYAUDIO_AVAILABLE = True
except ImportError:
    PYAUDIO_AVAILABLE = False
    print("⚠️  pyaudio not available - audio features disabled")

try:
    import PIL.Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    print("⚠️  pillow not available - image features disabled")

try:
    import mss
    MSS_AVAILABLE = True
except ImportError:
    MSS_AVAILABLE = False
    print("⚠️  mss not available - screen capture disabled")

try:
    from google import genai
    from google.genai import types
    GENAI_AVAILABLE = True
except ImportError:
    GENAI_AVAILABLE = False
    print("❌ google-genai not available - audio service disabled")
    
    # Mock classes for when genai is not available
    class MockClient:
        def __init__(self, *args, **kwargs):
            pass
    
    genai = type('MockGenai', (), {'Client': MockClient})()
    types = type('MockTypes', (), {})()
    types.LiveConnectConfig = lambda **kwargs: None
    types.SpeechConfig = lambda **kwargs: None
    types.VoiceConfig = lambda **kwargs: None
    types.PrebuiltVoiceConfig = lambda **kwargs: None
    types.ContextWindowCompressionConfig = lambda **kwargs: None
    types.SlidingWindow = lambda **kwargs: None

# Audio configuration (only if pyaudio is available)
if PYAUDIO_AVAILABLE:
    FORMAT = pyaudio.paInt16
    CHANNELS = 1
    SEND_SAMPLE_RATE = 16000
    RECEIVE_SAMPLE_RATE = 24000
    CHUNK_SIZE = 1024
else:
    FORMAT = None
    CHANNELS = 1
    SEND_SAMPLE_RATE = 16000
    RECEIVE_SAMPLE_RATE = 24000
    CHUNK_SIZE = 1024

# Gemini model for native audio with proactive capabilities
MODEL = "models/gemini-2.5-flash-exp-native-audio-thinking-dialog"

class CalypsoAudioService:
    """
    Gemini Live API service with proactive audio for family calendar interactions
    """
    
    def __init__(self, family_context: Dict[str, Any] = None):
        self.family_context = family_context or {}
        self.client = None
        self.session = None
        self.audio_in_queue = None
        self.out_queue = None
        self.audio_stream = None
        self.is_running = False
        
        # Check if required dependencies are available
        if not GENAI_AVAILABLE:
            print("❌ Google GenAI not available - audio service will be disabled")
            self.client = None
            return
        
        if not PYAUDIO_AVAILABLE:
            print("⚠️  PyAudio not available - microphone features disabled")
        
        # Initialize Gemini client with v1alpha API for proactivity features
        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            print("⚠️  GEMINI_API_KEY environment variable not set - audio service disabled")
            self.client = None
            return
        
        try:
            self.client = genai.Client(
                http_options={"api_version": "v1alpha"},
                api_key=api_key,
            )
        except Exception as e:
            print(f"❌ Failed to initialize Gemini client: {e}")
            self.client = None
            return
        
        # Configure for proactive audio with family calendar context
        try:
            self.config = types.LiveConnectConfig(
                response_modalities=["AUDIO"],
                media_resolution="MEDIA_RESOLUTION_MEDIUM",
                speech_config=types.SpeechConfig(
                    voice_config=types.VoiceConfig(
                        prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name="Zephyr")
                    )
                ),
                context_window_compression=types.ContextWindowCompressionConfig(
                    trigger_tokens=25600,
                    sliding_window=types.SlidingWindow(target_tokens=12800),
                ),
                # Enable proactive audio - only respond when relevant to family calendar/scheduling
                proactivity={'proactive_audio': True}
            )
        except Exception as e:
            print(f"⚠️  Failed to create LiveConnectConfig: {e}")
            self.config = None
        
        # Initialize PyAudio if available
        if PYAUDIO_AVAILABLE:
            try:
                self.pya = pyaudio.PyAudio()
            except Exception as e:
                print(f"⚠️  Failed to initialize PyAudio: {e}")
                self.pya = None
        else:
            self.pya = None
        
    def _get_system_prompt(self) -> str:
        """Generate context-aware system prompt for family calendar assistance"""
        current_date = datetime.now().strftime("%A, %B %d, %Y at %I:%M %p")
        
        family_members = ["Sarah", "John", "Max", "Emma"]  # From existing Calypso system
        
        prompt = f"""You are Calypso, a proactive family AI assistant specialized in family calendar management and task coordination.

Current Context:
- Date/Time: {current_date}  
- Family Members: {', '.join(family_members)}

YOUR PROACTIVE BEHAVIOR RULES:
1. ONLY respond when you hear conversations about:
   - Scheduling appointments, meetings, events
   - Family calendar coordination
   - Task assignments and reminders  
   - School events, activities, sports schedules
   - Doctor appointments, family activities
   - Planning family time or coordination

2. IGNORE and stay silent for:
   - General conversations not related to scheduling
   - TV shows, music, background noise
   - Personal conversations unrelated to family coordination
   - Phone calls with others
   - Random discussions about weather, news, etc.

3. WHEN YOU DO RESPOND:
   - Be brief and helpful (1-2 sentences max)
   - Offer to help with scheduling or calendar management
   - Ask clarifying questions if needed for calendar events
   - Suggest optimal family member assignments based on availability
   - Provide calendar conflict warnings

4. FAMILY CALENDAR AWARENESS:
   {json.dumps(self.family_context, indent=2) if self.family_context else "No current family calendar data available"}

Remember: You are listening continuously but should only speak when the conversation is relevant to family scheduling and calendar management. Be natural and helpful when you do engage."""
        
        return prompt
    
    async def send_initial_context(self):
        """Send initial system context to establish proactive behavior"""
        system_prompt = self._get_system_prompt()
        
        # Send system message to establish context
        await self.session.send(
            input=system_prompt,
            end_of_turn=True
        )
        
    async def update_family_context(self, new_context: Dict[str, Any]):
        """Update family calendar context for proactive responses"""
        self.family_context = new_context
        
        # Send context update to session
        context_update = f"""CONTEXT UPDATE: Family calendar information has been updated:
        {json.dumps(new_context, indent=2)}
        
        Use this updated information for any calendar-related responses."""
        
        if self.session:
            await self.session.send(
                input=context_update,
                end_of_turn=True
            )
    
    async def listen_audio(self):
        """Capture audio from microphone and send to Gemini"""
        try:
            mic_info = self.pya.get_default_input_device_info()
            self.audio_stream = await asyncio.to_thread(
                self.pya.open,
                format=FORMAT,
                channels=CHANNELS,
                rate=SEND_SAMPLE_RATE,
                input=True,
                input_device_index=mic_info["index"],
                frames_per_buffer=CHUNK_SIZE,
            )
            
            print("🎤 Continuous listening started...")
            
            kwargs = {"exception_on_overflow": False} if __debug__ else {}
            
            while self.is_running:
                try:
                    data = await asyncio.to_thread(
                        self.audio_stream.read, CHUNK_SIZE, **kwargs
                    )
                    await self.out_queue.put({
                        "data": data, 
                        "mime_type": "audio/pcm"
                    })
                except Exception as e:
                    print(f"Audio capture error: {e}")
                    await asyncio.sleep(0.1)
                    
        except Exception as e:
            print(f"Failed to initialize microphone: {e}")
            
    async def send_realtime(self):
        """Send audio data to Gemini in real-time"""
        while self.is_running:
            try:
                msg = await asyncio.wait_for(self.out_queue.get(), timeout=1.0)
                if self.session:
                    await self.session.send(input=msg)
            except asyncio.TimeoutError:
                continue
            except Exception as e:
                print(f"Send realtime error: {e}")
                
    async def receive_audio(self):
        """Receive audio responses from Gemini and queue for playback"""
        while self.is_running:
            try:
                if not self.session:
                    await asyncio.sleep(0.1)
                    continue
                    
                turn = self.session.receive()
                async for response in turn:
                    if data := response.data:
                        self.audio_in_queue.put_nowait(data)
                        continue
                    if text := response.text:
                        print(f"🤖 Calypso: {text}")
                        
                # Handle interruptions by clearing audio queue
                while not self.audio_in_queue.empty():
                    try:
                        self.audio_in_queue.get_nowait()
                    except:
                        break
                        
            except Exception as e:
                print(f"Receive audio error: {e}")
                await asyncio.sleep(0.1)
                
    async def play_audio(self):
        """Play audio responses from Gemini"""
        try:
            stream = await asyncio.to_thread(
                self.pya.open,
                format=FORMAT,
                channels=CHANNELS,
                rate=RECEIVE_SAMPLE_RATE,
                output=True,
            )
            
            while self.is_running:
                try:
                    bytestream = await asyncio.wait_for(
                        self.audio_in_queue.get(), timeout=1.0
                    )
                    await asyncio.to_thread(stream.write, bytestream)
                except asyncio.TimeoutError:
                    continue
                except Exception as e:
                    print(f"Audio playback error: {e}")
                    
        except Exception as e:
            print(f"Failed to initialize audio output: {e}")
            
    async def start_service(self):
        """Start the proactive audio service"""
        try:
            print("🚀 Starting Calypso Proactive Audio Service...")
            self.is_running = True
            
            async with self.client.aio.live.connect(
                model=MODEL, 
                config=self.config
            ) as session:
                self.session = session
                
                # Initialize queues
                self.audio_in_queue = asyncio.Queue()
                self.out_queue = asyncio.Queue(maxsize=5)
                
                # Send initial context
                await self.send_initial_context()
                
                print("✅ Calypso is listening proactively...")
                print("💡 I'll only respond to family calendar and scheduling conversations")
                
                # Start all audio processing tasks
                async with asyncio.TaskGroup() as tg:
                    tg.create_task(self.send_realtime())
                    tg.create_task(self.listen_audio())
                    tg.create_task(self.receive_audio())
                    tg.create_task(self.play_audio())
                    
                    # Keep running until manually stopped
                    while self.is_running:
                        await asyncio.sleep(1)
                        
        except KeyboardInterrupt:
            print("\n🛑 Stopping Calypso Audio Service...")
        except Exception as e:
            print(f"❌ Service error: {e}")
            traceback.print_exc()
        finally:
            await self.cleanup()
            
    async def stop_service(self):
        """Stop the audio service gracefully"""
        print("🛑 Stopping proactive audio service...")
        self.is_running = False
        
    async def cleanup(self):
        """Clean up audio resources"""
        if self.audio_stream:
            try:
                self.audio_stream.stop_stream()
                self.audio_stream.close()
            except:
                pass
                
        try:
            self.pya.terminate()
        except:
            pass
            
        print("✅ Audio service cleanup completed")

# Standalone runner for testing
async def main():
    """Main runner for testing the audio service"""
    service = CalypsoAudioService()
    
    # Sample family context for testing
    test_context = {
        "current_events": [
            {"title": "Soccer Practice", "owner": "Max", "time": "3:00 PM"},
            {"title": "Parent Meeting", "owner": "Sarah", "time": "7:00 PM"}
        ],
        "family_availability": {
            "Sarah": "Available until 6:00 PM",
            "John": "Free all afternoon", 
            "Max": "Has soccer practice at 3:00 PM",
            "Emma": "Available after school"
        }
    }
    
    service.family_context = test_context
    await service.start_service()

if __name__ == "__main__":
    asyncio.run(main())