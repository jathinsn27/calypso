/**
 * Calypso Proactive Audio WebSocket Client
 * Handles continuous audio streaming with Gemini Live API via WebSocket
 */

interface AudioControlMessage {
  action: 'start_listening' | 'stop_listening' | 'update_context';
  context?: any;
}

interface AudioStatus {
  status: 'running' | 'stopped';
  listening: boolean;
  connected_clients: number;
  service_initialized: boolean;
}

export class CalypsoAudioWebSocket {
  private ws: WebSocket | null = null;
  private mediaStream: MediaStream | null = null;
  private audioContext: AudioContext | null = null;
  private processor: ScriptProcessorNode | null = null;
  private isConnected = false;
  private isListening = false;
  private reconnectAttempts = 0;
  private maxReconnectAttempts = 5;
  private reconnectDelay = 1000;

  // Event callbacks
  public onStatusChange?: (listening: boolean, connected: boolean) => void;
  public onAudioResponse?: (audioData: ArrayBuffer) => void;
  public onTextResponse?: (text: string, voiceOriginated?: boolean, messageData?: any) => void;
  public onError?: (error: string) => void;

  constructor() {
    this.setupWebSocket();
  }

  private setupWebSocket() {
    const wsUrl = `ws://localhost:8000/ws/audio`;
    
    try {
      this.ws = new WebSocket(wsUrl);
      
      this.ws.onopen = () => {
        console.log('🔌 Calypso Audio WebSocket connected');
        this.isConnected = true;
        this.reconnectAttempts = 0;
        this.onStatusChange?.(this.isListening, this.isConnected);
      };

      this.ws.onmessage = (event) => {
        try {
          const message = JSON.parse(event.data);
          console.log('📝 Received message:', message);
          
          if (message.type === 'voice_response' && message.text) {
            console.log('🤖 Received voice response:', message.text, 'voice_originated:', message.voice_originated);
            // Pass response data to handler
            this.onTextResponse?.(message.text, message.voice_originated || false, message);
          } else if (message.type === 'audio_data' && message.audio) {
            console.log('🔊 Received Gemini TTS audio data');
            // Decode base64 audio data
            const audioData = Uint8Array.from(atob(message.audio), c => c.charCodeAt(0));
            this.onAudioResponse?.(audioData.buffer);
          } else if (message.type === 'status') {
            console.log('📊 Status:', message.message);
          }
        } catch (e) {
          console.log('📝 Received raw text:', event.data);
        }
      };

      this.ws.onclose = () => {
        console.log('🔌 Audio WebSocket disconnected');
        this.isConnected = false;
        this.onStatusChange?.(this.isListening, this.isConnected);
        this.attemptReconnect();
      };

      this.ws.onerror = (error) => {
        console.error('❌ WebSocket error:', error);
        this.onError?.('WebSocket connection error');
      };

    } catch (error) {
      console.error('❌ Failed to create WebSocket:', error);
      this.onError?.('Failed to create WebSocket connection');
    }
  }

  private attemptReconnect() {
    if (this.reconnectAttempts < this.maxReconnectAttempts) {
      this.reconnectAttempts++;
      console.log(`🔄 Reconnecting... Attempt ${this.reconnectAttempts}/${this.maxReconnectAttempts}`);
      
      setTimeout(() => {
        this.setupWebSocket();
      }, this.reconnectDelay * this.reconnectAttempts);
    } else {
      console.error('❌ Max reconnection attempts reached');
      this.onError?.('Connection lost - unable to reconnect');
    }
  }

  async startListening(): Promise<boolean> {
    try {
      console.log('🎤 Starting voice recognition...');

      // Use Web Speech API for speech recognition
      if (!('webkitSpeechRecognition' in window) && !('SpeechRecognition' in window)) {
        this.onError?.('Speech recognition not supported in this browser');
        return false;
      }

      const SpeechRecognition = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
      const recognition = new SpeechRecognition();
      
      recognition.continuous = true;
      recognition.interimResults = true;
      recognition.lang = 'en-US';

      let silenceTimer: NodeJS.Timeout | null = null;
      let finalTranscript = '';

      recognition.onstart = () => {
        console.log('🎤 Speech recognition started');
        this.isListening = true;
        this.onStatusChange?.(this.isListening, this.isConnected);
        
        // Send start message to backend
        this.sendControlMessage({ action: 'start_listening' });
      };

      recognition.onresult = (event: any) => {
        let interimTranscript = '';
        
        for (let i = event.resultIndex; i < event.results.length; i++) {
          const transcript = event.results[i][0].transcript;
          if (event.results[i].isFinal) {
            finalTranscript += transcript + ' ';
          } else {
            interimTranscript = transcript;
          }
        }

        // Clear existing silence timer
        if (silenceTimer) {
          clearTimeout(silenceTimer);
        }

        // Set new silence timer - auto-process after 2 seconds of silence
        silenceTimer = setTimeout(() => {
          if (finalTranscript.trim()) {
            console.log('🎤 Processing transcript:', finalTranscript.trim());
            
            // Send transcript to backend for processing
            this.sendControlMessage({
              action: 'process_transcript',
              transcript: finalTranscript.trim()
            });
            
            finalTranscript = ''; // Clear for next input
          }
        }, 2000);
      };

      recognition.onend = () => {
        console.log('🎤 Speech recognition ended - restarting...');
        
        // Auto-restart recognition to keep listening
        if (this.isListening) {
          setTimeout(() => {
            if (this.isListening) {
              recognition.start();
            }
          }, 100);
        }
      };

      recognition.onerror = (event: any) => {
        console.error('❌ Speech recognition error:', event.error);
        if (event.error === 'not-allowed') {
          this.onError?.('Microphone access denied');
          this.isListening = false;
          this.onStatusChange?.(this.isListening, this.isConnected);
        }
      };

      // Store recognition instance for cleanup
      (this as any).recognition = recognition;
      
      // Start recognition
      recognition.start();
      
      console.log('✅ Voice recognition started');
      return true;

    } catch (error) {
      console.error('❌ Failed to start listening:', error);
      this.onError?.(`Voice recognition failed: ${error}`);
      return false;
    }
  }

  stopListening() {
    console.log('🛑 Stopping voice recognition...');
    
    this.isListening = false;

    // Stop speech recognition
    if ((this as any).recognition) {
      try {
        (this as any).recognition.stop();
        (this as any).recognition = null;
      } catch (error) {
        console.log('Speech recognition already stopped');
      }
    }

    // Send control message to stop listening
    this.sendControlMessage({ action: 'stop_listening' });
    
    this.onStatusChange?.(this.isListening, this.isConnected);
    console.log('✅ Voice recognition stopped');
  }

  updateFamilyContext(context: any) {
    console.log('📅 Updating family calendar context...');
    this.sendControlMessage({
      action: 'update_context',
      context: context,
    });
  }

  private sendControlMessage(message: AudioControlMessage) {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify(message));
    } else {
      console.warn('⚠️ WebSocket not connected, cannot send control message');
    }
  }

  async getAudioStatus(): Promise<AudioStatus | null> {
    try {
      const response = await fetch('/api/audio/status');
      return await response.json();
    } catch (error) {
      console.error('❌ Failed to get audio status:', error);
      return null;
    }
  }

  async startAudioService(): Promise<boolean> {
    try {
      const response = await fetch('/api/audio/start', { method: 'POST' });
      const result = await response.json();
      
      if (result.status === 'success') {
        console.log('✅ Proactive audio service started');
        return true;
      } else {
        this.onError?.('Failed to start audio service');
        return false;
      }
    } catch (error) {
      console.error('❌ Failed to start audio service:', error);
      this.onError?.('Failed to start audio service');
      return false;
    }
  }

  async stopAudioService(): Promise<boolean> {
    try {
      const response = await fetch('/api/audio/stop', { method: 'POST' });
      const result = await response.json();
      
      if (result.status === 'success') {
        console.log('✅ Proactive audio service stopped');
        return true;
      } else {
        this.onError?.('Failed to stop audio service');
        return false;
      }
    } catch (error) {
      console.error('❌ Failed to stop audio service:', error);
      this.onError?.('Failed to stop audio service');
      return false;
    }
  }

  disconnect() {
    this.stopListening();
    
    if (this.ws) {
      this.ws.close();
      this.ws = null;
    }
    
    this.isConnected = false;
    this.onStatusChange?.(this.isListening, this.isConnected);
    console.log('🔌 Disconnected from Calypso Audio WebSocket');
  }

  // Getters for current state
  get connected() {
    return this.isConnected;
  }

  get listening() {
    return this.isListening;
  }
}

// Audio response player utility
export class AudioResponsePlayer {
  private audioContext: AudioContext | null = null;
  private currentSource: AudioBufferSourceNode | null = null;

  constructor() {
    this.audioContext = new (window.AudioContext || (window as any).webkitAudioContext)();
  }

  async playAudioResponse(audioData: ArrayBuffer) {
    try {
      if (!this.audioContext) return;

      console.log('🔊 Playing Gemini TTS audio:', audioData.byteLength, 'bytes');

      // Stop any currently playing audio
      this.stopCurrentAudio();

      try {
        // Try to decode as audio file first (WAV, MP3, etc.)
        const audioBuffer = await this.audioContext.decodeAudioData(audioData.slice(0));
        
        // Create and play audio source
        this.currentSource = this.audioContext.createBufferSource();
        this.currentSource.buffer = audioBuffer;
        this.currentSource.connect(this.audioContext.destination);
        
        this.currentSource.onended = () => {
          console.log('🔊 ✅ Finished playing Gemini TTS response');
          this.currentSource = null;
        };

        this.currentSource.start();
        console.log('🔊 ✅ Playing Gemini TTS audio response');

      } catch (decodeError) {
        console.log('🔊 Decoding as raw PCM data...');
        // Handle raw PCM audio data from Gemini
        await this.playPCMAudio(audioData);
      }

    } catch (error) {
      console.error('❌ Failed to play Gemini audio response:', error);
    }
  }

  private async playPCMAudio(audioData: ArrayBuffer) {
    try {
      if (!this.audioContext) return;

      // Convert raw PCM to AudioBuffer
      const sampleRate = 24000; // Gemini's sample rate
      const numChannels = 1; // Mono
      
      // Convert bytes to 16-bit integers
      const int16Array = new Int16Array(audioData);
      const float32Array = new Float32Array(int16Array.length);
      
      // Convert from int16 to float32 [-1, 1] range
      for (let i = 0; i < int16Array.length; i++) {
        float32Array[i] = int16Array[i] / 32768.0;
      }

      // Create AudioBuffer
      const audioBuffer = this.audioContext.createBuffer(numChannels, float32Array.length, sampleRate);
      audioBuffer.getChannelData(0).set(float32Array);

      // Create and play audio source
      this.currentSource = this.audioContext.createBufferSource();
      this.currentSource.buffer = audioBuffer;
      this.currentSource.connect(this.audioContext.destination);
      
      this.currentSource.onended = () => {
        console.log('🔊 ✅ Finished playing Gemini PCM audio');
        this.currentSource = null;
      };

      this.currentSource.start();
      console.log('🔊 ✅ Playing Gemini PCM audio');

    } catch (error) {
      console.error('❌ Failed to play PCM audio:', error);
    }
  }

  stopCurrentAudio() {
    if (this.currentSource) {
      this.currentSource.stop();
      this.currentSource = null;
    }
  }

  disconnect() {
    this.stopCurrentAudio();
    if (this.audioContext) {
      this.audioContext.close();
      this.audioContext = null;
    }
  }
}

export default CalypsoAudioWebSocket;