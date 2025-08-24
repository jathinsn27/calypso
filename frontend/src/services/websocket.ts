import { useWebSocket } from 'react-use-websocket';
import { useCallback, useRef, useEffect } from 'react';

export interface WebSocketMessage {
  type: 'audio_input' | 'audio_output' | 'text_input' | 'notification' | 'ping' | 'pong' | 'error';
  audio?: string; // base64 encoded audio data
  text?: string;
  message?: string;
  data?: any;
}

export interface WebSocketConfig {
  url: string;
  agentId: string;
  onAudioOutput?: (audioData: string, text: string) => void;
  onNotification?: (notification: any) => void;
  onError?: (error: string) => void;
  onConnect?: () => void;
  onDisconnect?: () => void;
}

export class WebSocketService {
  private ws: WebSocket | null = null;
  private reconnectAttempts = 0;
  private maxReconnectAttempts = 5;
  private reconnectDelay = 1000;
  private config: WebSocketConfig;

  constructor(config: WebSocketConfig) {
    this.config = config;
  }

  connect(): Promise<void> {
    return new Promise((resolve, reject) => {
      try {
        this.ws = new WebSocket(`${this.config.url}/ws/${this.config.agentId}`);
        
        this.ws.onopen = () => {
          console.log('WebSocket connected');
          this.reconnectAttempts = 0;
          this.config.onConnect?.();
          resolve();
        };

        this.ws.onmessage = (event) => {
          try {
            const message: WebSocketMessage = JSON.parse(event.data);
            this.handleMessage(message);
          } catch (error) {
            console.error('Failed to parse WebSocket message:', error);
          }
        };

        this.ws.onerror = (error) => {
          console.error('WebSocket error:', error);
          this.config.onError?.('WebSocket connection error');
          reject(error);
        };

        this.ws.onclose = () => {
          console.log('WebSocket disconnected');
          this.config.onDisconnect?.();
          this.attemptReconnect();
        };

      } catch (error) {
        reject(error);
      }
    });
  }

  private handleMessage(message: WebSocketMessage) {
    switch (message.type) {
      case 'audio_output':
        if (message.audio && message.text) {
          this.config.onAudioOutput?.(message.audio, message.text);
        }
        break;
      
      case 'notification':
        this.config.onNotification?.(message.data);
        break;
      
      case 'error':
        this.config.onError?.(message.message || 'Unknown error');
        break;
      
      case 'pong':
        // Keep connection alive
        break;
      
      default:
        console.log('Unknown message type:', message.type);
    }
  }

  private attemptReconnect() {
    if (this.reconnectAttempts < this.maxReconnectAttempts) {
      this.reconnectAttempts++;
      console.log(`Attempting to reconnect (${this.reconnectAttempts}/${this.maxReconnectAttempts})...`);
      
      setTimeout(() => {
        this.connect().catch(error => {
          console.error('Reconnection failed:', error);
        });
      }, this.reconnectDelay * this.reconnectAttempts);
    } else {
      console.error('Max reconnection attempts reached');
    }
  }

  sendAudio(audioData: string) {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      const message: WebSocketMessage = {
        type: 'audio_input',
        audio: audioData
      };
      this.ws.send(JSON.stringify(message));
    } else {
      console.error('WebSocket is not connected');
    }
  }

  sendText(text: string) {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      const message: WebSocketMessage = {
        type: 'text_input',
        text: text
      };
      this.ws.send(JSON.stringify(message));
    } else {
      console.error('WebSocket is not connected');
    }
  }

  sendPing() {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      const message: WebSocketMessage = {
        type: 'ping'
      };
      this.ws.send(JSON.stringify(message));
    }
  }

  disconnect() {
    if (this.ws) {
      this.ws.close();
      this.ws = null;
    }
  }

  isConnected(): boolean {
    return this.ws?.readyState === WebSocket.OPEN;
  }
}

// React hook for using WebSocket
export function useFamilyWebSocket(config: WebSocketConfig) {
  const wsRef = useRef<WebSocketService | null>(null);
  const [isConnected, setIsConnected] = useState(false);
  const [lastMessage, setLastMessage] = useState<WebSocketMessage | null>(null);

  const connect = useCallback(async () => {
    if (!wsRef.current) {
      wsRef.current = new WebSocketService({
        ...config,
        onConnect: () => {
          setIsConnected(true);
          config.onConnect?.();
        },
        onDisconnect: () => {
          setIsConnected(false);
          config.onDisconnect?.();
        },
        onAudioOutput: config.onAudioOutput,
        onNotification: config.onNotification,
        onError: config.onError
      });
    }

    try {
      await wsRef.current.connect();
    } catch (error) {
      console.error('Failed to connect WebSocket:', error);
    }
  }, [config]);

  const disconnect = useCallback(() => {
    if (wsRef.current) {
      wsRef.current.disconnect();
      wsRef.current = null;
      setIsConnected(false);
    }
  }, []);

  const sendAudio = useCallback((audioData: string) => {
    wsRef.current?.sendAudio(audioData);
  }, []);

  const sendText = useCallback((text: string) => {
    wsRef.current?.sendText(text);
  }, []);

  // Keep connection alive with periodic pings
  useEffect(() => {
    if (isConnected) {
      const pingInterval = setInterval(() => {
        wsRef.current?.sendPing();
      }, 30000); // Send ping every 30 seconds

      return () => clearInterval(pingInterval);
    }
  }, [isConnected]);

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      disconnect();
    };
  }, [disconnect]);

  return {
    isConnected,
    connect,
    disconnect,
    sendAudio,
    sendText,
    lastMessage
  };
}

// Missing useState import
import { useState } from 'react';
