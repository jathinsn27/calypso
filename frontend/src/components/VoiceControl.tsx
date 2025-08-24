import React, { useState, useRef, useEffect, useCallback } from 'react';
import { Mic, MicOff, Volume2, VolumeX, Send } from 'lucide-react';
import { useFamilyWebSocket, WebSocketConfig } from '../services/websocket';

interface VoiceControlProps {
  agentId: string;
  websocketUrl?: string;
  onTranscript?: (text: string) => void;
  onError?: (error: string) => void;
}

export const VoiceControl: React.FC<VoiceControlProps> = ({
  agentId,
  websocketUrl = 'ws://localhost:8000',
  onTranscript,
  onError
}) => {
  const [isRecording, setIsRecording] = useState(false);
  const [isPlaying, setIsPlaying] = useState(false);
  const [isConnected, setIsConnected] = useState(false);
  const [transcript, setTranscript] = useState('');
  const [isMuted, setIsMuted] = useState(false);
  const [volume, setVolume] = useState(0.7);

  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const audioChunksRef = useRef<Blob[]>([]);
  const audioContextRef = useRef<AudioContext | null>(null);
  const audioQueueRef = useRef<AudioBuffer[]>([]);
  const isPlayingRef = useRef(false);

  // WebSocket configuration
  const wsConfig: WebSocketConfig = {
    url: websocketUrl,
    agentId,
    onAudioOutput: handleAudioOutput,
    onNotification: handleNotification,
    onError: handleWebSocketError,
    onConnect: () => setIsConnected(true),
    onDisconnect: () => setIsConnected(false)
  };

  const { connect, disconnect, sendAudio, sendText } = useFamilyWebSocket(wsConfig);

  // Initialize WebSocket connection
  useEffect(() => {
    connect();
    return () => disconnect();
  }, [connect, disconnect]);

  // Initialize audio context
  useEffect(() => {
    audioContextRef.current = new (window.AudioContext || (window as any).webkitAudioContext)();
    return () => {
      if (audioContextRef.current) {
        audioContextRef.current.close();
      }
    };
  }, []);

  function handleAudioOutput(audioData: string, text: string) {
    setTranscript(text);
    onTranscript?.(text);
    
    // Convert base64 audio to AudioBuffer and play
    playAudioFromBase64(audioData);
  }

  function handleNotification(notification: any) {
    console.log('Received notification:', notification);
  }

  function handleWebSocketError(error: string) {
    console.error('WebSocket error:', error);
    onError?.(error);
  }

  async function playAudioFromBase64(base64Audio: string) {
    if (!audioContextRef.current || isMuted) return;

    try {
      // Decode base64 to array buffer
      const binaryString = atob(base64Audio);
      const bytes = new Uint8Array(binaryString.length);
      for (let i = 0; i < binaryString.length; i++) {
        bytes[i] = binaryString.charCodeAt(i);
      }

      // Decode audio data
      const audioBuffer = await audioContextRef.current.decodeAudioData(bytes.buffer);
      
      // Add to queue
      audioQueueRef.current.push(audioBuffer);
      
      // Play if not currently playing
      if (!isPlayingRef.current) {
        playNextInQueue();
      }
    } catch (error) {
      console.error('Error playing audio:', error);
    }
  }

  async function playNextInQueue() {
    if (audioQueueRef.current.length === 0 || isPlayingRef.current) return;

    isPlayingRef.current = true;
    setIsPlaying(true);

    const audioBuffer = audioQueueRef.current.shift()!;
    const source = audioContextRef.current!.createBufferSource();
    const gainNode = audioContextRef.current!.createGain();

    source.buffer = audioBuffer;
    source.connect(gainNode);
    gainNode.connect(audioContextRef.current!.destination);

    // Set volume
    gainNode.gain.value = volume;

    source.onended = () => {
      isPlayingRef.current = false;
      setIsPlaying(false);
      
      // Play next in queue
      if (audioQueueRef.current.length > 0) {
        playNextInQueue();
      }
    };

    source.start();
  }

  const startRecording = useCallback(async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      
      mediaRecorderRef.current = new MediaRecorder(stream, {
        mimeType: 'audio/webm;codecs=opus'
      });

      audioChunksRef.current = [];

      mediaRecorderRef.current.ondataavailable = (event) => {
        if (event.data.size > 0) {
          audioChunksRef.current.push(event.data);
        }
      };

      mediaRecorderRef.current.onstop = async () => {
        const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/webm' });
        
        // Convert to base64
        const arrayBuffer = await audioBlob.arrayBuffer();
        const base64Audio = btoa(String.fromCharCode(...new Uint8Array(arrayBuffer)));
        
        // Send to WebSocket
        sendAudio(base64Audio);
        
        // Stop all tracks
        stream.getTracks().forEach(track => track.stop());
      };

      mediaRecorderRef.current.start();
      setIsRecording(true);

    } catch (error) {
      console.error('Error starting recording:', error);
      onError?.('Failed to start recording. Please check microphone permissions.');
    }
  }, [sendAudio, onError]);

  const stopRecording = useCallback(() => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop();
      setIsRecording(false);
    }
  }, [isRecording]);

  const sendTextMessage = useCallback(() => {
    if (transcript.trim()) {
      sendText(transcript);
      setTranscript('');
    }
  }, [transcript, sendText]);

  const toggleMute = useCallback(() => {
    setIsMuted(!isMuted);
  }, [isMuted]);

  const handleVolumeChange = useCallback((e: React.ChangeEvent<HTMLInputElement>) => {
    const newVolume = parseFloat(e.target.value);
    setVolume(newVolume);
  }, []);

  const handleKeyPress = useCallback((e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendTextMessage();
    }
  }, [sendTextMessage]);

  return (
    <div className="bg-white rounded-lg shadow-lg p-6 max-w-md mx-auto">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold text-gray-800">Voice Control</h3>
        <div className="flex items-center space-x-2">
          <div className={`w-3 h-3 rounded-full ${isConnected ? 'bg-green-500' : 'bg-red-500'}`} />
          <span className="text-sm text-gray-600">
            {isConnected ? 'Connected' : 'Disconnected'}
          </span>
        </div>
      </div>

      {/* Recording Controls */}
      <div className="flex items-center justify-center space-x-4 mb-6">
        <button
          onClick={isRecording ? stopRecording : startRecording}
          disabled={!isConnected}
          className={`p-4 rounded-full transition-all duration-200 ${
            isRecording
              ? 'bg-red-500 hover:bg-red-600 text-white'
              : 'bg-blue-500 hover:bg-blue-600 text-white'
          } ${!isConnected ? 'opacity-50 cursor-not-allowed' : ''}`}
        >
          {isRecording ? <MicOff size={24} /> : <Mic size={24} />}
        </button>
        
        {isPlaying && (
          <div className="flex items-center space-x-2">
            <Volume2 size={20} className="text-blue-500 animate-pulse" />
            <span className="text-sm text-gray-600">Playing...</span>
          </div>
        )}
      </div>

      {/* Audio Controls */}
      <div className="flex items-center space-x-4 mb-4">
        <button
          onClick={toggleMute}
          className={`p-2 rounded-lg transition-colors ${
            isMuted ? 'bg-red-100 text-red-600' : 'bg-gray-100 text-gray-600'
          }`}
        >
          {isMuted ? <VolumeX size={20} /> : <Volume2 size={20} />}
        </button>
        
        <div className="flex-1">
          <input
            type="range"
            min="0"
            max="1"
            step="0.1"
            value={volume}
            onChange={handleVolumeChange}
            className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
          />
        </div>
        
        <span className="text-sm text-gray-600 w-8">
          {Math.round(volume * 100)}%
        </span>
      </div>

      {/* Transcript Display */}
      <div className="mb-4">
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Transcript
        </label>
        <div className="relative">
          <textarea
            value={transcript}
            onChange={(e) => setTranscript(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Your voice will appear here..."
            className="w-full p-3 border border-gray-300 rounded-lg resize-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            rows={3}
          />
          <button
            onClick={sendTextMessage}
            disabled={!transcript.trim() || !isConnected}
            className="absolute bottom-2 right-2 p-2 text-blue-600 hover:text-blue-800 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <Send size={16} />
          </button>
        </div>
      </div>

      {/* Status Information */}
      <div className="text-xs text-gray-500 space-y-1">
        <div>Agent ID: {agentId}</div>
        <div>WebSocket: {websocketUrl}</div>
        <div>Status: {isRecording ? 'Recording' : isPlaying ? 'Playing' : 'Idle'}</div>
      </div>
    </div>
  );
};
