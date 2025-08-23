#!/usr/bin/env python3
"""
Test script for Gemini TTS functionality
"""
import asyncio
import json
import os
import sys
import websockets

async def test_voice_transcript():
    """Test sending a voice transcript to the WebSocket"""
    uri = "ws://localhost:8000/ws/audio"
    
    try:
        async with websockets.connect(uri) as websocket:
            print("🔌 Connected to Calypso Audio WebSocket")
            
            # Send a calendar-related transcript to test TTS
            test_transcript = "Can we schedule a doctor appointment for Max next Thursday at 3 PM?"
            
            message = {
                "action": "process_transcript",
                "transcript": test_transcript
            }
            
            print(f"🎤 Sending test transcript: {test_transcript}")
            await websocket.send(json.dumps(message))
            
            # Wait for responses
            response_count = 0
            while response_count < 3:  # Expect text response + audio data
                try:
                    response = await asyncio.wait_for(websocket.recv(), timeout=10.0)
                    data = json.loads(response)
                    response_count += 1
                    
                    if data.get("type") == "voice_response":
                        print(f"📝 Text response: {data.get('text')}")
                        print(f"🔊 Has audio: {data.get('has_audio')}")
                        print(f"🎤 Voice originated: {data.get('voice_originated')}")
                    elif data.get("type") == "audio_data":
                        audio_b64 = data.get("audio", "")
                        print(f"🔊 Received audio data: {len(audio_b64)} chars (base64)")
                        print(f"🔊 Audio format: {data.get('format')}")
                        print(f"🔊 Sample rate: {data.get('sample_rate')}")
                        
                        if audio_b64:
                            print("✅ Gemini TTS audio data received successfully!")
                        else:
                            print("❌ No audio data received")
                    else:
                        print(f"📊 Other response: {data}")
                        
                except asyncio.TimeoutError:
                    print("⏱️ Timeout waiting for response")
                    break
                except json.JSONDecodeError:
                    print(f"📄 Raw response: {response}")
            
    except Exception as e:
        print(f"❌ Connection error: {e}")

if __name__ == "__main__":
    print("🧪 Testing Gemini TTS implementation...")
    asyncio.run(test_voice_transcript())